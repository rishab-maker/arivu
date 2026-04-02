from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sys
import os

# Add parent directory to path so we can import commands
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import commands
from config import WEB_UI_PORT

static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')
app = Flask(__name__, static_folder=static_dir)
CORS(app)

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/chat', methods=['POST'])
def chat():
    from flask import Response, stream_with_context
    import json

    data = request.json
    text = data.get('text', '')
    
    if not text:
        return jsonify({"matched": False, "response": "No input received."})
    
    print(f"[server] Accessing Core for: '{text}'")
    
    # 1. Check for instant commands
    matched, response = commands.execute(text)
    
    if matched:
        # For instant commands, return a single-chunk stream
        def generate():
            yield json.dumps({"type": "full", "content": response}) + "\n"
        return Response(stream_with_context(generate()), mimetype='application/x-ndjson')

    # 2. For AI Brain requests, stream from Ollama
    from brain import generate_streaming_response
    def generate():
        for chunk in generate_streaming_response(text):
            yield json.dumps({"type": "chunk", "content": chunk}) + "\n"
            
    return Response(stream_with_context(generate()), mimetype='application/x-ndjson')

@app.route('/clear', methods=['POST'])
def clear():
    from brain import clear_memory
    clear_memory()
    return jsonify({"status": "success", "response": "MEMORY PURGED. SYSTEMS REBOOTED."})

@app.route('/get_github', methods=['GET'])
def get_github():
    from dotenv import load_dotenv
    load_dotenv(override=True)
    return jsonify({
        "token": os.getenv("GITHUB_TOKEN", ""),
        "username": os.getenv("GITHUB_USERNAME", "")
    })

@app.route('/update_github', methods=['POST'])
def update_github():
    data = request.json
    token = data.get('token', '')
    username = data.get('username', '')
    
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
    
    # Simple .env update logic
    lines = []
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            lines = f.readlines()
    
    new_lines = []
    token_set = False
    user_set = False
    
    for line in lines:
        if line.startswith('GITHUB_TOKEN='):
            new_lines.append(f"GITHUB_TOKEN={token}\n")
            token_set = True
        elif line.startswith('GITHUB_USERNAME='):
            new_lines.append(f"GITHUB_USERNAME={username}\n")
            user_set = True
        else:
            new_lines.append(line)
            
    if not token_set: new_lines.append(f"GITHUB_TOKEN={token}\n")
    if not user_set: new_lines.append(f"GITHUB_USERNAME={username}\n")
    
    try:
        with open(env_path, 'w') as f:
            f.writelines(new_lines)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    
    return jsonify({"status": "success", "message": "Neural link to GitHub updated, sir."})

@app.route('/get_telegram', methods=['GET'])
def get_telegram():
    load_dotenv()
    return jsonify({
        "token": os.getenv("TELEGRAM_BOT_TOKEN", ""),
        "user_id": os.getenv("TELEGRAM_USER_ID", "")
    })

@app.route('/update_telegram', methods=['POST'])
def update_telegram():
    data = request.json
    token = data.get('token', '')
    user_id = data.get('user_id', '')

    try:
        set_key(".env", "TELEGRAM_BOT_TOKEN", token)
        set_key(".env", "TELEGRAM_USER_ID", user_id)
        # Force reload environment for the current process
        os.environ["TELEGRAM_BOT_TOKEN"] = token
        os.environ["TELEGRAM_USER_ID"] = user_id
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    print(f"🚀 Jarvis Web UI starting at http://localhost:{WEB_UI_PORT}")
    app.run(host='0.0.0.0', port=WEB_UI_PORT, debug=False)
