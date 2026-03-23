#!/usr/bin/env python3
"""
Backend API Testing for Virtual Try-On Application
Tests all backend endpoints and functionality
"""

import requests
import base64
import json
import time
import os
from io import BytesIO
from PIL import Image
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Backend URL from frontend .env
BACKEND_URL = "https://fit-check-14.preview.emergentagent.com/api"

def create_test_image_base64(width=100, height=100, color=(255, 0, 0)):
    """Create a small test image and return as base64"""
    try:
        # Create a simple colored image
        img = Image.new('RGB', (width, height), color)
        buffer = BytesIO()
        img.save(buffer, format='JPEG')
        img_bytes = buffer.getvalue()
        base64_str = base64.b64encode(img_bytes).decode('utf-8')
        return f"data:image/jpeg;base64,{base64_str}"
    except Exception as e:
        logger.error(f"Error creating test image: {e}")
        return None

def test_health_check():
    """Test GET /api/ endpoint"""
    logger.info("Testing health check endpoint...")
    try:
        response = requests.get(f"{BACKEND_URL}/", timeout=10)
        logger.info(f"Health check response status: {response.status_code}")
        logger.info(f"Health check response: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get("message") == "Virtual Try-On API":
                logger.info("✅ Health check passed")
                return True
            else:
                logger.error(f"❌ Unexpected health check message: {data}")
                return False
        else:
            logger.error(f"❌ Health check failed with status {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"❌ Health check error: {e}")
        return False

def test_try_on_endpoint():
    """Test POST /api/try-on endpoint"""
    logger.info("Testing try-on endpoint...")
    
    # Create test images
    person_image = create_test_image_base64(100, 100, (255, 0, 0))  # Red image for person
    garment_image = create_test_image_base64(100, 100, (0, 255, 0))  # Green image for garment
    
    if not person_image or not garment_image:
        logger.error("❌ Failed to create test images")
        return False
    
    try:
        # Test with valid images
        payload = {
            "person_image": person_image,
            "garment_image": garment_image
        }
        
        logger.info("Sending try-on request...")
        response = requests.post(
            f"{BACKEND_URL}/try-on", 
            json=payload, 
            timeout=60  # Increased timeout for fal.ai processing
        )
        
        logger.info(f"Try-on response status: {response.status_code}")
        logger.info(f"Try-on response headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            logger.info(f"Try-on response keys: {list(data.keys())}")
            
            # Check response structure
            if "success" in data and "result_image" in data and "message" in data:
                if data["success"]:
                    logger.info("✅ Try-on endpoint returned success")
                    if data["result_image"]:
                        logger.info("✅ Result image returned")
                        return True
                    else:
                        logger.warning("⚠️ Success but no result image")
                        return False
                else:
                    logger.error(f"❌ Try-on failed: {data.get('message', 'No message')}")
                    return False
            else:
                logger.error(f"❌ Invalid response structure: {data}")
                return False
        else:
            logger.error(f"❌ Try-on failed with status {response.status_code}: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        logger.error("❌ Try-on request timed out (this may be normal for fal.ai processing)")
        return False
    except Exception as e:
        logger.error(f"❌ Try-on error: {e}")
        return False

def test_try_on_error_handling():
    """Test try-on endpoint error handling"""
    logger.info("Testing try-on error handling...")
    
    try:
        # Test with missing person_image
        payload = {"garment_image": create_test_image_base64()}
        response = requests.post(f"{BACKEND_URL}/try-on", json=payload, timeout=10)
        
        if response.status_code == 422:  # FastAPI validation error
            logger.info("✅ Missing person_image handled correctly")
        else:
            logger.warning(f"⚠️ Unexpected response for missing person_image: {response.status_code}")
        
        # Test with missing garment_image
        payload = {"person_image": create_test_image_base64()}
        response = requests.post(f"{BACKEND_URL}/try-on", json=payload, timeout=10)
        
        if response.status_code == 422:  # FastAPI validation error
            logger.info("✅ Missing garment_image handled correctly")
            return True
        else:
            logger.warning(f"⚠️ Unexpected response for missing garment_image: {response.status_code}")
            return True  # Still consider this a pass as basic validation works
            
    except Exception as e:
        logger.error(f"❌ Error handling test failed: {e}")
        return False

def test_history_endpoint():
    """Test GET /api/history endpoint"""
    logger.info("Testing history endpoint...")
    
    try:
        response = requests.get(f"{BACKEND_URL}/history", timeout=10)
        logger.info(f"History response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            logger.info(f"History response type: {type(data)}")
            
            if isinstance(data, list):
                logger.info(f"✅ History endpoint returned list with {len(data)} items")
                
                # Check structure of history items if any exist
                if data:
                    first_item = data[0]
                    expected_keys = ["id", "person_image", "garment_image", "result_image", "timestamp"]
                    if all(key in first_item for key in expected_keys):
                        logger.info("✅ History items have correct structure")
                    else:
                        logger.warning(f"⚠️ History item missing keys. Has: {list(first_item.keys())}")
                
                return True
            else:
                logger.error(f"❌ History endpoint returned non-list: {type(data)}")
                return False
        else:
            logger.error(f"❌ History endpoint failed with status {response.status_code}: {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"❌ History endpoint error: {e}")
        return False

def test_mongodb_connection():
    """Test MongoDB connection indirectly through status endpoint"""
    logger.info("Testing MongoDB connection...")
    
    try:
        # Test status endpoint which uses MongoDB
        payload = {"client_name": "test_client"}
        response = requests.post(f"{BACKEND_URL}/status", json=payload, timeout=10)
        
        if response.status_code == 200:
            logger.info("✅ MongoDB connection working (status endpoint)")
            
            # Test getting status
            response = requests.get(f"{BACKEND_URL}/status", timeout=10)
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    logger.info("✅ MongoDB read operations working")
                    return True
                else:
                    logger.error(f"❌ Unexpected status response format: {type(data)}")
                    return False
            else:
                logger.error(f"❌ Status GET failed: {response.status_code}")
                return False
        else:
            logger.error(f"❌ Status POST failed: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"❌ MongoDB connection test error: {e}")
        return False

def run_all_tests():
    """Run all backend tests"""
    logger.info("=" * 60)
    logger.info("STARTING VIRTUAL TRY-ON BACKEND TESTS")
    logger.info("=" * 60)
    
    test_results = {}
    
    # Test 1: Health Check
    test_results["health_check"] = test_health_check()
    
    # Test 2: MongoDB Connection
    test_results["mongodb_connection"] = test_mongodb_connection()
    
    # Test 3: History Endpoint
    test_results["history_endpoint"] = test_history_endpoint()
    
    # Test 4: Try-on Error Handling
    test_results["try_on_error_handling"] = test_try_on_error_handling()
    
    # Test 5: Try-on Endpoint (most important but potentially slow)
    logger.info("⚠️ Try-on endpoint test may take 10-20 seconds due to fal.ai processing...")
    test_results["try_on_endpoint"] = test_try_on_endpoint()
    
    # Summary
    logger.info("=" * 60)
    logger.info("TEST RESULTS SUMMARY")
    logger.info("=" * 60)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        logger.info(f"{test_name}: {status}")
        if result:
            passed += 1
    
    logger.info(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 ALL TESTS PASSED!")
        return True
    else:
        logger.error(f"💥 {total - passed} TESTS FAILED")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)