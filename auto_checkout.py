# auto_checkout.py
"""
Automatic Checkout System - Fully Automated
Place items in tray → Auto detect → Auto bill → Auto send WhatsApp
"""
import cv2
import time
from product_detector import ProductDetector
from product_matcher import ProductMatcher
from billing import BillingSystem
from send_whatsapp import send_whatsapp_with_retry
from database import init_database
import config


class AutoCheckoutSystem:
    """Fully automatic checkout system"""

    def __init__(self, auto_checkout_delay=5.0, customer_phone=None):
        self.detector = ProductDetector()
        self.matcher = ProductMatcher()
        self.billing = BillingSystem()
        self.auto_checkout_delay = auto_checkout_delay
        self.customer_phone = customer_phone

        self.last_detection_time = None
        self.checkout_triggered = False
        self.is_processing = False

        print("\n" + "=" * 70)
        print("🤖 AUTOMATIC CHECKOUT SYSTEM")
        print("=" * 70)
        print(f"⏱️  Auto-checkout delay: {auto_checkout_delay} seconds")
        print(f"📱 Customer phone: {customer_phone or 'Not set'}")
        print("=" * 70 + "\n")

    def should_auto_checkout(self):
        if self.last_detection_time is None:
            return False
        if self.checkout_triggered:
            return False
        time_since_last = time.time() - self.last_detection_time
        cart_summary = self.detector.get_cart_summary()
        if cart_summary['item_count'] > 0 and time_since_last >= self.auto_checkout_delay:
            return True
        return False

    def process_auto_checkout(self):
        if self.is_processing:
            return
        self.is_processing = True
        self.checkout_triggered = True
        print("\n" + "=" * 70)
        print("💳 AUTO-CHECKOUT TRIGGERED!")
        print("=" * 70)
        cart_summary = self.detector.get_cart_summary()
        if cart_summary['item_count'] == 0:
            print("⚠️  Cart is empty, skipping checkout")
            self.is_processing = False
            return None

        for item in cart_summary['items']:
            print(f"  • {item['name']} x{item['quantity']} - Rs.{item['subtotal']:.2f}")
        result = self.billing.process_checkout(cart_summary, customer_phone=self.customer_phone, payment_method="Auto-Checkout")

        if result.get('success'):
            print(f"\n✅ CHECKOUT SUCCESSFUL! Invoice: {result['invoice_path']}")
            if self.customer_phone and getattr(config, 'AUTO_SEND_WHATSAPP', False):
                print(f"\n📲 Sending invoice to {self.customer_phone}...")
                whatsapp_result = send_whatsapp_with_retry(self.customer_phone, result['invoice_path'],
                                                           transaction_id=result['transaction_id'],
                                                           total_amount=result['final_total'])
                if whatsapp_result.get('success'):
                    print("✅ Invoice sent via WhatsApp!")
                else:
                    print(f"⚠️ WhatsApp send failed: {whatsapp_result.get('error')}")
            self.detector.clear_cart()
            self.last_detection_time = None
            self.checkout_triggered = False
            print("\n⏳ Ready for next customer in 3 seconds...")
            time.sleep(3)
        else:
            print(f"\n❌ Checkout failed: {result.get('error')}")
        self.is_processing = False
        return result

    def draw_auto_checkout_overlay(self, frame):
        cart_summary = self.detector.get_cart_summary()
        height, width = frame.shape[:2]
        panel_width = 400
        panel_height = 200
        panel_x = (width - panel_width) // 2
        panel_y = 20
        overlay = frame.copy()
        cv2.rectangle(overlay, (panel_x, panel_y), (panel_x + panel_width, panel_y + panel_height), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)
        cv2.putText(frame, "🤖 AUTO-CHECKOUT MODE", (panel_x + 20, panel_y + 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        y_offset = panel_y + 80
        cv2.putText(frame, f"Items: {cart_summary['item_count']}", (panel_x + 20, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        y_offset += 30
        cv2.putText(frame, f"Total: Rs.{cart_summary['total']:.2f}", (panel_x + 20, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        if self.last_detection_time and not self.checkout_triggered:
            time_since_last = time.time() - self.last_detection_time
            remaining = max(0, self.auto_checkout_delay - time_since_last)
            y_offset += 40
            if remaining > 0:
                cv2.putText(frame, f"Auto-checkout in: {remaining:.1f}s", (panel_x + 20, y_offset),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            else:
                cv2.putText(frame, "Processing checkout...", (panel_x + 20, y_offset),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        return frame

    def run(self):
        cap = cv2.VideoCapture(config.CAMERA_INDEX)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)
        if not cap.isOpened():
            print("❌ Could not open camera")
            return
        print("✅ Camera started.")
        print("\n💡 INSTRUCTIONS:")
        print("• Place ONE product in tray (SINGLE_PRODUCT_TRAY supported)")
        print("• Press 'r' to reload product images during runtime (use after adding webcam pictures)")
        print("• Press 'q' to quit")
        fps_time = time.time()

        # Default MIN_CONFIDENCE fallback lowered for webcam testing.
        MIN_CONFIDENCE = getattr(config, 'MIN_CONFIDENCE', 0.03)

        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("❌ Failed to read frame")
                    break

                yolo_frame, detected_objects = self.detector.detect_products(frame)
                annotated_frame = yolo_frame.copy()

                if detected_objects:
                    for obj in detected_objects:
                        if obj['class_name'].lower() == 'person':
                            continue
                        x1, y1, x2, y2 = obj['bbox']
                        h, w = frame.shape[:2]
                        x1 = max(0, min(x1, w - 1)); x2 = max(0, min(x2, w))
                        y1 = max(0, min(y1, h - 1)); y2 = max(0, min(y2, h))
                        if x2 <= x1 or y2 <= y1:
                            continue
                        box_area = (x2 - x1) * (y2 - y1)
                        frame_area = w * h
                        MIN_BOX_AREA_RATIO = 0.02
                        if box_area < MIN_BOX_AREA_RATIO * frame_area:
                            continue
                        detected_region = frame[y1:y2, x1:x2]
                        if detected_region.shape[0] < 40 or detected_region.shape[1] < 40:
                            continue

                        product, confidence, method = self.matcher.hybrid_match(detected_region)
                        if product and confidence >= MIN_CONFIDENCE:
                            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 255, 0), 3)
                            label = f"{product.name} - Rs.{product.price}"
                            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                            cv2.rectangle(annotated_frame, (x1, y1 - label_size[1] - 10),
                                          (x1 + label_size[0], y1), (0, 255, 0), -1)
                            cv2.putText(annotated_frame, label, (x1, y1 - 5),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
                            added = self.detector.add_to_cart_direct(product)
                            if added:
                                self.last_detection_time = time.time()
                                self.checkout_triggered = False
                                print(f"✅ MATCHED: {product.name} ({confidence*100:.1f}% via {method})")
                                break

                annotated_frame = self.detector.draw_cart_overlay(annotated_frame)
                annotated_frame = self.draw_auto_checkout_overlay(annotated_frame)

                current_time = time.time()
                fps = 1 / (current_time - fps_time) if (current_time - fps_time) > 0 else 0
                fps_time = current_time
                cv2.putText(annotated_frame, f"FPS: {fps:.1f}", (annotated_frame.shape[1] - 150, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

                cv2.imshow('Auto Checkout - Place Items in Tray', annotated_frame)

                if self.should_auto_checkout():
                    self.process_auto_checkout()

                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('r'):
                    print("🔁 Reloading product images (matcher)...")
                    self.matcher.reload()
                    print("🔁 Reload complete.")

        finally:
            cap.release()
            cv2.destroyAllWindows()
            print("\n✅ System stopped")


def main():
    print("\n" + "=" * 70)
    print("🤖 AUTOMATIC RETAIL CHECKOUT SYSTEM")
    print("=" * 70)
    init_database()
    customer_phone = input("📱 Enter customer phone (+91xxxxxxxxxx): ").strip()
    if not customer_phone:
        customer_phone = None
    delay_input = input("⏱️ Auto-checkout delay (default 5 sec): ").strip()
    try:
        auto_delay = float(delay_input) if delay_input else 5.0
    except:
        auto_delay = 5.0
    system = AutoCheckoutSystem(auto_checkout_delay=auto_delay, customer_phone=customer_phone)
    system.run()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n⚠️ Interrupted by user")
    except Exception as e:
        print("\n❌ Error:", e)
        import traceback; traceback.print_exc()
