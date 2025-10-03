# 🚀 Deploy to Render.com

## 📋 **Step-by-Step Deployment Guide**

### **1. Prepare Your Repository**
- ✅ All files are ready for deployment
- ✅ `Procfile` created for Render
- ✅ `runtime.txt` specifies Python version
- ✅ `requirements.txt` includes all dependencies

### **2. Deploy to Render**

#### **Option A: Connect GitHub Repository**
1. **Push to GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/yourusername/phone-assistant.git
   git push -u origin main
   ```

2. **Connect to Render:**
   - Go to [render.com](https://render.com)
   - Sign up/Login
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Select your repository

#### **Option B: Direct Deploy (No GitHub)**
1. **Create Render account**
2. **Click "New +" → "Web Service"**
3. **Upload your project files directly**

### **3. Configure Environment Variables**
In Render dashboard, add these environment variables:
```
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1234567890
GEMINI_API_KEY=your_gemini_api_key
SECRET_KEY=your_secret_key_here
FLASK_ENV=production
```

### **4. Deploy Settings**
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:app`
- **Python Version:** 3.11.0

### **5. Get Your Webhook URL**
After deployment, you'll get a URL like:
```
https://your-app-name.onrender.com
```

**Your webhook URL will be:**
```
https://your-app-name.onrender.com/webhook
```

### **6. Update Twilio Configuration**
1. Go to [Twilio Console](https://console.twilio.com)
2. Click on your phone number
3. Update Voice webhook to: `https://your-app-name.onrender.com/webhook`
4. Save configuration

### **7. Test Your Assistant**
Call your Twilio number and start talking to your AI assistant! 🎯

## 🔧 **Troubleshooting**

- **Build fails:** Check `requirements.txt` and `runtime.txt`
- **App crashes:** Check environment variables are set
- **Webhook not working:** Verify URL in Twilio console
- **Audio issues:** Check WebSocket connection

## 📞 **Demo Ready!**
Your phone assistant is now live and ready to showcase Gemini Realtime API! 🚀
