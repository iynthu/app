# 🚀 Quick Start Guide

## Your Virtual Try-On App is Ready!

### 📱 Access Your App

**Web Preview**: https://fit-check-14.preview.emergentagent.com

**Mobile (Expo Go)**:
1. Install Expo Go app on your phone
2. Scan the QR code from the terminal
3. App will open on your device

---

## ⚡ Quick Test (Demo Mode - Currently Active)

The app is running in **DEMO MODE** which simulates AI processing:

1. Open the app on web or mobile
2. Tap "Your Photo" → Select "Camera" or "Gallery"
3. Tap "Clothing" → Select a t-shirt image
4. Tap "Try It On" button
5. Wait 2 seconds
6. See your photo displayed as result (demo)

✅ **What works now:**
- Full UI/UX experience
- Camera and gallery access
- Image selection and preview
- Loading states and animations
- History storage in database
- All mobile interactions

⚠️ **Demo Mode Note**: Currently shows your photo back as the result since we're not calling the real AI (to save on API credits).

---

## 🔥 Enable REAL AI Try-On

To activate the actual AI virtual try-on:

### Step 1: Add Credits to fal.ai
1. Go to: https://fal.ai/dashboard/billing
2. Add balance to your account (starts at ~$10)
3. Cost: ~$0.075 per try-on

### Step 2: Disable Mock Mode
Edit `/app/backend/.env` and change:
```env
MOCK_MODE="false"  # Change from "true" to "false"
```

### Step 3: Restart Backend
```bash
sudo supervisorctl restart backend
```

🎉 **Done!** Now the app will use real AI to show clothes on your photo!

---

## 🎯 Features

✅ **Camera Support**: Take photos directly in the app  
✅ **Gallery Upload**: Choose existing photos  
✅ **Upper Body Try-On**: Works with t-shirts, tops, jackets  
✅ **Mobile Optimized**: Beautiful UI with smooth animations  
✅ **History**: All try-ons saved to database  
✅ **Cross-Platform**: Works on iOS, Android, and Web  

---

## 📊 Project Structure

```
/app
├── backend/
│   ├── server.py          # FastAPI server with fal.ai integration
│   └── .env               # Config (MOCK_MODE setting here)
├── frontend/
│   ├── app/
│   │   └── index.tsx      # Main app UI
│   └── app.json           # Expo config with permissions
└── README_VIRTUAL_TRYON.md  # Full documentation
```

---

## 🐛 Common Issues

### "Cannot access camera"
- Grant camera permissions in device settings
- Restart the app

### "Try-on taking too long"
- Demo mode: Should take 2 seconds
- Real mode: Can take 10-20 seconds (normal)

### Want to test more?
- Try different photos of people
- Try different clothing images
- Works best with clear, front-facing images

---

## 💡 Tips for Best Results (Real Mode)

**For Person Photos:**
- Stand straight, facing camera
- Good lighting
- Upper body clearly visible
- Plain background helps

**For Clothing Images:**
- T-shirt laid flat OR on model
- Front view
- Clear image
- No heavy filters

---

## 📞 Support

- **Full Documentation**: See `README_VIRTUAL_TRYON.md`
- **Backend Logs**: `sudo supervisorctl tail -f backend`
- **Frontend Logs**: Check Expo DevTools in terminal

---

## 🎉 You're All Set!

Your virtual try-on app is fully functional. Test it in demo mode now, and when you're ready for real AI results, just follow the steps above to enable fal.ai integration.

**Have fun trying on virtual clothes!** 👕✨
