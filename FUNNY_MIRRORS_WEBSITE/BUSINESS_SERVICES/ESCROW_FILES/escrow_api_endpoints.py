#!/usr/bin/env python3
"""
FUNNY MIRRORS ESCROW API ENDPOINTS
Enterprise RESTful API for XRPL Escrow Services

Provides complete API interface for:
- Creating time-based and conditional escrows
- Finishing and cancelling escrows
- Monitoring and lookup services
- Bulk operations and analytics
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
import uvicorn
from datetime import datetime
import logging
import json

# Import our escrow services
from .escrow_create_service import FunnyMirrorsEscrowCreateService
from .escrow_finish_service import FunnyMirrorsEscrowFinishService
from .escrow_cancel_service import FunnyMirrorsEscrowCancelService
from .escrow_lookup_service import FunnyMirrorsEscrowLookupService
from .condition_generator import FunnyMirrorsCryptoConditionGenerator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title="FUNNY MIRRORS ESCROW API",
    description="Enterprise XRPL Escrow Services API",
    version="1.0.0",
    docs_url="/api/escrow/docs",
    redoc_url="/api/escrow/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
escrow_create = FunnyMirrorsEscrowCreateService("mainnet")
escrow_finish = FunnyMirrorsEscrowFinishService("mainnet")
escrow_cancel = FunnyMirrorsEscrowCancelService("mainnet")
escrow_lookup = FunnyMirrorsEscrowLookupService("mainnet")
condition_generator = FunnyMirrorsCryptoConditionGenerator()

# Pydantic models for API requests/responses
class EscrowCreateRequest(BaseModel):
    sender_wallet_seed: str = Field(..., description="Sender wallet seed (keep secure!)")
    destination: str = Field(..., description="Destination XRPL address")
    amount_xrp: float = Field(..., gt=0, description="Amount in XRP to escrow")
    escrow_type: str = Field("time_based", description="Escrow type: time_based or conditional")
    finish_after_hours: Optional[int] = Field(None, description="Hours until escrow can be finished")
    cancel_after_hours: Optional[int] = Field(None, description="Hours until escrow expires")
    custom_condition: Optional[str] = Field(None, description="Custom condition hex for conditional escrows")

class EscrowFinishRequest(BaseModel):
    finisher_wallet_seed: str = Field(..., description="Finisher wallet seed")
    owner_address: str = Field(..., description="Original escrow creator address")
    offer_sequence: int = Field(..., description="Sequence from original EscrowCreate")
    condition: Optional[str] = Field(None, description="Condition hex (for conditional escrows)")
    fulfillment: Optional[str] = Field(None, description="Fulfillment hex (for conditional escrows)")

class EscrowCancelRequest(BaseModel):
    canceller_wallet_seed: str = Field(..., description="Canceller wallet seed")
    owner_address: str = Field(..., description="Original escrow creator address")
    offer_sequence: int = Field(..., description="Sequence from original EscrowCreate")

class ConditionGenerateRequest(BaseModel):
    condition_type: str = Field("standard", description="Type: standard, business, or custom")
    business_secret: Optional[str] = Field(None, description="Business secret for HMAC-based conditions")
    business_identifier: Optional[str] = Field(None, description="Business identifier")
    custom_preimage: Optional[str] = Field(None, description="Custom preimage hex")

# API Endpoints

@app.get("/api/escrow/status")
async def get_api_status():
    """Get API status and service information"""
    return {
        "service": "FUNNY MIRRORS ESCROW API",
        "status": "operational",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "endpoints": {
            "create": "/api/escrow/create",
            "finish": "/api/escrow/finish",
            "cancel": "/api/escrow/cancel",
            "lookup": "/api/escrow/lookup/{account}",
            "condition": "/api/escrow/condition/generate",
            "monitor": "/api/escrow/monitor",
            "statistics": "/api/escrow/statistics"
        }
    }

@app.post("/api/escrow/create")
async def create_escrow(request: EscrowCreateRequest):
    """Create a new escrow (time-based or conditional)"""
    try:
        # Create wallet from seed (in production, use secure key management)
        from xrpl.wallet import Wallet
        sender_wallet = Wallet.from_seed(request.sender_wallet_seed)
        
        if request.escrow_type == "time_based":
            result = escrow_create.create_time_based_escrow(
                sender_wallet,
                request.destination,
                request.amount_xrp,
                request.finish_after_hours,
                request.cancel_after_hours
            )
        elif request.escrow_type == "conditional":
            result = escrow_create.create_conditional_escrow(
                sender_wallet,
                request.destination,
                request.amount_xrp,
                request.cancel_after_hours or 168,  # Default 7 days
                request.custom_condition
            )
        else:
            raise HTTPException(status_code=400, detail="Invalid escrow_type")
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
        
    except Exception as e:
        logger.error(f"Create escrow API error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/escrow/finish")
async def finish_escrow(request: EscrowFinishRequest):
    """Finish/complete an existing escrow"""
    try:
        from xrpl.wallet import Wallet
        finisher_wallet = Wallet.from_seed(request.finisher_wallet_seed)
        
        if request.condition and request.fulfillment:
            # Conditional escrow
            result = escrow_finish.finish_conditional_escrow(
                finisher_wallet,
                request.owner_address,
                request.offer_sequence,
                request.condition,
                request.fulfillment
            )
        else:
            # Time-based escrow
            result = escrow_finish.finish_time_based_escrow(
                finisher_wallet,
                request.owner_address,
                request.offer_sequence
            )
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
        
    except Exception as e:
        logger.error(f"Finish escrow API error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/escrow/cancel")
async def cancel_escrow(request: EscrowCancelRequest):
    """Cancel an expired escrow"""
    try:
        from xrpl.wallet import Wallet
        canceller_wallet = Wallet.from_seed(request.canceller_wallet_seed)
        
        result = escrow_cancel.cancel_expired_escrow(
            canceller_wallet,
            request.owner_address,
            request.offer_sequence
        )
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
        
    except Exception as e:
        logger.error(f"Cancel escrow API error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/escrow/lookup/{account}")
async def lookup_escrows(account: str):
    """Look up all escrows for an account"""
    try:
        result = escrow_lookup.lookup_account_escrows(account)
        
        if not result["success"]:
            raise HTTPException(status_code=404, detail=result["error"])
        
        return result
        
    except Exception as e:
        logger.error(f"Lookup escrow API error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/escrow/transaction/{tx_hash}")
async def lookup_escrow_transaction(tx_hash: str):
    """Look up escrow by transaction hash"""
    try:
        result = escrow_lookup.lookup_escrow_by_transaction(tx_hash)
        
        if not result["success"]:
            raise HTTPException(status_code=404, detail=result["error"])
        
        return result
        
    except Exception as e:
        logger.error(f"Transaction lookup API error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/escrow/condition/generate")
async def generate_condition(request: ConditionGenerateRequest):
    """Generate crypto-condition for conditional escrows"""
    try:
        if request.condition_type == "standard":
            preimage = None
            if request.custom_preimage:
                preimage = bytes.fromhex(request.custom_preimage)
            result = condition_generator.generate_standard_condition(preimage)
        
        elif request.condition_type == "business":
            if not request.business_secret:
                raise HTTPException(status_code=400, detail="business_secret required for business conditions")
            result = condition_generator.generate_business_condition(
                request.business_secret,
                request.business_identifier
            )
        
        else:
            raise HTTPException(status_code=400, detail="Invalid condition_type")
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
        
    except Exception as e:
        logger.error(f"Generate condition API error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/escrow/condition/verify")
async def verify_condition(condition: str, fulfillment: str):
    """Verify that a fulfillment satisfies a condition"""
    try:
        result = condition_generator.verify_fulfillment(condition, fulfillment)
        return result
        
    except Exception as e:
        logger.error(f"Verify condition API error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/escrow/monitor/expiring")
async def monitor_expiring_escrows(accounts: str, hours: int = 24):
    """Monitor escrows expiring within specified hours"""
    try:
        account_list = accounts.split(",")
        result = escrow_lookup.monitor_escrow_expiration(account_list, hours)
        return result
        
    except Exception as e:
        logger.error(f"Monitor expiring API error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/escrow/statistics")
async def get_escrow_statistics(accounts: str):
    """Get comprehensive escrow statistics"""
    try:
        account_list = accounts.split(",")
        result = escrow_lookup.get_escrow_statistics(account_list)
        return result
        
    except Exception as e:
        logger.error(f"Statistics API error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/escrow/ledger/info")
async def get_ledger_info():
    """Get current XRPL ledger information"""
    try:
        result = escrow_lookup.get_current_ledger_info()
        return result
        
    except Exception as e:
        logger.error(f"Ledger info API error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/escrow/bulk/cancel_expired")
async def bulk_cancel_expired(background_tasks: BackgroundTasks, accounts: str):
    """Bulk cancel expired escrows (background task)"""
    try:
        account_list = accounts.split(",")
        
        # This would require a service wallet for bulk operations
        # In production, implement proper authentication and authorization
        
        def bulk_cancel_task():
            logger.info(f"Starting bulk cancellation for {len(account_list)} accounts")
            # Implementation would go here
            pass
        
        background_tasks.add_task(bulk_cancel_task)
        
        return {
            "message": "Bulk cancellation task started",
            "accounts": len(account_list),
            "status": "processing"
        }
        
    except Exception as e:
        logger.error(f"Bulk cancel API error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "FUNNY MIRRORS ESCROW API",
        "timestamp": datetime.now().isoformat()
    }

def main():
    """Run the escrow API server"""
    print("FUNNY MIRRORS ESCROW API SERVER")
    print("Enterprise XRPL Escrow Services")
    print("Starting server on http://0.0.0.0:8000")
    print("API Documentation: http://0.0.0.0:8000/api/escrow/docs")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        access_log=True
    )

if __name__ == "__main__":
    main()
