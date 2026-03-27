# Install required new packages before running:
# pip install google-genai openai flask gtts

import os
from flask import Flask, request, jsonify, send_from_directory
from google import genai
from gtts import gTTS
from openai import OpenAI

app = Flask(__name__)

# --- CONFIGURATION (PUT YOUR KEYS HERE) ---
GEMINI_API_KEY = "AIzaSyAiTZFvHXl0ZDQ8KHUl8GagRJ5qzFCRZzw"
OPENAI_API_KEY = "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"

# Initialize Clients with modern SDKs
gemini_client = genai.Client(api_key=GEMINI_API_KEY)
openai_client = OpenAI(api_key=OPENAI_API_KEY)

# Ensure the static folder exists for audio files
if not os.path.exists('static'):
    os.makedirs('static')

@app.route('/process', methods=['POST'])
def process_request():
    try:
        # 1. RECEIVE RAW BYTES FROM ESP32
        raw_audio = request.data
        if not raw_audio:
            return jsonify({"error": "No data received"}), 400

        audio_path = "input.wav"
        with open(audio_path, "wb") as f:
            f.write(raw_audio)

        # 2. SPEECH TO TEXT (Whisper - Updated v1.0+ Syntax)
        with open(audio_path, "rb") as f:
            transcript = openai_client.audio.transcriptions.create(
                model="whisper-1", 
                file=f
            )
        user_text = transcript.text
        print(f"User said: {user_text}")

        # 3. AI BRAIN & TRANSLATION (Gemini - New google-genai SDK)
        prompt = f"The user said: '{user_text}'. Respond briefly. If it is a translation request, provide only the translation."
        response = gemini_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        ai_response_text = response.text
        print(f"AI Response: {ai_response_text}")

        # 4. TEXT TO SPEECH (gTTS)
        tts = gTTS(text=ai_response_text, lang='en') 
        output_filename = "output.mp3"
        tts.save(os.path.join('static', output_filename))

        # 5. SEND BACK JSON (Text + Audio Link)
        # REPLACE '192.168.1.XX' with your Computer's Local IP
        server_ip = "192.168.56.1" 
        return jsonify({
            "text": ai_response_text,
            "audio_url": f"http://{server_ip}:5000/static/{output_filename}"
        })

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/static/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)