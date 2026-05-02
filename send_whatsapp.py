"""
WhatsApp PDF Sending System
Works with ngrok public URL + Twilio
"""

from twilio.rest import Client
from twilio.base.exceptions import TwilioException
import os
import threading
import time
from flask import Flask, send_file, abort
from datetime import datetime, timedelta
import config

# -----------------------------------------
# Local PDF hosting server
# -----------------------------------------
file_server_app = Flask(__name__)
hosted_files = {}


@file_server_app.route('/pdf/<file_id>')
def serve_pdf(file_id):
    """Serve PDF publicly (ngrok exposes it)"""
    if file_id in hosted_files:
        info = hosted_files[file_id]
        if datetime.now() < info['expires']:
            if os.path.exists(info['path']):
                return send_file(info['path'], mimetype='application/pdf')
        del hosted_files[file_id]
    abort(404)


def start_file_server(port=5001):
    """Start local server for PDF hosting"""
    def run():
        file_server_app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)

    t = threading.Thread(target=run, daemon=True)
    t.start()
    time.sleep(2)
    return f"http://localhost:{port}"


def host_pdf_temporarily(pdf_path, hours=24):
    """Host PDF via local Flask + ngrok → return PUBLIC URL"""
    if not os.path.exists(pdf_path):
        raise FileNotFoundError("PDF not found:", pdf_path)

    file_id = f"inv_{int(time.time())}_{os.path.basename(pdf_path)}"

    hosted_files[file_id] = {
        'path': pdf_path,
        'expires': datetime.now() + timedelta(hours=hours)
    }

    # Start server if not running
    try:
        import requests
        requests.get("http://localhost:5001", timeout=1)
    except Exception:
        start_file_server()

    # BUILD FINAL PUBLIC URL
    if config.PUBLIC_BASE_URL:
        return f"{config.PUBLIC_BASE_URL}/pdf/{file_id}"
    else:
        # WARNING: Twilio cannot fetch localhost
        return f"http://localhost:5001/pdf/{file_id}"


# --------------------------------------------------
# SEND WHATSAPP MESSAGE
# --------------------------------------------------
def send_whatsapp(phone, pdf_path, transaction_id=None, total_amount=None):
    """Send WhatsApp message + PDF using Twilio and ngrok hosted URL."""

    try:
        if not config.TWILIO_ACCOUNT_SID or not config.TWILIO_AUTH_TOKEN:
            return {'success': False, 'error': "Missing Twilio credentials"}

        # FIX PHONE
        if not phone.startswith("+"):
            phone = "+91" + phone.lstrip("0")

        # HOST PDF
        pdf_url = host_pdf_temporarily(pdf_path)
        print("📄 Hosted PDF:", pdf_url)

        # TWILIO CLIENT
        client = Client(config.TWILIO_ACCOUNT_SID, config.TWILIO_AUTH_TOKEN)

        # FIX FROM/TO FORMAT
        from_whatsapp = f"whatsapp:{config.TWILIO_WHATSAPP_NUMBER}"
        to_whatsapp = f"whatsapp:{phone}"

        # MESSAGE BODY
        amount = f"{total_amount:.2f}" if total_amount else "N/A"
        text = f"""🧾 *{config.STORE_NAME}* Invoice

Transaction ID: #{transaction_id}
Total: ₹{amount}
PDF attached below.

Thank you for shopping with us 💛
"""

        # SEND MESSAGE
        msg = client.messages.create(
            from_=from_whatsapp,
            to=to_whatsapp,
            body=text,
            media_url=[pdf_url]   # ✔ ALWAYS attach PDF
        )

        print("✅ WhatsApp sent. SID:", msg.sid)
        return {'success': True, 'sid': msg.sid}

    except TwilioException as e:
        return {'success': False, 'error': f"Twilio: {e}"}

    except Exception as e:
        return {'success': False, 'error': f"Error: {e}"}


def send_whatsapp_with_retry(phone, pdf_path, transaction_id=None, total_amount=None, max_retries=3):
    """Retry WhatsApp sending"""
    for attempt in range(max_retries):
        print(f"📲 Sending (try {attempt+1}/{max_retries})...")
        res = send_whatsapp(phone, pdf_path, transaction_id, total_amount)
        if res['success']:
            return res
        time.sleep(5)
    return {'success': False, 'error': "Failed after retries"}
