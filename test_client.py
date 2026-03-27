import requests

# 1. The URL of your local Flask server (running on your PC)
SERVER_URL = "http://localhost:5000/process"

# 2. Path to the sample audio file you just created
AUDIO_FILE_PATH = "sample.wav" 

def test_server():
    print(f"Reading audio file: {AUDIO_FILE_PATH}...")
    try:
        with open(AUDIO_FILE_PATH, "rb") as f:
            raw_audio_data = f.read()
    except FileNotFoundError:
        print(f"Error: Could not find '{AUDIO_FILE_PATH}'. Please put a small .wav file in the same folder.")
        return

    print("Sending raw audio data to the server, just like the ESP32 would...")
    
    # Send the POST request with the raw bytes
    try:
        response = requests.post(SERVER_URL, data=raw_audio_data)
        
        # Print the results
        print("\n--- Server Response ---")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Text from AI: {result.get('text')}")
            print(f"Audio URL: {result.get('audio_url')}")
            print("\nSuccess! The server processed the audio perfectly.")
        else:
            print(f"Error from server: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the server. Is server.py running?")

if __name__ == "__main__":
    test_server()