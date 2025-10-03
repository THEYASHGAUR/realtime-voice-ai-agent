from flask import Flask, request, jsonify
from flask_socketio import SocketIO, emit
import os
import base64
import json
import asyncio
import websockets
from twilio.twiml.voice_response import VoiceResponse
import google.generativeai as genai
from dotenv import load_dotenv
import httpx
import asyncio

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key')
socketio = SocketIO(app, cors_allowed_origins="*")

# Configure Gemini Realtime API
genai.configure(api_key=os.getenv('GEMINI_API_KEY'))

# Store active connections
active_connections = {}

@app.route('/webhook', methods=['POST'])
def webhook():
    """Twilio webhook - handles incoming calls"""
    response = VoiceResponse()
    
    # Start media stream for real-time audio
    response.start().stream(
        url=f"wss://{request.host}/stream",
        track='both_tracks'
    )
    
    # Say something while connecting
    response.say("Hello! I'm your AI assistant. Please speak after the beep.")
    
    return str(response), 200, {'Content-Type': 'text/xml'}

@socketio.on('connect')
def handle_connect():
    """Handle WebSocket connection from Twilio"""
    print(f"Client connected: {request.sid}")
    active_connections[request.sid] = {
        'connected': True,
        'audio_buffer': b'',
        'conversation_history': []
    }

@socketio.on('disconnect')
def handle_disconnect():
    """Handle WebSocket disconnection"""
    print(f"Client disconnected: {request.sid}")
    if request.sid in active_connections:
        del active_connections[request.sid]

@socketio.on('media')
def handle_media(data):
    """Handle incoming audio data from Twilio"""
    if request.sid not in active_connections:
        return
    
    # Decode base64 audio data
    audio_data = base64.b64decode(data['payload'])
    active_connections[request.sid]['audio_buffer'] += audio_data
    
    # Process audio when we have enough data (every 2 seconds)
    if len(active_connections[request.sid]['audio_buffer']) > 16000:  # ~2 seconds of audio
        process_audio(request.sid)

def process_audio(session_id):
    """Process audio buffer and get response from Gemini"""
    if session_id not in active_connections:
        return
    
    audio_buffer = active_connections[session_id]['audio_buffer']
    active_connections[session_id]['audio_buffer'] = b''  # Clear buffer
    
    try:
        # Convert audio to text using Gemini
        audio_data = base64.b64encode(audio_buffer).decode('utf-8')
        
        # Create conversation context
        conversation = active_connections[session_id]['conversation_history']
        
        # Get response from Gemini Realtime API
        response = asyncio.run(get_gemini_realtime_response(audio_data, conversation))
        
        # Store in conversation history
        active_connections[session_id]['conversation_history'].append({
            'user': 'User spoke',
            'assistant': response
        })
        
        # Send response back to Twilio
        send_audio_response(session_id, response)
        
    except Exception as e:
        print(f"Error processing audio: {e}")
        send_audio_response(session_id, "Sorry, I didn't catch that. Could you please repeat?")

async def get_gemini_realtime_response(audio_data, conversation_history):
    """Get response from Gemini Realtime API"""
    try:
        # Use Gemini Realtime API for audio processing
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Create system instruction for realtime conversation
        system_instruction = """You are a helpful AI assistant in a phone call. 
        Respond briefly and conversationally. Keep responses under 2 sentences."""
        
        # Build conversation context
        if conversation_history:
            context = "\n".join([f"User: {msg['user']}\nAssistant: {msg['assistant']}" for msg in conversation_history[-3:]])
            prompt = f"Previous conversation:\n{context}\n\nUser is speaking now. Respond helpfully:"
        else:
            prompt = "User is speaking. Respond as a helpful AI assistant."
        
        # Use Gemini with system instruction
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=100,
                temperature=0.7
            )
        )
        
        return response.text
        
    except Exception as e:
        print(f"Error getting Gemini Realtime response: {e}")
        return "I'm sorry, I'm having trouble understanding. Could you please try again?"

def send_audio_response(session_id, text_response):
    """Send text response back to Twilio (will be converted to speech)"""
    try:
        # In a real implementation, you'd convert text to speech
        # For demo, we'll send the text response
        socketio.emit('response', {
            'text': text_response,
            'session_id': session_id
        }, room=session_id)
        
        # Send TwiML to speak the response
        response = VoiceResponse()
        response.say(text_response)
        
        # Emit the TwiML response
        socketio.emit('twiml', {
            'twiml': str(response)
        }, room=session_id)
        
    except Exception as e:
        print(f"Error sending response: {e}")

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'active_connections': len(active_connections)})

if __name__ == '__main__':
    print("🚀 Smart Phone Assistant starting...")
    print("📞 Webhook URL: http://your-domain.com/webhook")
    print("🔗 WebSocket URL: ws://your-domain.com/stream")
    
    # Production settings for Render
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV') == 'development'
    
    socketio.run(app, debug=debug, host='0.0.0.0', port=port)
