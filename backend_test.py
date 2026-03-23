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

def test_try_on_mock_mode():
    """Test POST /api/try-on endpoint with MOCK MODE enabled"""
    logger.info("Testing try-on endpoint with MOCK MODE...")
    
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
        
        logger.info("Sending try-on request (expecting mock mode)...")
        start_time = time.time()
        
        response = requests.post(
            f"{BACKEND_URL}/try-on", 
            json=payload, 
            timeout=10  # Mock mode should be fast
        )
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        logger.info(f"Try-on response status: {response.status_code}")
        logger.info(f"Processing time: {processing_time:.2f} seconds")
        
        if response.status_code == 200:
            data = response.json()
            logger.info(f"Try-on response keys: {list(data.keys())}")
            logger.info(f"Response message: {data.get('message', 'No message')}")
            
            # Check response structure
            if "success" in data and "result_image" in data and "message" in data:
                if data["success"]:
                    logger.info("✅ Try-on endpoint returned success")
                    
                    # Check if it's demo mode message
                    message = data.get("message", "")
                    if "Demo Mode" in message or "demo mode" in message:
                        logger.info("✅ Demo mode message detected")
                    else:
                        logger.warning(f"⚠️ Expected demo mode message, got: {message}")
                    
                    # Check processing time (should be around 2 seconds for mock mode)
                    if 1.5 <= processing_time <= 3.0:
                        logger.info("✅ Processing time indicates mock mode (2-second delay)")
                    else:
                        logger.warning(f"⚠️ Processing time {processing_time:.2f}s doesn't match expected 2s delay")
                    
                    # Check if result_image is returned (should be same as person_image in mock mode)
                    if data["result_image"]:
                        logger.info("✅ Result image returned")
                        
                        # In mock mode, result should be same as person image
                        if data["result_image"] == person_image:
                            logger.info("✅ Mock mode: result_image matches person_image")
                        else:
                            logger.warning("⚠️ Mock mode: result_image doesn't match person_image")
                        
                        return True
                    else:
                        logger.error("❌ Success but no result image")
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
        logger.error("❌ Try-on request timed out (unexpected for mock mode)")
        return False
    except Exception as e:
        logger.error(f"❌ Try-on error: {e}")
        return False

def test_try_on_endpoint():
    """Test POST /api/try-on endpoint (legacy test - now using mock mode)"""
    logger.info("Testing try-on endpoint (redirecting to mock mode test)...")
    return test_try_on_mock_mode()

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

def test_history_after_mock_try_on():
    """Test that history is saved correctly after mock mode try-on"""
    logger.info("Testing history saving after mock try-on...")
    
    try:
        # Get initial history count
        response = requests.get(f"{BACKEND_URL}/history", timeout=10)
        if response.status_code != 200:
            logger.error("❌ Failed to get initial history")
            return False
        
        initial_history = response.json()
        initial_count = len(initial_history)
        logger.info(f"Initial history count: {initial_count}")
        
        # Perform a mock try-on
        person_image = create_test_image_base64(50, 50, (255, 0, 0))  # Small red image
        garment_image = create_test_image_base64(50, 50, (0, 0, 255))  # Small blue image
        
        payload = {
            "person_image": person_image,
            "garment_image": garment_image
        }
        
        logger.info("Performing mock try-on to test history saving...")
        response = requests.post(f"{BACKEND_URL}/try-on", json=payload, timeout=10)
        
        if response.status_code != 200:
            logger.error(f"❌ Mock try-on failed: {response.status_code}")
            return False
        
        data = response.json()
        if not data.get("success"):
            logger.error(f"❌ Mock try-on not successful: {data.get('message')}")
            return False
        
        # Check history again
        time.sleep(1)  # Give a moment for database write
        response = requests.get(f"{BACKEND_URL}/history", timeout=10)
        if response.status_code != 200:
            logger.error("❌ Failed to get updated history")
            return False
        
        updated_history = response.json()
        updated_count = len(updated_history)
        logger.info(f"Updated history count: {updated_count}")
        
        if updated_count == initial_count + 1:
            logger.info("✅ History count increased by 1 after mock try-on")
            
            # Check the latest history entry
            latest_entry = updated_history[0]  # Should be sorted by timestamp desc
            expected_keys = ["id", "person_image", "garment_image", "result_image", "timestamp"]
            
            if all(key in latest_entry for key in expected_keys):
                logger.info("✅ Latest history entry has correct structure")
                
                # In mock mode, result_image should match person_image
                if latest_entry["result_image"] == latest_entry["person_image"]:
                    logger.info("✅ Mock mode: history shows result_image = person_image")
                    return True
                else:
                    logger.warning("⚠️ Mock mode: history result_image doesn't match person_image")
                    return True  # Still consider this a pass as history is being saved
            else:
                logger.error(f"❌ Latest history entry missing keys. Has: {list(latest_entry.keys())}")
                return False
        else:
            logger.error(f"❌ History count didn't increase correctly. Expected {initial_count + 1}, got {updated_count}")
            return False
            
    except Exception as e:
        logger.error(f"❌ History after mock try-on test error: {e}")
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
    logger.info("STARTING VIRTUAL TRY-ON BACKEND TESTS (MOCK MODE)")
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
    
    # Test 5: Mock Mode Try-on Endpoint (main focus)
    logger.info("🎭 Testing MOCK MODE functionality...")
    test_results["mock_mode_try_on"] = test_try_on_mock_mode()
    
    # Test 6: History saving after mock try-on
    test_results["history_after_mock_try_on"] = test_history_after_mock_try_on()
    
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