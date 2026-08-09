from flask import Flask, request, jsonify
import hmac
import hashlib

app = Flask(__name__)
WEBHOOK_SECRET = "super_secret_signing_key_123"

def is_valid_signature(raw_body: bytes, received_signature: str) -> bool:
    if not received_signature:
        return False
    expected_signature = hmac.new(
        WEBHOOK_SECRET.encode('utf-8'),
        raw_body,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected_signature, received_signature)

@app.route('/webhook', methods=['POST'])
def handle_webhook():
    signature = request.headers.get('X-Signature-256')
    raw_body = request.get_data()
    
    if not is_valid_signature(raw_body, signature):
        return jsonify({"error": "Unauthorized / Invalid signature"}), 401
    
    payload = request.get_json()
    event_type = payload.get("event")
    data = payload.get("data", {})
    
    if event_type == "file.created":
        file_name = data.get("file_name")
        print(f"[RECEIVED] File created notification: {file_name}")
        # Insert your custom logic here (e.g., download, process, or log)
        
    return jsonify({"status": "success", "file_received": data.get("file_name")}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)