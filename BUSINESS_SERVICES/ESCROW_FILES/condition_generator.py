#!/usr/bin/env python3
"""
FUNNY MIRRORS CRYPTO-CONDITION GENERATOR
Enterprise PREIMAGE-SHA-256 Condition and Fulfillment Generator

Based on XRP Ledger Documentation:
- Generate PREIMAGE-SHA-256 crypto-conditions
- Create secure random fulfillments
- Support custom preimage data
- HMAC-SHA-256 based fulfillments for ILP compatibility
"""

import hashlib
import hmac
import secrets
import json
from typing import Tuple, Optional
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FunnyMirrorsCryptoConditionGenerator:
    """Enterprise Crypto-Condition Generator for XRPL Escrows"""
    
    def __init__(self):
        """Initialize crypto-condition generator"""
        # Crypto-condition type constants
        self.PREIMAGE_SHA256_TYPE = 0x00
        self.PREFIX_SHA256_TYPE = 0x01
        self.THRESHOLD_SHA256_TYPE = 0x02
        self.RSA_PSS_TYPE = 0x03
        self.ED25519_TYPE = 0x04
        
        # Feature bitmasks
        self.PREIMAGE_FEATURE = 0x01
        self.PREFIX_FEATURE = 0x02
        self.THRESHOLD_FEATURE = 0x04
        self.RSA_PSS_FEATURE = 0x08
        self.ED25519_FEATURE = 0x20
    
    def generate_random_preimage(self, length: int = 32) -> bytes:
        """Generate cryptographically secure random preimage"""
        return secrets.token_bytes(length)
    
    def generate_hmac_preimage(self, 
                              secret_key: bytes, 
                              message: str = None) -> bytes:
        """
        Generate HMAC-SHA-256 preimage for ILP compatibility
        
        Args:
            secret_key: Secret key for HMAC
            message: Message to sign (optional, uses timestamp if not provided)
        """
        if message is None:
            message = f"escrow_fulfillment_{datetime.now().isoformat()}"
        
        return hmac.new(
            secret_key, 
            message.encode('utf-8'), 
            hashlib.sha256
        ).digest()
    
    def create_preimage_sha256_condition(self, preimage: bytes) -> Tuple[bytes, bytes]:
        """
        Create PREIMAGE-SHA-256 condition and fulfillment
        
        Returns:
            Tuple of (condition_bytes, fulfillment_bytes)
        """
        # Calculate SHA-256 hash of preimage
        fingerprint = hashlib.sha256(preimage).digest()
        
        # Create condition (ASN.1 DER encoded)
        # PREIMAGE-SHA-256: type=0, features=3, fingerprint=hash, cost=len(preimage)
        condition_data = []
        
        # Add fingerprint (32 bytes for SHA-256)
        condition_data.extend([0x80, 0x20])  # Context tag 0, length 32
        condition_data.extend(fingerprint)
        
        # Add cost (length of preimage)
        cost = len(preimage)
        condition_data.extend([0x81, 0x01, cost & 0xFF])  # Context tag 1, length 1, cost
        
        # Wrap in SEQUENCE
        condition_length = len(condition_data)
        condition = bytes([0xA0, condition_length]) + bytes(condition_data)
        
        # Create fulfillment (ASN.1 DER encoded)
        # PREIMAGE-SHA-256 fulfillment: type=0, preimage=data
        fulfillment_data = []
        
        # Add preimage
        preimage_length = len(preimage)
        fulfillment_data.extend([0x80, preimage_length])  # Context tag 0, length
        fulfillment_data.extend(preimage)
        
        # Wrap in SEQUENCE
        fulfillment_length = len(fulfillment_data)
        fulfillment = bytes([0xA0, fulfillment_length]) + bytes(fulfillment_data)
        
        return condition, fulfillment
    
    def generate_standard_condition(self, preimage_data: bytes = None) -> dict:
        """
        Generate standard PREIMAGE-SHA-256 condition for XRPL escrows
        
        Args:
            preimage_data: Custom preimage bytes (optional)
            
        Returns:
            Dictionary with condition, fulfillment, and metadata
        """
        try:
            if preimage_data is None:
                preimage_data = self.generate_random_preimage(32)
            
            condition_bytes, fulfillment_bytes = self.create_preimage_sha256_condition(preimage_data)
            
            # Convert to hex for XRPL
            condition_hex = condition_bytes.hex().upper()
            fulfillment_hex = fulfillment_bytes.hex().upper()
            
            # Calculate condition hash for verification
            condition_hash = hashlib.sha256(preimage_data).digest()
            
            result = {
                "success": True,
                "condition": condition_hex,
                "fulfillment": fulfillment_hex,
                "preimage": preimage_data.hex().upper(),
                "condition_hash": condition_hash.hex().upper(),
                "preimage_length": len(preimage_data),
                "condition_type": "PREIMAGE-SHA-256",
                "generated_at": datetime.now().isoformat()
            }
            
            logger.info(f"Generated crypto-condition: {condition_hex[:16]}...")
            logger.warning("IMPORTANT: Keep fulfillment and preimage secret until ready to complete escrow!")
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to generate condition: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def generate_business_condition(self, 
                                   business_secret: str,
                                   identifier: str = None) -> dict:
        """
        Generate business-specific crypto-condition using HMAC
        
        Args:
            business_secret: Business secret key string
            identifier: Business identifier/reference (optional)
        """
        try:
            secret_key = business_secret.encode('utf-8')
            
            if identifier is None:
                identifier = f"business_escrow_{int(datetime.now().timestamp())}"
            
            # Generate HMAC-based preimage
            preimage_data = self.generate_hmac_preimage(secret_key, identifier)
            
            # Generate condition
            result = self.generate_standard_condition(preimage_data)
            
            if result["success"]:
                result.update({
                    "business_identifier": identifier,
                    "condition_type": "BUSINESS-HMAC-SHA-256",
                    "secret_hint": f"Business secret required for identifier: {identifier}"
                })
                
                logger.info(f"Generated business condition for: {identifier}")
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to generate business condition: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def verify_fulfillment(self, 
                          condition_hex: str, 
                          fulfillment_hex: str) -> dict:
        """
        Verify that a fulfillment satisfies a condition
        
        Args:
            condition_hex: Condition in hex format
            fulfillment_hex: Fulfillment in hex format
        """
        try:
            condition_bytes = bytes.fromhex(condition_hex)
            fulfillment_bytes = bytes.fromhex(fulfillment_hex)
            
            # Extract preimage from fulfillment
            # Skip the ASN.1 wrapper (first 4 bytes typically)
            if len(fulfillment_bytes) < 4:
                raise ValueError("Invalid fulfillment format")
            
            # Find the preimage data (after ASN.1 headers)
            preimage_start = 4  # Skip A0, length, 80, length
            preimage = fulfillment_bytes[preimage_start:]
            
            # Calculate expected condition
            expected_condition, _ = self.create_preimage_sha256_condition(preimage)
            
            # Compare conditions
            is_valid = condition_bytes == expected_condition
            
            result = {
                "success": True,
                "is_valid": is_valid,
                "condition": condition_hex,
                "fulfillment": fulfillment_hex,
                "preimage": preimage.hex().upper(),
                "preimage_length": len(preimage),
                "verified_at": datetime.now().isoformat()
            }
            
            if is_valid:
                logger.info("Fulfillment successfully verified against condition")
            else:
                logger.warning("Fulfillment does NOT satisfy condition")
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to verify fulfillment: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def generate_bulk_conditions(self, count: int) -> dict:
        """Generate multiple crypto-conditions for bulk operations"""
        results = {
            "total_requested": count,
            "successful": 0,
            "failed": 0,
            "conditions": [],
            "generated_at": datetime.now().isoformat()
        }
        
        for i in range(count):
            logger.info(f"Generating condition {i+1}/{count}")
            
            condition_result = self.generate_standard_condition()
            
            if condition_result["success"]:
                results["successful"] += 1
            else:
                results["failed"] += 1
            
            results["conditions"].append(condition_result)
        
        logger.info(f"Bulk generation complete: {results['successful']}/{count} successful")
        return results
    
    def export_condition_template(self, condition_data: dict) -> str:
        """Export condition data as JSON template"""
        try:
            template = {
                "escrow_template": {
                    "condition": condition_data["condition"],
                    "condition_type": condition_data.get("condition_type", "PREIMAGE-SHA-256"),
                    "generated_at": condition_data.get("generated_at"),
                    "usage_instructions": [
                        "Use 'condition' field in EscrowCreate transaction",
                        "Keep 'fulfillment' secret until ready to complete escrow",
                        "Use 'fulfillment' in EscrowFinish transaction"
                    ]
                },
                "private_data": {
                    "fulfillment": condition_data["fulfillment"],
                    "preimage": condition_data["preimage"],
                    "security_warning": "KEEP THIS DATA SECRET!"
                }
            }
            
            return json.dumps(template, indent=2)
            
        except Exception as e:
            logger.error(f"Failed to export template: {str(e)}")
            return json.dumps({"error": str(e)}, indent=2)

def main():
    """Test crypto-condition generator"""
    print("FUNNY MIRRORS CRYPTO-CONDITION GENERATOR")
    print("Enterprise PREIMAGE-SHA-256 Condition Generation")
    
    generator = FunnyMirrorsCryptoConditionGenerator()
    
    # Generate a standard condition
    print("\nGenerating standard crypto-condition...")
    condition = generator.generate_standard_condition()
    
    if condition["success"]:
        print(f"Condition: {condition['condition'][:32]}...")
        print(f"Fulfillment: {condition['fulfillment'][:32]}...")
        print("\nIMPORTANT: Keep fulfillment secret!")
        
        # Verify the fulfillment
        print("\nVerifying fulfillment...")
        verification = generator.verify_fulfillment(
            condition["condition"], 
            condition["fulfillment"]
        )
        print(f"Verification result: {verification['is_valid']}")
    
    print("\nService initialized and ready for production use")

if __name__ == "__main__":
    main()
