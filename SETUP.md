# 🔧 Setup Guide - Retail Checkout Automation

Complete step-by-step setup instructions for the Retail Checkout Automation System.

---

## 📋 Prerequisites

### System Requirements
- **OS**: Windows 10/11, Linux, or macOS
- **Python**: 3.8 or higher
- **RAM**: Minimum 4GB (8GB recommended)
- **Camera**: Webcam or USB camera
- **Storage**: 2GB free space

### Software Requirements
- Python 3.8+
- pip (Python package manager)
- Git (optional, for cloning)

---

## 🚀 Installation Steps

### Step 1: Verify Python Installation

```bash
# Check Python version
python --version

# Should show Python 3.8 or higher
# If not installed, download from: https://www.python.org/downloads/
```

### Step 2: Clone or Download Project

**Option A: Using Git**
```bash
git clone <repository-url>
cd "Retail Checkout Automation"
```

**Option B: Manual Download**
- Download and extract the project ZIP
- Open terminal in project folder

### Step 3: Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On Linux/Mac:
source venv/bin/activate
```

### Step 4: Install Dependencies

```bash
# Upgrade pip
python -m pip install --upgrade pip

# Install all requirements
pip install -r requirements.txt
```

**Note**: This will download ~2GB of dependencies including PyTorch and YOLOv8.

### Step 5: Configure Environment Variables (Optional)

```bash
# Create .env file
copy .env.example .env

# Edit .env file with your settings
notepad .env
```

**Example .env file**:
```env
# Database Configuration
DATABASE_URL=sqlite:///retail_checkout.db

# Twilio Configuration (for WhatsApp)
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886

# Store Information
STORE_NAME=Smart Retail Store
STORE_ADDRESS=123 Main Street, City, State
STORE_PHONE=+1234567890
STORE_EMAIL=contact@smartretail.com
```

### Step 6: Initialize Database

```bash
# Initialize database and add sample products
python database.py
```

**Expected Output**:
```
✅ Database initialized successfully!
✅ Added 10 sample products to database
Database setup complete!
```

### Step 7: Test Camera

```bash
# Test camera access
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera Error'); cap.release()"
```

### Step 8: Download YOLOv8 Model

```bash
# Download YOLOv8 nano model (automatic on first run)
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
```

---

## ✅ Verification

### Test 1: Database Check
```bash
python -c "from database import get_all_products; print(f'Products: {len(get_all_products())}')"
```

### Test 2: YOLOv8 Check
```bash
python -c "from ultralytics import YOLO; model = YOLO('yolov8n.pt'); print('YOLOv8 OK')"
```

### Test 3: Camera Check
```bash
python -c "import cv2; cap = cv2.VideoCapture(0); ret, frame = cap.read(); print('Camera OK' if ret else 'Camera Error'); cap.release()"
```

---

## 🎮 Running the Application

### Method 1: Standalone Detection (Recommended)

```bash
python run_detection.py
```

**What happens**:
1. Initializes database
2. Loads YOLOv8 model
3. Opens camera feed
4. Starts real-time detection
5. Allows adding items to cart
6. Processes checkout and generates invoice

### Method 2: Flask API Server

```bash
python app.py
```

**What happens**:
1. Starts Flask server on http://localhost:5000
2. Opens web dashboard
3. Provides REST API endpoints
4. Allows remote detection sessions

**Access**:
- Web Dashboard: http://localhost:5000
- API Documentation: http://localhost:5000
- Products API: http://localhost:5000/products

### Method 3: Direct Detection Module

```bash
python product_detector.py
```

**What happens**:
1. Runs detection only
2. No checkout process
3. Good for testing detection accuracy

---

## 🔧 Configuration

### Camera Settings

Edit `config.py`:

```python
# Change camera index if using external camera
CAMERA_INDEX = 0  # Try 1, 2, etc. if default doesn't work

# Adjust resolution for performance
CAMERA_WIDTH = 1280   # Lower for faster processing
CAMERA_HEIGHT = 720   # Lower for faster processing

# Adjust FPS
FPS = 30  # Lower for slower computers
```

### Detection Settings

```python
# Confidence threshold (0.0 to 1.0)
CONFIDENCE_THRESHOLD = 0.5  # Higher = fewer false positives

# Detection cooldown (seconds)
DETECTION_COOLDOWN = 2.0  # Time between same product detections

# Minimum detection count
MIN_DETECTION_COUNT = 3  # Frames needed to confirm detection
```

### Database Settings

**For SQLite (Default)**:
```python
DATABASE_URL = 'sqlite:///retail_checkout.db'
```

**For PostgreSQL**:
```python
# Install PostgreSQL driver
pip install psycopg2-binary

# Update config
DATABASE_URL = 'postgresql://username:password@localhost:5432/retail_checkout'
```

---

## 🎯 Adding Custom Products

### Method 1: Using Python Script

Create `add_products.py`:

```python
from database import SessionLocal, Product

session = SessionLocal()

# Add your products
products = [
    Product(
        name="Custom Product 1",
        price=100.0,
        category="Custom Category",
        yolo_class_name="bottle",  # Use existing YOLO class
        description="Product description",
        stock_quantity=50
    ),
    # Add more products...
]

session.add_all(products)
session.commit()
session.close()

print("✅ Products added successfully!")
```

Run:
```bash
python add_products.py
```

### Method 2: Using API

```bash
# Using curl (Windows PowerShell)
Invoke-RestMethod -Uri "http://localhost:5000/products" -Method POST -ContentType "application/json" -Body '{"name":"New Product","price":100,"category":"Test","yolo_class_name":"bottle"}'
```

---

## 🔌 WhatsApp Integration Setup

### Step 1: Create Twilio Account
1. Go to https://www.twilio.com/
2. Sign up for free account
3. Get $15 free credit

### Step 2: Get Credentials
1. Go to Twilio Console
2. Copy Account SID
3. Copy Auth Token
4. Note WhatsApp Sandbox Number

### Step 3: Configure WhatsApp Sandbox
1. Go to Messaging → Try it out → Send a WhatsApp message
2. Follow instructions to join sandbox
3. Send join code from your phone

### Step 4: Update .env File
```env
TWILIO_ACCOUNT_SID=your_account_sid_here
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
```

### Step 5: Test WhatsApp
```bash
python -c "from send_whatsapp import send_whatsapp; send_whatsapp('+1234567890', 'Test message')"
```

---

## 🐛 Common Issues & Solutions

### Issue 1: Camera Not Opening

**Error**: `Could not open camera`

**Solutions**:
```bash
# Try different camera index
# Edit config.py and change CAMERA_INDEX to 1, 2, etc.

# Check camera permissions
# Windows: Settings → Privacy → Camera → Allow apps

# Test camera
python -c "import cv2; [print(f'Camera {i}: {cv2.VideoCapture(i).isOpened()}') for i in range(5)]"
```

### Issue 2: YOLOv8 Model Not Found

**Error**: `Model file not found`

**Solutions**:
```bash
# Manually download model
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"

# Or download from: https://github.com/ultralytics/assets/releases/
# Place in models/ folder
```

### Issue 3: Import Errors

**Error**: `ModuleNotFoundError: No module named 'X'`

**Solutions**:
```bash
# Reinstall requirements
pip install -r requirements.txt --force-reinstall

# Install specific package
pip install package_name
```

### Issue 4: Database Locked

**Error**: `database is locked`

**Solutions**:
```bash
# Close all connections
# Delete retail_checkout.db
# Reinitialize
python database.py
```

### Issue 5: Slow Detection

**Problem**: Low FPS, laggy detection

**Solutions**:
```python
# In config.py:
CAMERA_WIDTH = 640   # Reduce resolution
CAMERA_HEIGHT = 480
CONFIDENCE_THRESHOLD = 0.6  # Increase threshold

# Use GPU (if available)
# Install CUDA-enabled PyTorch:
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Issue 6: Port Already in Use

**Error**: `Address already in use`

**Solutions**:
```bash
# Change port in app.py
app.run(debug=True, host='0.0.0.0', port=5001)

# Or kill process using port 5000
# Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac:
lsof -ti:5000 | xargs kill -9
```

---

## 🚀 Performance Optimization

### For Faster Detection
```python
# Use smaller model
MODEL_PATH = 'models/yolov8n.pt'  # Nano (fastest)

# Reduce resolution
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

# Increase confidence threshold
CONFIDENCE_THRESHOLD = 0.6
```

### For Better Accuracy
```python
# Use larger model
MODEL_PATH = 'models/yolov8x.pt'  # Extra large (most accurate)

# Increase resolution
CAMERA_WIDTH = 1920
CAMERA_HEIGHT = 1080

# Lower confidence threshold
CONFIDENCE_THRESHOLD = 0.3
```

### GPU Acceleration
```bash
# Check if CUDA is available
python -c "import torch; print(f'CUDA Available: {torch.cuda.is_available()}')"

# Install CUDA-enabled PyTorch
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

---

## 📊 System Requirements by Model

| Model | Size | Speed | Accuracy | RAM | GPU |
|-------|------|-------|----------|-----|-----|
| yolov8n | 6MB | Fast | Good | 2GB | Optional |
| yolov8s | 22MB | Medium | Better | 4GB | Optional |
| yolov8m | 52MB | Slow | Great | 6GB | Recommended |
| yolov8l | 87MB | Slower | Excellent | 8GB | Recommended |
| yolov8x | 136MB | Slowest | Best | 10GB | Required |

---

## ✅ Post-Setup Checklist

- [ ] Python 3.8+ installed
- [ ] All dependencies installed
- [ ] Database initialized
- [ ] Camera working
- [ ] YOLOv8 model downloaded
- [ ] Sample products added
- [ ] Detection script runs
- [ ] Flask server starts
- [ ] Invoices generate correctly
- [ ] (Optional) WhatsApp configured

---

## 🎓 Next Steps

1. **Test the system**: Run `python run_detection.py`
2. **Add your products**: Update database with actual products
3. **Train custom model**: For your specific products
4. **Deploy**: Set up on production server
5. **Integrate**: Connect with POS or inventory system

---

## 📞 Need Help?

1. Check [README.md](README.md) for usage guide
2. Review error messages carefully
3. Check configuration in `config.py`
4. Verify all dependencies installed
5. Test each component separately

---

**Setup Complete! Ready to revolutionize retail checkout! 🛒🚀**
