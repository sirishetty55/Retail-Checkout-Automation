# 🛒 Retail Checkout Automation System

## AI-Powered Real-Time Product Detection & Automated Billing

A complete retail checkout automation system using **YOLOv8** for real-time product detection, automatic cart management, and professional invoice generation.

---

## 🌟 Features

### ✅ Core Capabilities
- **Real-time Product Detection** - YOLOv8-powered computer vision
- **Automatic Cart Management** - Smart product tracking with cooldown
- **Professional Invoice Generation** - PDF invoices with QR codes
- **Transaction History** - Complete audit trail of all transactions
- **WhatsApp Integration** - Send invoices directly to customers
- **Multi-Database Support** - SQLite (default) or PostgreSQL
- **REST API** - Complete Flask-based API for integration
- **Web Dashboard** - Beautiful web interface for management

### 🎯 Key Innovations
- ✔ **No barcode scanning required** - Pure computer vision
- ✔ **Multi-product detection** - Detect multiple items simultaneously
- ✔ **Confidence-based filtering** - Reduce false positives
- ✔ **Real-time feedback** - Live cart overlay on video feed
- ✔ **Automatic tax calculation** - GST/VAT support
- ✔ **QR code generation** - For payment verification

---

## 📂 Project Structure

```
Retail Checkout Automation/
├── app.py                  # Flask API server
├── config.py               # Configuration settings
├── database.py             # Database models and management
├── product_detector.py     # YOLOv8 detection engine
├── billing.py              # Invoice and billing system
├── send_whatsapp.py        # WhatsApp integration
├── run_detection.py        # Standalone detection script
├── requirements.txt        # Python dependencies
├── README.md               # This file
├── SETUP.md                # Setup instructions
├── .env.example            # Environment variables template
├── models/                 # YOLOv8 model files (auto-downloaded)
├── static/                 # Static files
│   ├── captured_items/     # Captured product images
│   ├── invoices/           # Generated invoices
│   └── qr_*.png            # QR codes
└── retail_checkout.db      # SQLite database (auto-created)
```

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Import Your Products

```bash
# Edit import_products.py and update your folder path
# Then run:
python import_products.py
```

**Or initialize with database:**
```bash
python database.py
```

See [IMPORT_PRODUCTS_GUIDE.md](IMPORT_PRODUCTS_GUIDE.md) for detailed instructions.

### 3. Configure Environment (Optional)

```bash
# Copy example environment file
copy .env.example .env

# Edit .env with your settings
notepad .env
```

### 4. Run the System

#### Option A: Standalone Detection (Recommended for first-time)
```bash
python run_detection.py
```

#### Option B: Flask API Server
```bash
python app.py
```
Then open browser: http://localhost:5000

#### Option C: Direct Detection Script
```bash
python product_detector.py
```

---

## 🎮 How to Use

### Real-Time Detection Mode

1. **Start the detection**:
   ```bash
   python run_detection.py
   ```

2. **Camera Controls**:
   - **SPACE** - Add detected items to cart
   - **C** - Clear cart
   - **S** - Save and checkout
   - **Q** - Quit

3. **Detection Process**:
   - Point camera at products
   - System detects and identifies products
   - Press SPACE to confirm and add to cart
   - View real-time cart overlay on screen
   - Press S when done shopping

4. **Checkout**:
   - Enter customer phone (optional)
   - Select payment method
   - System generates invoice with QR code
   - Option to send via WhatsApp

---

## 📡 API Endpoints

### Products
- `GET /products` - Get all products
- `GET /products/<id>` - Get specific product

### Detection
- `POST /start-detection` - Start detection session
- `GET /detection-status` - Check detection status

### Checkout
- `POST /checkout` - Process checkout
  ```json
  {
    "cart": [
      {"id": 1, "name": "Apple", "price": 50, "quantity": 2, "subtotal": 100}
    ],
    "customer_phone": "+1234567890",
    "payment_method": "Cash"
  }
  ```

### Transactions
- `GET /transactions` - Get transaction history
- `GET /transactions/<id>` - Get specific transaction
- `GET /invoice/<id>` - Download invoice PDF

### Communication
- `POST /send-invoice` - Send invoice via WhatsApp
  ```json
  {
    "transaction_id": 1,
    "phone": "+1234567890"
  }
  ```

---

## 🔧 Configuration

### config.py Settings

```python
# Camera Settings
CAMERA_INDEX = 0              # Webcam index
CAMERA_WIDTH = 1280           # Resolution width
CAMERA_HEIGHT = 720           # Resolution height

# Detection Settings
CONFIDENCE_THRESHOLD = 0.5    # Minimum confidence (0-1)
DETECTION_COOLDOWN = 2.0      # Seconds between same product
MIN_DETECTION_COUNT = 3       # Frames to confirm detection

# Tax Settings
TAX_RATE = 0.18              # 18% GST
```

### Database Configuration

**SQLite (Default)**:
```python
DATABASE_URL = 'sqlite:///retail_checkout.db'
```

**PostgreSQL**:
```python
DATABASE_URL = 'postgresql://user:password@localhost:5432/retail_checkout'
```

---

## 🎯 Supported Products

The system comes with pre-configured YOLO classes:

| Product | YOLO Class | Price (₹) |
|---------|------------|-----------|
| Apple | apple | 50 |
| Banana | banana | 30 |
| Orange | orange | 40 |
| Bottle | bottle | 60 |
| Cup | cup | 100 |
| Laptop | laptop | 45,000 |
| Mobile Phone | cell phone | 15,000 |
| Book | book | 250 |
| Backpack | backpack | 800 |

### Adding Custom Products

```python
from database import SessionLocal, Product

session = SessionLocal()
product = Product(
    name="Custom Product",
    price=100.0,
    category="Category",
    yolo_class_name="yolo_class",  # Must match YOLO detection
    stock_quantity=50
)
session.add(product)
session.commit()
session.close()
```

---

## 📊 Tech Stack

| Component | Technology |
|-----------|-----------|
| **AI/ML** | YOLOv8, PyTorch, Ultralytics |
| **Computer Vision** | OpenCV |
| **Backend** | Flask, Flask-CORS |
| **Database** | SQLAlchemy, SQLite/PostgreSQL |
| **PDF Generation** | FPDF |
| **QR Codes** | qrcode |
| **Communication** | Twilio (WhatsApp) |

---

## 🔐 Security & Privacy

- ✅ No personal data stored without consent
- ✅ Local database storage
- ✅ Secure API endpoints
- ✅ Optional customer phone collection
- ✅ Transaction audit trail

---

## 🎓 Training Custom Models

To train YOLOv8 on your own products:

1. **Collect dataset** - Images of your products
2. **Annotate images** - Use tools like LabelImg or Roboflow
3. **Train model**:
   ```python
   from ultralytics import YOLO
   
   model = YOLO('yolov8n.pt')
   model.train(data='dataset.yaml', epochs=100)
   ```
4. **Update config.py** with new model path

---

## 🐛 Troubleshooting

### Camera not opening
```bash
# Check available cameras
python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"
```

### YOLOv8 model download fails
```bash
# Manually download
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
```

### Database errors
```bash
# Reset database
python database.py
```

### WhatsApp not sending
- Check Twilio credentials in `.env`
- Verify phone number format: `+[country_code][number]`

---

## 📈 Performance Optimization

### For Faster Detection
- Use GPU: Install `torch` with CUDA support
- Lower resolution: Reduce `CAMERA_WIDTH` and `CAMERA_HEIGHT`
- Use smaller model: `yolov8n.pt` (nano) instead of `yolov8x.pt`

### For Better Accuracy
- Use larger model: `yolov8x.pt`
- Increase `CONFIDENCE_THRESHOLD`
- Train custom model on your products

---

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- [ ] Mobile app integration
- [ ] Weight sensor integration
- [ ] Multi-camera support
- [ ] Cloud deployment
- [ ] Analytics dashboard
- [ ] Loyalty program integration

---

## 📝 License

This project is for educational and commercial use.

---

## 👨‍💻 Author

**Retail Checkout Automation System**
- Built with ❤️ using Python, YOLOv8, and OpenCV
- For IPCV Project

---

## 🎉 Acknowledgments

- **Ultralytics** - YOLOv8 framework
- **OpenCV** - Computer vision library
- **Flask** - Web framework
- **COCO Dataset** - Pre-trained YOLO models

---

## 📞 Support

For issues and questions:
1. Check the [SETUP.md](SETUP.md) guide
2. Review troubleshooting section
3. Check configuration in `config.py`

---

**Happy Shopping! 🛒📷💳**
