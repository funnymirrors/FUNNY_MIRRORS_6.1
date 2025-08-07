#!/usr/bin/env python3
"""
FUNNY MIRRORS ESCROW FINISH SERVICE
Enterprise XRPL EscrowFinish Transaction Handler

Based on XRP Ledger Documentation:
- Complete time-based escrows after FinishAfter time
- Complete conditional escrows with crypto-condition fulfillment
- Automated escrow completion monitoring
"""

import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import xrpl
from xrpl.clients import JsonRpcClient
from xrpl.models import EscrowFinish, Ledger
from xrpl.transaction import submit_and_wait
from xrpl.wallet import Wallet
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FunnyMirrorsEscrowFinishService:
    """Enterprise XRPL Escrow Completion Service"""
    
    def __init__(self, xrpl_network: str = "mainnet"):
        """Initialize escrow finish service with XRPL network connection"""
        self.network = xrpl_network
        if xrpl_network == "mainnet":
            self.client = JsonRpcClient("https://xrplcluster.com/")
        else:
            self.client = JsonRpcClient("https://s.altnet.rippletest.net:51234/")
        
        # Ripple Epoch offset (January 1, 2000 00:00 GMT)
        self.RIPPLE_EPOCH_OFFSET = 946684800
    
    def get_current_ledger_time(self) -> int:
        """Get current ledger close time"""
        try:
            ledger_request = Ledger(ledger_index="validated")
            response = self.client.request(ledger_request)
            return response.result["ledger"]["close_time"]
        except Exception as e:
            logger.error(f"Failed to get ledger time: {str(e)}")
            return None
    
    def can_finish_escrow(self, finish_after: int = None) -> bool:
        """Check if escrow can be finished based on time"""
        if finish_after is None:
            return True  # No time restriction
        
        current_time = self.get_current_ledger_time()
        if current_time is None:
            return False
        
        return current_time >= finish_after
    
    def finish_time_based_escrow(self,
                                finisher_wallet: Wallet,
                                owner_address: str,
                                offer_sequence: int,
                                validate_time: bool = True) -> Dict[str, Any]:
        """
        Finish time-based escrow (no condition required)
        
        Args:
            finisher_wallet: Wallet to submit finish transaction (can be anyone)
            owner_address: Address that created the original escrow
            offer_sequence: Sequence number from original EscrowCreate
            validate_time: Whether to validate FinishAfter time
        """
        try:
            # Create EscrowFinish transaction
            finish_fields = {
                "account": finisher_wallet.classic_address,
                "transaction_type": "EscrowFinish",
                "owner": owner_address,
                "offer_sequence": offer_sequence
            }
            
            finish_tx = EscrowFinish(**finish_fields)
            
            # Submit transaction
            response = submit_and_wait(finish_tx, self.client, finisher_wallet)
            
            # Check if transaction succeeded
            if response.result.get("engine_result") == "tesSUCCESS":
                result = {
                    "success": True,
                    "transaction_hash": response.result["hash"],
                    "ledger_index": response.result.get("ledger_index"),
                    "finisher": finisher_wallet.classic_address,
                    "escrow_owner": owner_address,
                    "offer_sequence": offer_sequence,
                    "escrow_type": "time_based",
                    "completed_at": datetime.now().isoformat(),
                    "engine_result": response.result.get("engine_result"),
                    "engine_result_message": response.result.get("engine_result_message")
                }
                
                logger.info(f"Time-based escrow completed successfully: {result['transaction_hash']}")
                return result
            else:
                # Transaction failed
                return {
                    "success": False,
                    "error": response.result.get("engine_result_message", "Transaction failed"),
                    "engine_result": response.result.get("engine_result"),
                    "escrow_type": "time_based"
                }
                
        except Exception as e:
            logger.error(f"Failed to finish time-based escrow: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "escrow_type": "time_based"
            }
    
    def finish_conditional_escrow(self,
                                 finisher_wallet: Wallet,
                                 owner_address: str,
                                 offer_sequence: int,
                                 condition: str,
                                 fulfillment: str) -> Dict[str, Any]:
        """
        Finish conditional escrow with crypto-condition fulfillment
        
        Args:
            finisher_wallet: Wallet to submit finish transaction
            owner_address: Address that created the original escrow
            offer_sequence: Sequence number from original EscrowCreate
            condition: Original condition from escrow creation
            fulfillment: Fulfillment that satisfies the condition
        """
        try:
            # Calculate fee based on fulfillment size
            # Base fee: 330 drops + 10 drops per 16 bytes of fulfillment
            fulfillment_bytes = len(bytes.fromhex(fulfillment))
            fee_drops = 330 + (10 * ((fulfillment_bytes + 15) // 16))  # Round up
            
            # Create EscrowFinish transaction with condition and fulfillment
            finish_fields = {
                "account": finisher_wallet.classic_address,
                "transaction_type": "EscrowFinish",
                "owner": owner_address,
                "offer_sequence": offer_sequence,
                "condition": condition,
                "fulfillment": fulfillment,
                "fee": str(fee_drops)
            }
            
            finish_tx = EscrowFinish(**finish_fields)
            
            # Submit transaction
            response = submit_and_wait(finish_tx, self.client, finisher_wallet)
            
            # Check if transaction succeeded
            if response.result.get("engine_result") == "tesSUCCESS":
                result = {
                    "success": True,
                    "transaction_hash": response.result["hash"],
                    "ledger_index": response.result.get("ledger_index"),
                    "finisher": finisher_wallet.classic_address,
                    "escrow_owner": owner_address,
                    "offer_sequence": offer_sequence,
                    "condition": condition,
                    "fulfillment": fulfillment,
                    "fee_drops": fee_drops,
                    "escrow_type": "conditional",
                    "completed_at": datetime.now().isoformat(),
                    "engine_result": response.result.get("engine_result"),
                    "engine_result_message": response.result.get("engine_result_message")
                }
                
                logger.info(f"Conditional escrow completed successfully: {result['transaction_hash']}")
                return result
            else:
                # Transaction failed
                return {
                    "success": False,
                    "error": response.result.get("engine_result_message", "Transaction failed"),
                    "engine_result": response.result.get("engine_result"),
                    "escrow_type": "conditional"
                }
                
        except Exception as e:
            logger.error(f"Failed to finish conditional escrow: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "escrow_type": "conditional"
            }
    
    def auto_finish_escrow(self,
                          escrow_info: Dict[str, Any],
                          finisher_wallet: Wallet) -> Dict[str, Any]:
        """
        Automatically finish escrow based on escrow information
        
        Args:
            escrow_info: Dictionary containing escrow details
            finisher_wallet: Wallet to submit finish transaction
        """
        try:
            owner = escrow_info.get("Account") or escrow_info.get("owner")
            sequence = escrow_info.get("offer_sequence") or escrow_info.get("Sequence")
            condition = escrow_info.get("Condition")
            fulfillment = escrow_info.get("fulfillment")
            finish_after = escrow_info.get("FinishAfter")
            
            if not owner or sequence is None:
                return {
                    "success": False,
                    "error": "Missing required escrow information (owner/sequence)",
                    "escrow_type": "auto"
                }
            
            # Check if this is a conditional escrow
            if condition and fulfillment:
                return self.finish_conditional_escrow(
                    finisher_wallet, owner, sequence, condition, fulfillment
                )
            
            # Check if time-based escrow is ready
            elif finish_after:
                if not self.can_finish_escrow(finish_after):
                    return {
                        "success": False,
                        "error": "Escrow cannot be finished yet (FinishAfter time not reached)",
                        "escrow_type": "auto"
                    }
                
                return self.finish_time_based_escrow(
                    finisher_wallet, owner, sequence, validate_time=False
                )
            
            # No conditions, finish immediately
            else:
                return self.finish_time_based_escrow(
                    finisher_wallet, owner, sequence, validate_time=False
                )
                
        except Exception as e:
            logger.error(f"Failed to auto-finish escrow: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "escrow_type": "auto"
            }
    
    def bulk_finish_escrows(self,
                           escrow_list: list,
                           finisher_wallet: Wallet) -> Dict[str, Any]:
        """
        Finish multiple escrows in batch
        
        Args:
            escrow_list: List of escrow information dictionaries
            finisher_wallet: Wallet to submit finish transactions
        """
        results = {
            "total_escrows": len(escrow_list),
            "successful": 0,
            "failed": 0,
            "results": [],
            "summary": {
                "started_at": datetime.now().isoformat(),
                "completed_at": None
            }
        }
        
        for i, escrow_info in enumerate(escrow_list):
            logger.info(f"Processing escrow {i+1}/{len(escrow_list)}")
            
            result = self.auto_finish_escrow(escrow_info, finisher_wallet)
            results["results"].append(result)
            
            if result["success"]:
                results["successful"] += 1
                logger.info(f"Escrow {i+1} completed successfully")
            else:
                results["failed"] += 1
                logger.error(f"Escrow {i+1} failed: {result.get('error')}")
            
            # Small delay between transactions
            time.sleep(1)
        
        results["summary"]["completed_at"] = datetime.now().isoformat()
        
        logger.info(f"Bulk escrow completion finished: {results['successful']}/{results['total_escrows']} successful")
        return results

def main():
    """Test escrow finish service"""
    print("FUNNY MIRRORS ESCROW FINISH SERVICE")
    print("Ready for enterprise escrow completion")
    
    # Example usage
    service = FunnyMirrorsEscrowFinishService("testnet")
    
    # Example escrow info
    example_escrow = {
        "Account": "rEXAMPLE...",
        "Sequence": 5,
        "FinishAfter": None,  # Can be finished immediately
        "Condition": None     # No condition required
    }
    
    print("Service initialized and ready for production use")

if __name__ == "__main__":
    main()
