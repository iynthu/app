from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
import fal_client
import base64
import httpx

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class StatusCheckCreate(BaseModel):
    client_name: str

class TryOnRequest(BaseModel):
    person_image: str  # base64 encoded
    garment_image: str  # base64 encoded

class TryOnResponse(BaseModel):
    result_image: str  # base64 encoded
    success: bool
    message: Optional[str] = None

class TryOnHistory(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    person_image: str
    garment_image: str
    result_image: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

# Helper function to convert base64 to URL for fal.ai
async def upload_base64_to_fal(base64_str: str) -> str:
    """Convert base64 image to URL that fal.ai can use"""
    try:
        # Remove data URL prefix if present
        if 'base64,' in base64_str:
            base64_str = base64_str.split('base64,')[1]
        
        # Decode base64 to bytes
        image_bytes = base64.b64decode(base64_str)
        
        # Upload to fal.ai storage
        url = await fal_client.upload_async(image_bytes, "image/jpeg")
        return url
    except Exception as e:
        logger.error(f"Error uploading image to fal.ai: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Failed to process image: {str(e)}")

async def download_image_as_base64(url: str) -> str:
    """Download image from URL and convert to base64"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            response.raise_for_status()
            image_bytes = response.content
            base64_str = base64.b64encode(image_bytes).decode('utf-8')
            return f"data:image/jpeg;base64,{base64_str}"
    except Exception as e:
        logger.error(f"Error downloading image: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to download result: {str(e)}")

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Virtual Try-On API"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.dict()
    status_obj = StatusCheck(**status_dict)
    _ = await db.status_checks.insert_one(status_obj.dict())
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find().to_list(1000)
    return [StatusCheck(**status_check) for status_check in status_checks]

@api_router.post("/try-on", response_model=TryOnResponse)
async def virtual_try_on(request: TryOnRequest):
    """Virtual try-on endpoint using fal.ai FASHN Try-On model (or mock mode)"""
    try:
        logger.info("Starting virtual try-on process...")
        
        # Check if mock mode is enabled
        mock_mode = os.environ.get('MOCK_MODE', 'false').lower() == 'true'
        
        if mock_mode:
            logger.info("🎭 MOCK MODE: Simulating virtual try-on (real fal.ai disabled)")
            # Simulate processing time
            import asyncio
            await asyncio.sleep(2)
            
            # In mock mode, return the person image as the result
            # In a real implementation, you could use PIL to overlay images
            result_base64 = request.person_image
            
            # Save to history
            history = TryOnHistory(
                person_image=request.person_image,
                garment_image=request.garment_image,
                result_image=result_base64
            )
            await db.try_on_history.insert_one(history.dict())
            
            logger.info("✅ MOCK: Virtual try-on completed (demo mode)")
            return TryOnResponse(
                result_image=result_base64,
                success=True,
                message="✨ Try-on completed! (Demo Mode - showing your photo. Add fal.ai credits for real AI try-on)"
            )
        
        # Real fal.ai implementation
        # Upload images to fal.ai
        person_url = await upload_base64_to_fal(request.person_image)
        garment_url = await upload_base64_to_fal(request.garment_image)
        
        logger.info(f"Images uploaded. Person: {person_url[:50]}... Garment: {garment_url[:50]}...")
        
        # Call fal.ai virtual try-on API
        handler = await fal_client.submit_async(
            "fal-ai/fashn/tryon/v1.6",
            arguments={
                "model_image": person_url,
                "garment_image": garment_url,
                "category": "tops"  # for t-shirts and upper body
            }
        )
        
        logger.info("Waiting for fal.ai processing...")
        result = await handler.get()
        
        logger.info(f"Got result from fal.ai: {result}")
        
        # Extract result image URL
        if result and 'image' in result and 'url' in result['image']:
            result_url = result['image']['url']
            logger.info(f"Result image URL: {result_url}")
            
            # Download and convert to base64
            result_base64 = await download_image_as_base64(result_url)
            
            # Save to history
            history = TryOnHistory(
                person_image=request.person_image,
                garment_image=request.garment_image,
                result_image=result_base64
            )
            await db.try_on_history.insert_one(history.dict())
            
            logger.info("Virtual try-on completed successfully!")
            return TryOnResponse(
                result_image=result_base64,
                success=True,
                message="Try-on completed successfully!"
            )
        else:
            logger.error(f"Unexpected result format: {result}")
            raise HTTPException(status_code=500, detail="Unexpected response from fal.ai")
            
    except Exception as e:
        logger.error(f"Error in virtual try-on: {str(e)}")
        return TryOnResponse(
            result_image="",
            success=False,
            message=f"Error: {str(e)}"
        )

@api_router.get("/history", response_model=List[TryOnHistory])
async def get_history():
    """Get try-on history"""
    try:
        history = await db.try_on_history.find().sort("timestamp", -1).to_list(50)
        return [TryOnHistory(**item) for item in history]
    except Exception as e:
        logger.error(f"Error fetching history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()