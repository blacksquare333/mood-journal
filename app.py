from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from supabase import create_client
from dotenv import load_dotenv
import os
import requests

app = Flask(__name__)
CORS(app)

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

@app.route("/")
def index():
    return send_from_directory(".", "index.html")
@app.route("/mood-journal", methods=["POST"])
def mood_journal():
    data = request.json
    mood = data.get("mood")
    
    prompt = f"please write a advice for me based on my mood: {mood}"

    response = requests.post(
        "https://api.deepseek.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
            "Content-Type": "application/json"
        },
            json={
                "model": "deepseek-chat",
                "messages":[{"role": "user", "content" : prompt}]

    }    )
    result=response.json()
    advice = result['choices'][0]['message']['content']
    supabase.table("mood-journal_logs").insert({"mood": mood, "advice": advice}).execute()

    return jsonify({"advice": advice})

if __name__ == "__main__":
    port = int(os.environ.get("PORT",5000))
    app.run(host="0.0.0.0", port=port, debug=False)
