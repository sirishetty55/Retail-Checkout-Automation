"""
Configuration file for Retail Checkout Automation System
"""
import os
from dotenv import load_dotenv

load_dotenv()

# -----------------------------------------
# DATABASE CONFIG
# -----------------------------------------
DATABASE_URL = os.getenv(
    'DATABASE_URL',
    'sqlite:///retail_checkout.db'   # safer default
)

# -----------------------------------------
# PRODUCT IMAGE STORAGE
# -----------------------------------------
PRODUCT_IMAGES_FOLDER = os.getenv(
    'PRODUCT_IMAGES_FOLDER',
    r'C:\Users\SIRI A SHETTY\OneDrive\ドキュメント\Retail Checkout Automation\retail_checkout'
)

# -----------------------------------------
# CAMERA SETTINGS
# -----------------------------------------
CAMERA_INDEX = 0
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
FPS = 30

# -----------------------------------------
# YOLO SETTINGS
# -----------------------------------------
MODEL_PATH = 'models/yolov8n.pt'
CONFIDENCE_THRESHOLD = 0.50
IOU_THRESHOLD = 0.45

# -----------------------------------------
# DETECTION LOGIC
# -----------------------------------------
DETECTION_COOLDOWN = 5.0
MIN_DETECTION_COUNT = 2

# ✔ For single product tray
SINGLE_PRODUCT_TRAY = True

# ✔ Frame center region (prevents background mistakes)
FRAME_CENTER_BOX = {
    "x1": 300,
    "y1": 150,
    "x2": 1000,
    "y2": 650
}

# -----------------------------------------
# DIRECTORIES
# -----------------------------------------
STATIC_DIR = 'static'
CAPTURED_ITEMS_DIR = os.path.join(STATIC_DIR, 'captured_items')
INVOICES_DIR = os.path.join(STATIC_DIR, 'invoices')
MODELS_DIR = 'models'

for d in [STATIC_DIR, CAPTURED_ITEMS_DIR, INVOICES_DIR, MODELS_DIR]:
    os.makedirs(d, exist_ok=True)

# -----------------------------------------
# TWILIO CONFIG
# -----------------------------------------
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')
TWILIO_WHATSAPP_NUMBER = os.getenv(
    'TWILIO_WHATSAPP_NUMBER',
    '+14155238886'   # do NOT prefix whatsapp: here
)

# -----------------------------------------
# STORE INFO
# -----------------------------------------
STORE_NAME = os.getenv('STORE_NAME', "DMart")
STORE_ADDRESS = os.getenv('STORE_ADDRESS', "JP Nagar")
STORE_PHONE = os.getenv('STORE_PHONE', "+919972733364")
STORE_EMAIL = os.getenv('STORE_EMAIL', "vidyashreeg123@gmail.com")

# -----------------------------------------
# TAX
# -----------------------------------------
TAX_RATE = 0.18
DISCOUNT_ENABLED = True

# -----------------------------------------
# AUTO WHATSAPP
# -----------------------------------------
AUTO_SEND_WHATSAPP = os.getenv('AUTO_SEND_WHATSAPP', 'true').lower() in ('1', 'true', 'yes')
FAIL_ON_WHATSAPP_FAILURE = os.getenv('FAIL_ON_WHATSAPP_FAILURE', 'false').lower() in ('1', 'true', 'yes')

# -----------------------------------------
# PUBLIC URL (from ngrok)
# -----------------------------------------
PUBLIC_BASE_URL = os.getenv('PUBLIC_BASE_URL', '')

# -----------------------------------------
# IGNORE CLASSES
# -----------------------------------------
DETECTION_IGNORE_CLASSES = [
    c.strip().lower() for c in os.getenv('DETECTION_IGNORE_CLASSES', 'person').split(',')
]
