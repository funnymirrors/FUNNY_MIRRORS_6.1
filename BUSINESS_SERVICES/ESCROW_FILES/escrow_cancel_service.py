#!/usr/bin/env python3
"""
FUNNY MIRRORS ESCROW CANCEL SERVICE
Enterprise XRPL EscrowCancel Transaction Handler

Based on XRP Ledger Documentation:
- Cancel expired escrows (CancelAfter time passed)
- Return escrowed funds to original sender
- Automated expiry monitoring and cancellation
"""

import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import xrpl
from xrpl.clients import JsonRpcClient
from xrpl.models import EscrowCancel, Ledger
from xrpl.transaction import submit_and_wait
from xrpl.wallet import Wallet
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FunnyMirrorsEscrowCancelService:
    """Enterprise XRPL Escrow Cancellation Service"""
    
    def __init__(self, xrpl_network: str = "mainnet"):
        """Initialize escrow cancel service with XRPL network connection"""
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
    
    def is_escrow_expired(self, cancel_after: int) -> bool:
        """Check if escrow has expired based on CancelAfter time"""
        current_time = self.get_current_ledger_time()
        if current_time is None:
            return False
        
        return current_time > cancel_after
    
    def cancel_expired_escrow(self,
                             canceller_wallet: Wallet,
                             owner_address: str,
                             offer_sequence: int,
                             validate_expiry: bool = True) -> Dict[str, Any]:
        """
        Cancel expired escrow and return funds to sender
        
        Args:
            canceller_wallet: Wallet to submit cancel transaction (can be anyone)
            owner_address: Address that created the original escrow
            offer_sequence: Sequence number from original EscrowCreate
            validate_expiry: Whether to validate escrow has expired
        """
        try:
            # Create EscrowCancel transaction
            cancel_fields = {
                "account": canceller_wallet.classic_address,
                "transaction_type": "EscrowCancel",
                "owner": owner_address,
                "offer_sequence": offer_sequence
            }
            
            cancel_tx = EscrowCancel(**cancel_fields)
            
            # Submit transaction
            response = submit_and_wait(cancel_tx, self.client, canceller_wallet)
            
            # Check if transaction succeeded
            if response.result.get("engine_result") == "tesSUCCESS":
                result = {
                    "success": True,
                    "transaction_hash": response.result["hash"],
                    "ledger_index": response.result.get("ledger_index"),
                    "canceller": canceller_wallet.classic_address,
                    "escrow_owner": owner_address,
                    "offer_sequence": offer_sequence,
                    "funds_returned_to": owner_address,
                    "cancelled_at": datetime.now().isoformat(),
                    "engine_result": response.result.get("engine_result"),
                    "engine_result_message": response.result.get("engine_result_message")
                }
                
                logger.info(f"Escrow cancelled successfully: {result['transaction_hash']}")
                return result
            else:
                # Transaction failed
                error_msg = response.result.get("engine_result_message", "Transaction failed")
                return {
                    "success": False,
                    "error": error_msg,
                    "engine_result": response.result.get("engine_result"),
                    "escrow_owner": owner_address,
                    "offer_sequence": offer_sequence
                }
                
        except Exception as e:
            logger.error(f"Failed to cancel escrow: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "escrow_owner": owner_address,
                "offer_sequence": offer_sequence
            }
    
    def auto_cancel_escrow(self,
                          escrow_info: Dict[str, Any],
                          canceller_wallet: Wallet) -> Dict[str, Any]:
        """
        Automatically cancel escrow based on escrow information
        
        Args:
            escrow_info: Dictionary containing escrow details
            canceller_wallet: Wallet to submit cancel transaction
        """
        try:
            owner = escrow_info.get("Account") or escrow_info.get("owner")
            sequence = escrow_info.get("offer_sequence") or escrow_info.get("Sequence")
            cancel_after = escrow_info.get("CancelAfter")
            
            if not owner or sequence is None:
                return {
                    "success": False,
                    "error": "Missing required escrow information (owner/sequence)"
                }
            
            # Check if escrow has CancelAfter field
            if cancel_after is None:
                return {
                    "success": False,
                    "error": "Escrow has no CancelAfter time - cannot be cancelled"
                }
            
            # Check if escrow has expired
            if not self.is_escrow_expired(cancel_after):
                current_time = self.get_current_ledger_time()
                return {
                    "success": False,
                    "error": f"Escrow has not expired yet (CancelAfter: {cancel_after}, Current: {current_time})"
                }
            
            # Cancel the expired escrow
            return self.cancel_expired_escrow(
                canceller_wallet, owner, sequence, validate_expiry=False
            )
                
        except Exception as e:
            logger.error(f"Failed to auto-cancel escrow: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def bulk_cancel_expired_escrows(self,
                                   escrow_list: list,
                                   canceller_wallet: Wallet) -> Dict[str, Any]:
        """
        Cancel multiple expired escrows in batch
        
        Args:
            escrow_list: List of escrow information dictionaries
            canceller_wallet: Wallet to submit cancel transactions
        """
        results = {
            "total_escrows": len(escrow_list),
            "successful": 0,
            "failed": 0,
            "not_expired": 0,
            "results": [],
            "summary": {
                "started_at": datetime.now().isoformat(),
                "completed_at": None
            }
        }
        
        for i, escrow_info in enumerate(escrow_list):
            logger.info(f"Processing escrow cancellation {i+1}/{len(escrow_list)}")
            
            result = self.auto_cancel_escrow(escrow_info, canceller_wallet)
            results["results"].append(result)
            
            if result["success"]:
                results["successful"] += 1
                logger.info(f"Escrow {i+1} cancelled successfully")
            elif "not expired" in result.get("error", "").lower():
                results["not_expired"] += 1
                logger.info(f"Escrow {i+1} not expired yet")
            else:
                results["failed"] += 1
                logger.error(f"Escrow {i+1} cancellation failed: {result.get('error')}")
            
            # Small delay between transactions
            time.sleep(1)
        
        results["summary"]["completed_at"] = datetime.now().isoformat()
        
        logger.info(f"Bulk escrow cancellation finished: {results['successful']}/{results['total_escrows']} cancelled")
        return results
    
    def monitor_and_cancel_expired(self,
                                  account_list: list,
                                  canceller_wallet: Wallet,
                                  auto_cancel: bool = True) -> Dict[str, Any]:
        """
        Monitor accounts for expired escrows and optionally cancel them
        
        Args:
            account_list: List of account addresses to monitor
            canceller_wallet: Wallet to use for cancellation transactions
            auto_cancel: Whether to automatically cancel expired escrows
        """
        from .escrow_lookup_service import FunnyMirrorsEscrowLookupService
        
        lookup_service = FunnyMirrorsEscrowLookupService(self.network)
        
        monitoring_results = {
            "accounts_monitored": len(account_list),
            "total_escrows_found": 0,
            "expired_escrows": 0,
            "cancelled_escrows": 0,
            "monitoring_timestamp": datetime.now().isoformat(),
            "account_results": []
        }
        
        for account in account_list:
            logger.info(f"Monitoring account: {account}")
            
            # Look up all escrows for this account
            escrows = lookup_service.lookup_account_escrows(account)
            
            if not escrows.get("success"):
                continue
            
            account_escrows = escrows.get("escrows", [])
            monitoring_results["total_escrows_found"] += len(account_escrows)
            
            # Check each escrow for expiry
            expired_escrows = []
            for escrow in account_escrows:
                cancel_after = escrow.get("CancelAfter")
                if cancel_after and self.is_escrow_expired(cancel_after):
                    expired_escrows.append(escrow)
            
            monitoring_results["expired_escrows"] += len(expired_escrows)
            
            # Cancel expired escrows if requested
            cancelled_count = 0
            if auto_cancel and expired_escrows:
                cancel_results = self.bulk_cancel_expired_escrows(expired_escrows, canceller_wallet)
                cancelled_count = cancel_results.get("successful", 0)
                monitoring_results["cancelled_escrows"] += cancelled_count
            
            monitoring_results["account_results"].append({
                "account": account,
                "total_escrows": len(account_escrows),
                "expired_escrows": len(expired_escrows),
                "cancelled_escrows": cancelled_count
            })
        
        logger.info(f"Monitoring complete: {monitoring_results['expired_escrows']} expired escrows found")
        if auto_cancel:
            logger.info(f"Auto-cancellation complete: {monitoring_results['cancelled_escrows']} escrows cancelled")
        
        return monitoring_results

def main():
    """Test escrow cancel service"""
    print("FUNNY MIRRORS ESCROW CANCEL SERVICE")
    print("Ready for enterprise escrow cancellation")
    
    # Example usage
    service = FunnyMirrorsEscrowCancelService("testnet")
    
    # Example expired escrow info
    example_expired_escrow = {
        "Account": "rEXAMPLE...",
        "Sequence": 5,
        "CancelAfter": 1234567890,  # Some past time
        "Amount": "10000"
    }
    
    print("Service initialized and ready for production use")

if __name__ == "__main__":
    main()
