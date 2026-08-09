import time
import os
import hmac
import hashlib
import json
import requests
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Configuration
MONITORED_FOLDER = "./monitored_folder"
RECEIVER_URL = "http://localhost:5000/webhook"
WEBHOOK_SECRET = "super_secret_signing_key_123"

def send_file_webhook(file_path: str):
    file_name = os.path.basename(file_path)
    
    payload = {
        "event": "file.created",
        "data": {
            "file_name": file_name,
            "full_path": os.path.abspath(file_path),
            "timestamp": time.time()
        }
    }
    
    raw_bytes = json.dumps(payload).encode('utf-8')
    
    # Generate HMAC SHA-256 signature
    signature = hmac.new(
        WEBHOOK_SECRET.encode('utf-8'),
        raw_bytes,
        hashlib.sha256
    ).hexdigest()
    
    headers = {
        "Content-Type": "application/json",
        "X-Signature-256": signature
    }
    
    try:
        response = requests.post(RECEIVER_URL, data=raw_bytes, headers=headers, timeout=5)
        print(f"[SENT] Webhook for file '{file_name}' | Response: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Failed to send webhook: {e}")

class FileCreationHandler(FileSystemEventHandler):
    def on_created(self, event):
        # Ignore directory creation events
        if not event.is_directory:
            print(f"[DETECTED] New file created: {event.src_path}")
            send_file_webhook(event.src_path)

if __name__ == "__main__":
    # Ensure folder exists
    os.makedirs(MONITORED_FOLDER, exist_ok=True)
    
    # Set up watchdog file observer
    event_handler = FileCreationHandler()
    observer = Observer()
    observer.schedule(event_handler, path=MONITORED_FOLDER, recursive=False)
    
    print(f"Monitoring folder: '{MONITORED_FOLDER}' for new files...")
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\nMonitoring stopped.")
    observer.join()