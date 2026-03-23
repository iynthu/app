# 🎨 Virtual Try-On App

A mobile-first virtual try-on application that allows users to see how clothing items look on them using AI-powered image processing.

## ✨ Features

- 📸 **Camera & Gallery Support**: Take photos or upload from gallery
- 👕 **Upper Body Try-On**: Virtual try-on for t-shirts and tops
- 🎭 **Demo Mode**: Functional mock mode for testing without API credits
- 📱 **Mobile-First Design**: Beautiful, responsive UI optimized for mobile devices
- 💾 **History Tracking**: Saves all try-on sessions to MongoDB
- ⚡ **Fast & Intuitive**: Simple 3-step process with loading indicators

## 🏗️ Architecture

### Backend (FastAPI)
- **Framework**: FastAPI with async support
- **Database**: MongoDB for history storage
- **AI Integration**: fal.ai FASHN Try-On V1.6 model
- **Image Processing**: Base64 encoding/decoding for mobile compatibility
- **Mock Mode**: Built-in demo mode for testing

### Frontend (Expo/React Native)
- **Framework**: Expo with React Native
- **Navigation**: File-based routing with expo-router
- **Image Handling**: expo-image-picker for camera and gallery
- **UI/UX**: Native mobile components with SafeAreaView
- **Permissions**: Proper iOS and Android permission handling

## 🚀 Getting Started

### Prerequisites
- Backend is running on port 8001
- Frontend is running on port 3000
- MongoDB is running locally

### Access the App
- **Web Preview**: https://fit-check-14.preview.emergentagent.com
- **Mobile**: Scan the Expo Go QR code

### Current Status
✅ **DEMO MODE ACTIVE**: The app is currently running in mock mode
- Takes your photo and clothing photo
- Simulates AI processing (2 seconds)
- Returns your photo as the result (demo)
- All UI/UX features fully functional

## 🔧 Configuration

### Backend Environment Variables
Located in `/app/backend/.env`:

```env
MONGO_URL="mongodb://localhost:27017"
DB_NAME="test_database"
FAL_KEY="your-fal-api-key"
MOCK_MODE="true"  # Set to "false" to enable real AI
```

### Enabling Real AI Try-On

To activate the real fal.ai virtual try-on:

1. **Add credits to your fal.ai account**:
   - Visit: https://fal.ai/dashboard/billing
   - Add balance to your account

2. **Disable mock mode**:
   ```bash
   # Edit /app/backend/.env
   MOCK_MODE="false"
   ```

3. **Restart backend**:
   ```bash
   sudo supervisorctl restart backend
   ```

That's it! The app will now use real AI processing.

## 📱 How to Use

1. **Select Your Photo**
   - Tap "Your Photo" section
   - Choose "Camera" to take a photo or "Gallery" to upload
   - Make sure you're clearly visible in the photo

2. **Select Clothing**
   - Tap "Clothing" section
   - Choose an image of a t-shirt or top
   - Works best with clear, front-facing clothing images

3. **Try It On**
   - Tap the "Try It On" button
   - Wait 2-20 seconds (depending on mode)
   - View your result!

## 🎯 API Endpoints

### Backend Endpoints

#### Health Check
```bash
GET /api/
Response: {"message": "Virtual Try-On API"}
```

#### Virtual Try-On
```bash
POST /api/try-on
Content-Type: application/json

Body:
{
  "person_image": "data:image/jpeg;base64,/9j/4AAQ...",
  "garment_image": "data:image/jpeg;base64,/9j/4AAQ..."
}

Response:
{
  "result_image": "data:image/jpeg;base64,/9j/4AAQ...",
  "success": true,
  "message": "Try-on completed successfully!"
}
```

#### Get History
```bash
GET /api/history
Response: [
  {
    "id": "uuid",
    "person_image": "base64...",
    "garment_image": "base64...",
    "result_image": "base64...",
    "timestamp": "2026-03-23T12:30:00"
  }
]
```

## 📦 Dependencies

### Backend
- fastapi==0.110.1
- fal-client==0.13.1
- motor==3.3.1 (MongoDB async driver)
- httpx (for image downloads)
- python-dotenv

### Frontend
- expo@54.0.33
- react-native@0.81.5
- expo-image-picker@55.0.13
- expo-router@6.0.22
- @expo/vector-icons@15.0.3
- react-native-safe-area-context@5.6.0

## 🔐 Permissions

### iOS (app.json)
```json
"ios": {
  "infoPlist": {
    "NSCameraUsageDescription": "Take photos for virtual try-on",
    "NSPhotoLibraryUsageDescription": "Choose photos from your gallery"
  }
}
```

### Android (app.json)
```json
"android": {
  "permissions": [
    "CAMERA",
    "READ_EXTERNAL_STORAGE",
    "WRITE_EXTERNAL_STORAGE",
    "READ_MEDIA_IMAGES"
  ]
}
```

## 🐛 Troubleshooting

### "Try-on failed" error
- **In Mock Mode**: Check backend logs for errors
- **Real Mode**: Verify fal.ai account has sufficient credits

### Images not showing
- Ensure images are in base64 format
- Check network connectivity
- Verify backend is running

### Camera/Gallery not working
- Grant camera and photo library permissions
- Restart the app after granting permissions
- Check device settings for app permissions

## 🎨 Customization

### Changing Try-On Model
To use a different fal.ai model, edit `/app/backend/server.py`:

```python
handler = await fal_client.submit_async(
    "fal-ai/fashn/tryon/v1.6",  # Change this
    arguments={
        "model_image": person_url,
        "garment_image": garment_url,
        "category": "tops"  # or "bottoms", "full"
    }
)
```

Available models:
- `fal-ai/fashn/tryon/v1.6` (recommended)
- `fal-ai/flux-2-lora-gallery/virtual-tryon`
- `fal-ai/cat-vton`
- `fal-ai/leffa/virtual-tryon`

### UI Customization
Edit `/app/frontend/app/index.tsx` to modify:
- Colors and styles (StyleSheet)
- Button labels and messages
- Layout and spacing
- Instructions text

## 💰 Pricing (Real Mode)

When using real fal.ai integration:
- **FASHN Try-On V1.6**: ~$0.075 per generation
- **Processing Time**: 10-20 seconds per try-on

## 📊 Testing

Backend has been fully tested with:
- ✅ Health check endpoint
- ✅ MongoDB connection and operations
- ✅ Try-on endpoint (mock mode)
- ✅ History storage and retrieval
- ✅ Error handling

## 🚦 Status

- **Backend**: ✅ Fully functional (mock mode)
- **Frontend**: ✅ Fully functional
- **Database**: ✅ Connected and working
- **AI Integration**: 🎭 Demo mode (activate with credits)

## 📝 Notes

- Images are stored in base64 format for cross-platform compatibility
- All images are saved to MongoDB (consider cleanup strategy for production)
- Mock mode simulates the exact API response structure
- Ready for production once fal.ai credits are added

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section
2. Review backend logs: `sudo supervisorctl tail -f backend`
3. Review frontend logs in Expo DevTools
4. Visit fal.ai documentation: https://fal.ai/models

---

**Built with ❤️ using Expo, FastAPI, and fal.ai**
