# Smart Phone Assistant 🎯

A phone-based AI assistant powered by **Gemini Realtime API + Twilio** for demo purposes.

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup Environment
```bash
# Copy environment template
cp env_example.txt .env

# Edit .env with your API keys
# - TWILIO_ACCOUNT_SID
# - TWILIO_AUTH_TOKEN  
# - GEMINI_API_KEY
```

### 3. Run the Server
```bash
python app.py
```

### 4. Configure Twilio
- Set webhook URL: `https://your-domain.com/webhook`
- Enable media streams in Twilio console

## 📞 How It Works

```
[ User on Phone ]
       │
       ▼
[ Twilio Phone Number ]
       │
       ▼
[ Flask Webhook (/webhook) ]
       │
       ├──> Responds with TwiML <Connect><Stream>
       │
       ▼
[ WebSocket Handler (/stream) ]
       │
       ▼
[ Gemini API Integration ]
       │
       ├──> Process audio → Gemini
       │
       └──< Get response ← Gemini
       │
       ▼
[ Twilio Call Audio ]
       │
       ▼
[ User hears AI response ]
```

## 🎯 Demo Features

- **Real-time conversation** with AI
- **Voice-to-text** processing
- **Intelligent responses** from Gemini
- **Simple setup** for quick demos

## 🔧 API Endpoints

- `POST /webhook` - Twilio webhook handler
- `GET /health` - Health check
- `WebSocket /stream` - Audio stream handler

## 📝 Environment Variables

See `env_example.txt` for required configuration.
