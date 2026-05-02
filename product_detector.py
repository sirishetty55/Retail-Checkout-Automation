# product_detector.py
"""
Real-time Product Detection using YOLOv8 (improved)
"""
import cv2
import time
from ultralytics import YOLO
from collections import defaultdict, deque
import config
from database import get_product_by_yolo_class

class ProductDetector:
    """Real-time product detection and tracking"""

    def __init__(self, model_path=config.MODEL_PATH):
        print("🔄 Loading YOLOv8 model...")
        self.model = YOLO(model_path)
        print("✅ YOLOv8 model loaded successfully!")

        self.confidence_threshold = config.CONFIDENCE_THRESHOLD
        self.iou_threshold = config.IOU_THRESHOLD
        self.detection_cooldown = config.DETECTION_COOLDOWN
        self.min_detection_count = config.MIN_DETECTION_COUNT

        # detection bookkeeping
        self.detected_products = {}  # cooldown times (keys: class or product_id)
        self.detection_buffer = defaultdict(lambda: deque(maxlen=self.min_detection_count))
        self.cart = {}  # product_id -> {'product', 'quantity'}

    def _inside_center_roi(self, bbox):
        """Return True if bbox center is inside configured FRAME_CENTER_BOX (optional)"""
        if not hasattr(config, 'FRAME_CENTER_BOX') or not config.FRAME_CENTER_BOX:
            return True
        x1, y1, x2, y2 = bbox
        cx = (x1 + x2) // 2
        cy = (y1 + y2) // 2
        fb = config.FRAME_CENTER_BOX
        return (fb['x1'] <= cx <= fb['x2']) and (fb['y1'] <= cy <= fb['y2'])

    def detect_products(self, frame):
        """
        Run YOLOv8 and return annotated_frame and list of detected objects
        detected_objects entries: {'class_name','confidence','bbox'}
        """
        results = self.model(frame, conf=self.confidence_threshold, iou=self.iou_threshold, verbose=False)
        annotated = frame.copy()
        detected_objects = []

        for res in results:
            boxes = getattr(res, 'boxes', None)
            if boxes is None:
                continue
            for box in boxes:
                try:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    confidence = float(box.conf[0])
                    class_id = int(box.cls[0])
                    class_name = self.model.names[class_id]
                except Exception:
                    continue

                # ignore configured classes
                try:
                    if class_name.lower() in config.DETECTION_IGNORE_CLASSES:
                        continue
                except Exception:
                    if class_name.lower() == 'person':
                        continue

                # skip if not in center ROI (helps tray use-case)
                if not self._inside_center_roi((x1, y1, x2, y2)):
                    continue

                # draw a light gray box (real matched boxes drawn later)
                color = (200, 200, 200)
                cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 1)
                label = f"{class_name}: {confidence:.2f}"
                label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                cv2.rectangle(annotated, (x1, y1 - label_size[1] - 6), (x1 + label_size[0], y1), color, -1)
                cv2.putText(annotated, label, (x1, y1 - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,0,0), 1)

                detected_objects.append({
                    'class_name': class_name,
                    'confidence': confidence,
                    'bbox': [x1, y1, x2, y2]
                })

        return annotated, detected_objects

    def add_to_cart(self, class_name):
        """Add product by YOLO detected class (with cooldown)"""
        now = time.time()
        if class_name in self.detected_products:
            elapsed = now - self.detected_products[class_name]
            if elapsed < self.detection_cooldown:
                return None

        product = get_product_by_yolo_class(class_name)
        if not product:
            return None

        self.detected_products[class_name] = now

        # Single product tray support
        if getattr(config, 'SINGLE_PRODUCT_TRAY', False) and len(self.cart) > 0:
            return None

        if product.id in self.cart:
            self.cart[product.id]['quantity'] += 1
        else:
            self.cart[product.id] = {'product': product, 'quantity': 1}

        return product

    def confirm_detection(self, detected_objects):
        """Confirm detection only after min_detection_count frames"""
        confirmed = []
        for obj in detected_objects:
            cname = obj['class_name']
            self.detection_buffer[cname].append(time.time())
            if len(self.detection_buffer[cname]) >= self.min_detection_count:
                prod = self.add_to_cart(cname)
                if prod:
                    confirmed.append(prod)
                self.detection_buffer[cname].clear()
        return confirmed

    def add_to_cart_direct(self, product):
        """Add product object directly (image-matcher path) with cooldown and single-product control"""
        now = time.time()
        key = f"product_{product.id}"
        if key in self.detected_products:
            elapsed = now - self.detected_products[key]
            if elapsed < self.detection_cooldown:
                return False
        # Single product tray
        if getattr(config, 'SINGLE_PRODUCT_TRAY', False) and len(self.cart) > 0:
            return False

        self.detected_products[key] = now
        if product.id in self.cart:
            self.cart[product.id]['quantity'] += 1
        else:
            self.cart[product.id] = {'product': product, 'quantity': 1}
        return True

    def get_cart_summary(self):
        items = []
        total = 0.0
        for pid, entry in self.cart.items():
            p = entry['product']
            q = entry['quantity']
            subtotal = p.price * q
            items.append({'id': p.id, 'name': p.name, 'price': p.price, 'quantity': q, 'subtotal': subtotal})
            total += subtotal
        return {'items': items, 'total': total, 'item_count': len(items)}

    def remove_from_cart(self, product_id):
        if product_id in self.cart:
            del self.cart[product_id]

    def clear_cart(self):
        self.cart.clear()
        self.detected_products.clear()
        self.detection_buffer.clear()

    def draw_cart_overlay(self, frame):
        """Draw cart panel on the frame (keeps same visual style)"""
        cs = self.get_cart_summary()
        h, w = frame.shape[:2]
        panel_w = 320
        panel_x = w - panel_w - 16
        panel_y = 16
        panel_h = 140 + len(cs['items'])*28

        overlay = frame.copy()
        cv2.rectangle(overlay, (panel_x, panel_y), (panel_x + panel_w, panel_y + panel_h), (0,0,0), -1)
        frame = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)

        cv2.putText(frame, "🛒 Cart", (panel_x+10, panel_y+28), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
        y = panel_y + 56
        if cs['items']:
            for it in cs['items']:
                name = it['name'][:24]
                qty = f"x{it['quantity']}"
                price = f"₹{it['subtotal']:.2f}"
                cv2.putText(frame, name, (panel_x+10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)
                cv2.putText(frame, qty, (panel_x+200, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (220,220,220), 1)
                cv2.putText(frame, price, (panel_x+240, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 1)
                y += 28
        else:
            cv2.putText(frame, "Empty", (panel_x+10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (180,180,180), 1)

        cv2.line(frame, (panel_x+10, y+8), (panel_x+panel_w-10, y+8), (200,200,200), 1)
        cv2.putText(frame, f"Total: ₹{cs['total']:.2f}", (panel_x+10, y+36), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)

        return frame
