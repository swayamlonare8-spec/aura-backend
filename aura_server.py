# aura_server.py  -- FINAL CORRECTED VERSION
#
# Run once before first time:
# pip install flask flask-cors google-cloud-dialogflow google-auth

import os
import uuid
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# ---------- CONFIGURATION ----------
JSON_KEYFILE = "aura-sino-6ce38945e511.json"   # your Dialogflow JSON key file
PROJECT_ID = "aura-sino"                       # your Google Cloud Project ID
# -----------------------------------

# Make sure the key file exists
KEYPATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), JSON_KEYFILE)
if not os.path.exists(KEYPATH):
    raise FileNotFoundError(f"Service account JSON not found at: {KEYPATH}")

# Import Google libraries AFTER confirming key path
from google.cloud import dialogflow_v2 as dialogflow
from google.oauth2 import service_account

# Create credentials and Dialogflow client
credentials = service_account.Credentials.from_service_account_file(KEYPATH)
session_client = dialogflow.SessionsClient(credentials=credentials)

# Flask setup
app = Flask(__name__)
CORS(app)  # allow local web app to talk to backend

def detect_intent_text(session_id, text, language_code="en-US"):
    """Send user text to Dialogflow and return response."""
    # <-- CORRECTED: use session_client.session_path(project, session) -->
    session = session_client.session_path(PROJECT_ID, session_id)
    text_input = dialogflow.TextInput(text=text, language_code=language_code)
    query_input = dialogflow.QueryInput(text=text_input)
    response = session_client.detect_intent(request={"session": session, "query_input": query_input})
    result = response.query_result
    return result.fulfillment_text or "Sorry, I couldn't find an answer."

@app.route("/", methods=["GET"])
def home():
    """Serve index.html file."""
    base = os.path.dirname(os.path.abspath(__file__))
    return send_from_directory(base, "index.html")

@app.route("/chat", methods=["POST"])
def chat():
    """Handle user messages from the web chat UI."""
    data = request.get_json(force=True, silent=True)
    print("RECEIVED from frontend:", data)
    if not data or "message" not in data:
        print("Bad request")
        return jsonify({"error": "Invalid request"}), 400

    user_message = data["message"].strip()
    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    session_id = data.get("session_id") or str(uuid.uuid4())
    try:
        bot_reply = detect_intent_text(session_id, user_message)
        print("Dialogflow replied:", repr(bot_reply))
        return jsonify({"reply": bot_reply})
    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        print("Exception in chat():\n", tb)
        return tb, 500, {'Content-Type':'text/plain'}

if __name__ == "__main__":
    print("\n🚀 Starting AURA backend...")
    print(f"   Project ID: {PROJECT_ID}")
    print(f"   Using key file: {JSON_KEYFILE}")
    print("   Open in browser: http://127.0.0.1:8080/\n")
    # <-- CORRECTED: removed ** from debug=True -->
    app.run(host='0.0.0.0', port=8080, debug=True)
