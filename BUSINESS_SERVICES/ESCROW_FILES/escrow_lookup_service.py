#!/usr/bin/env python3
"""
FUNNY MIRRORS ESCROW LOOKUP SERVICE
Enterprise XRPL Escrow Status and Monitoring System

Based on XRP Ledger Documentation:
- Look up pending escrows by sender or destination
- Monitor escrow status and expiration
- Provide comprehensive escrow analytics
"""

import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import xrpl
from xrpl.clients import JsonRpcClient
from xrpl.models import AccountObjects, Tx, Ledger
from xrpl.wallet import Wallet
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FunnyMirrorsEscrowLookupService:
    """Enterprise XRPL Escrow Lookup and Monitoring Service"""
    
    def __init__(self, xrpl_network: str = "mainnet"):
        """Initialize escrow lookup service with XRPL network connection"""
        self.network = xrpl_network
        if xrpl_network == "mainnet":
            self.client = JsonRpcClient("https://xrplcluster.com/")
        else:
            self.client = JsonRpcClient("https://s.altnet.rippletest.net:51234/")
        
        # Ripple Epoch offset (January 1, 2000 00:00 GMT)
        self.RIPPLE_EPOCH_OFFSET = 946684800
    
    def ripple_time_to_datetime(self, ripple_time: int) -> datetime:
        """Convert Ripple epoch time to datetime"""
        unix_timestamp = ripple_time + self.RIPPLE_EPOCH_OFFSET
        return datetime.fromtimestamp(unix_timestamp)
    
    def get_current_ledger_info(self) -> Dict[str, Any]:
        """Get current ledger information"""
        try:
            ledger_request = Ledger(ledger_index="validated")
            response = self.client.request(ledger_request)
            
            ledger_info = response.result["ledger"]
            
            return {
                "success": True,
                "ledger_index": ledger_info["ledger_index"],
                "close_time": ledger_info["close_time"],
                "close_time_human": ledger_info["close_time_human"],
                "close_time_datetime": self.ripple_time_to_datetime(ledger_info["close_time"]),
                "hash": ledger_info["hash"],
                "total_coins": ledger_info.get("total_coins")
            }
        except Exception as e:
            logger.error(f"Failed to get ledger info: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def lookup_account_escrows(self, account_address: str) -> Dict[str, Any]:
        """
        Look up all pending escrows for an account
        (Both sent by and sent to the account)
        """
        try:
            # Request account objects of type escrow
            account_objects_request = AccountObjects(
                account=account_address,
                type="escrow",
                ledger_index="validated"
            )
            
            response = self.client.request(account_objects_request)
            
            if not response.is_successful():
                return {
                    "success": False,
                    "error": f"Failed to lookup escrows: {response.result}"
                }
            
            escrows = response.result.get("account_objects", [])
            current_ledger = self.get_current_ledger_info()
            current_time = current_ledger.get("close_time", 0)
            
            # Process and enrich escrow information
            processed_escrows = []
            for escrow in escrows:
                processed_escrow = self.process_escrow_object(escrow, current_time)
                processed_escrows.append(processed_escrow)
            
            return {
                "success": True,
                "account": account_address,
                "escrow_count": len(processed_escrows),
                "escrows": processed_escrows,
                "ledger_info": current_ledger,
                "lookup_timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to lookup escrows for {account_address}: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "account": account_address
            }
    
    def process_escrow_object(self, escrow: Dict[str, Any], current_time: int) -> Dict[str, Any]:
        """Process and enrich escrow object with additional information"""
        processed = escrow.copy()
        
        # Add human-readable times
        if "FinishAfter" in escrow:
            processed["FinishAfter_datetime"] = self.ripple_time_to_datetime(escrow["FinishAfter"])
            processed["can_finish"] = current_time >= escrow["FinishAfter"]
        else:
            processed["can_finish"] = True
        
        if "CancelAfter" in escrow:
            processed["CancelAfter_datetime"] = self.ripple_time_to_datetime(escrow["CancelAfter"])
            processed["is_expired"] = current_time > escrow["CancelAfter"]
        else:
            processed["is_expired"] = False
        
        # Add escrow type classification
        if "Condition" in escrow:
            processed["escrow_type"] = "conditional"
            processed["has_condition"] = True
        else:
            processed["escrow_type"] = "time_based"
            processed["has_condition"] = False
        
        # Add amount in XRP
        if "Amount" in escrow:
            amount_drops = int(escrow["Amount"])
            processed["Amount_XRP"] = amount_drops / 1_000_000
        
        # Add status summary
        if processed["is_expired"]:
            processed["status"] = "expired"
        elif processed["can_finish"]:
            processed["status"] = "ready_to_finish"
        else:
            processed["status"] = "pending"
        
        return processed
    
    def lookup_escrow_by_transaction(self, transaction_hash: str) -> Dict[str, Any]:
        """Look up escrow details by transaction hash"""
        try:
            tx_request = Tx(transaction=transaction_hash)
            response = self.client.request(tx_request)
            
            if not response.is_successful():
                return {
                    "success": False,
                    "error": f"Transaction not found: {transaction_hash}"
                }
            
            tx_data = response.result
            
            # Check if this is an escrow-related transaction
            if tx_data.get("TransactionType") not in ["EscrowCreate", "EscrowFinish", "EscrowCancel"]:
                return {
                    "success": False,
                    "error": f"Transaction is not escrow-related: {tx_data.get('TransactionType')}"
                }
            
            # Process transaction metadata for escrow information
            escrow_info = self.extract_escrow_from_transaction(tx_data)
            
            return {
                "success": True,
                "transaction_hash": transaction_hash,
                "transaction_type": tx_data.get("TransactionType"),
                "validated": tx_data.get("validated", False),
                "ledger_index": tx_data.get("ledger_index"),
                "escrow_info": escrow_info,
                "full_transaction": tx_data
            }
            
        except Exception as e:
            logger.error(f"Failed to lookup transaction {transaction_hash}: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "transaction_hash": transaction_hash
            }
    
    def extract_escrow_from_transaction(self, tx_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract escrow information from transaction data"""
        escrow_info = {
            "Account": tx_data.get("Account"),
            "TransactionType": tx_data.get("TransactionType"),
            "Sequence": tx_data.get("Sequence")
        }
        
        # Add fields specific to transaction type
        if tx_data.get("TransactionType") == "EscrowCreate":
            escrow_info.update({
                "Destination": tx_data.get("Destination"),
                "Amount": tx_data.get("Amount"),
                "FinishAfter": tx_data.get("FinishAfter"),
                "CancelAfter": tx_data.get("CancelAfter"),
                "Condition": tx_data.get("Condition")
            })
        elif tx_data.get("TransactionType") in ["EscrowFinish", "EscrowCancel"]:
            escrow_info.update({
                "Owner": tx_data.get("Owner"),
                "OfferSequence": tx_data.get("OfferSequence"),
                "Condition": tx_data.get("Condition"),
                "Fulfillment": tx_data.get("Fulfillment")
            })
        
        return escrow_info
    
    def get_escrow_statistics(self, account_list: List[str]) -> Dict[str, Any]:
        """Get comprehensive escrow statistics for multiple accounts"""
        stats = {
            "total_accounts": len(account_list),
            "total_escrows": 0,
            "escrow_types": {
                "time_based": 0,
                "conditional": 0
            },
            "escrow_status": {
                "pending": 0,
                "ready_to_finish": 0,
                "expired": 0
            },
            "total_value": {
                "XRP": 0,
                "drops": 0
            },
            "accounts": [],
            "analysis_timestamp": datetime.now().isoformat()
        }
        
        for account in account_list:
            logger.info(f"Analyzing escrows for account: {account}")
            
            escrow_data = self.lookup_account_escrows(account)
            
            if not escrow_data.get("success"):
                continue
            
            account_escrows = escrow_data.get("escrows", [])
            account_stats = {
                "account": account,
                "escrow_count": len(account_escrows),
                "total_value_xrp": 0,
                "status_breakdown": {"pending": 0, "ready_to_finish": 0, "expired": 0},
                "type_breakdown": {"time_based": 0, "conditional": 0}
            }
            
            for escrow in account_escrows:
                # Count by type
                escrow_type = escrow.get("escrow_type", "unknown")
                if escrow_type in stats["escrow_types"]:
                    stats["escrow_types"][escrow_type] += 1
                    account_stats["type_breakdown"][escrow_type] += 1
                
                # Count by status
                status = escrow.get("status", "unknown")
                if status in stats["escrow_status"]:
                    stats["escrow_status"][status] += 1
                    account_stats["status_breakdown"][status] += 1
                
                # Sum values
                amount_xrp = escrow.get("Amount_XRP", 0)
                account_stats["total_value_xrp"] += amount_xrp
                stats["total_value"]["XRP"] += amount_xrp
                
                if "Amount" in escrow:
                    stats["total_value"]["drops"] += int(escrow["Amount"])
            
            stats["total_escrows"] += len(account_escrows)
            stats["accounts"].append(account_stats)
        
        return stats
    
    def monitor_escrow_expiration(self, 
                                 account_list: List[str], 
                                 hours_ahead: int = 24) -> Dict[str, Any]:
        """Monitor escrows that will expire within specified timeframe"""
        current_ledger = self.get_current_ledger_info()
        current_time = current_ledger.get("close_time", 0)
        future_time = current_time + (hours_ahead * 3600)  # Convert hours to seconds
        
        expiring_soon = {
            "monitoring_period_hours": hours_ahead,
            "current_time": current_time,
            "future_time": future_time,
            "accounts_monitored": len(account_list),
            "expiring_escrows": [],
            "total_expiring": 0,
            "total_value_expiring": 0,
            "monitoring_timestamp": datetime.now().isoformat()
        }
        
        for account in account_list:
            escrow_data = self.lookup_account_escrows(account)
            
            if not escrow_data.get("success"):
                continue
            
            for escrow in escrow_data.get("escrows", []):
                cancel_after = escrow.get("CancelAfter")
                
                if cancel_after and cancel_after <= future_time:
                    expiring_escrow = {
                        "account": account,
                        "escrow": escrow,
                        "expires_at": self.ripple_time_to_datetime(cancel_after),
                        "hours_until_expiry": (cancel_after - current_time) / 3600,
                        "amount_xrp": escrow.get("Amount_XRP", 0)
                    }
                    
                    expiring_soon["expiring_escrows"].append(expiring_escrow)
                    expiring_soon["total_value_expiring"] += expiring_escrow["amount_xrp"]
        
        expiring_soon["total_expiring"] = len(expiring_soon["expiring_escrows"])
        
        # Sort by expiry time
        expiring_soon["expiring_escrows"].sort(
            key=lambda x: x["expires_at"]
        )
        
        return expiring_soon

def main():
    """Test escrow lookup service"""
    print("FUNNY MIRRORS ESCROW LOOKUP SERVICE")
    print("Ready for enterprise escrow monitoring")
    
    # Example usage
    service = FunnyMirrorsEscrowLookupService("testnet")
    
    # Get current ledger info
    ledger_info = service.get_current_ledger_info()
    print(f"Current ledger: {ledger_info}")
    
    print("Service initialized and ready for production use")

if __name__ == "__main__":
    main()
