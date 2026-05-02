# ⚡ Quick Start Guide

Get up and running in 5 minutes!

---

## 🚀 Installation (One-Time Setup)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Initialize database
python database.py

# 3. Test system
python test_system.py
```

---

## 🎮 Running the System

### Option 1: Standalone Detection (Recommended)

```bash
python run_detection.py
```

**Controls:**
- **SPACE** - Add items to cart
- **C** - Clear cart
- **S** - Save & checkout
- **Q** - Quit

### Option 2: Web API Server

```bash
python app.py
```

Open browser: **http://localhost:5000**

---

## 📝 Basic Workflow

1. **Start detection** → Camera opens
2. **Point at products** → System detects items
3. **Press SPACE** → Adds to cart
4. **Press S** → Checkout
5. **Enter details** → Phone & payment method
6. **Get invoice** → PDF with QR code

---

## 🎯 Supported Products (Out of the Box)

- 🍎 Fruits: Apple, Banana, Orange
- 🥤 Beverages: Bottle, Cup
- 💻 Electronics: Laptop, Phone
- 📚 Others: Book, Backpack

---

## ⚙️ Quick Configuration

Edit `config.py`:

```python
# Change camera
CAMERA_INDEX = 0  # Try 1, 2 if not working

# Adjust detection
CONFIDENCE_THRESHOLD = 0.5  # 0.3-0.7 recommended

# Change tax rate
TAX_RATE = 0.18  # 18% GST
```

---

## 🐛 Quick Fixes

**Camera not working?**
```bash
python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"
```

**Slow detection?**
- Lower resolution in `config.py`
- Use `yolov8n.pt` (nano model)

**Database error?**
```bash
python database.py
```

---

## 📚 Full Documentation

- **README.md** - Complete feature guide
- **SETUP.md** - Detailed setup instructions
- **config.py** - All configuration options

---

**Ready to go! 🚀**
