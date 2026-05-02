# product_matcher.py
"""
Product Image Matching System (improved)
Uses ORB features + KNN ratio test and color-histogram fallback.
Added:
 - rotation augmentation (0/90/180/270) for detected regions
 - confidence normalized by min(len(query), len(db))
 - debug logs to help tune thresholds
"""
import cv2
import numpy as np
import os
from pathlib import Path
from database import SessionLocal, Product
import time

class ProductMatcher:
    """Match detected objects with products using image similarity"""

    def __init__(self):
        # stronger ORB settings (tunable)
        self.feature_detector = cv2.ORB_create(nfeatures=3000, scaleFactor=1.2, nlevels=8)
        # BFMatcher for ORB descriptors
        self.matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
        self.products_cache = {}  # id -> {product, descriptors, image, image_files}
        self.last_load_time = None
        self.load_product_features()

    def safe_imread(self, path):
        try:
            # handles unicode paths on Windows
            img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
            return img
        except Exception:
            try:
                img = cv2.imread(path)
                return img
            except Exception:
                return None

    def load_product_features(self):
        """Load products from DB and compute descriptors"""
        print("🔄 Loading product images for matching...")
        session = SessionLocal()
        try:
            products = session.query(Product).filter(Product.is_active == True).all()
        except Exception as e:
            print("⚠️  DB error while loading products:", e)
            session.close()
            return

        self.products_cache = {}
        loaded = 0
        for p in products:
            if not p.image_path:
                continue
            image_files = self._get_image_files(p.image_path)
            if not image_files:
                continue
            img = None
            # try multiple images for robustness
            for f in image_files:
                img = self.safe_imread(f)
                if img is not None:
                    break
            if img is None:
                continue
            desc = self.extract_descriptors(img)
            if desc is None or len(desc) < 8:
                # skip weak descriptors (but still store image for histogram fallback)
                # we'll keep image but skip descriptor-heavy matching if none
                self.products_cache[p.id] = {
                    'product': p,
                    'descriptors': None,
                    'image': img,
                    'image_files': image_files
                }
                loaded += 1
                continue
            self.products_cache[p.id] = {
                'product': p,
                'descriptors': desc,
                'image': img,
                'image_files': image_files
            }
            loaded += 1

        session.close()
        self.last_load_time = time.time()
        print(f"✅ Loaded {loaded} products for matching")

    def reload(self):
        """Public method to reload cache at runtime"""
        self.load_product_features()

    def _get_image_files(self, path):
        """Return up to 8 image file paths from folder or a single file"""
        if os.path.isfile(path):
            return [path]
        exts = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}
        out = []
        try:
            for fname in sorted(os.listdir(path)):
                if Path(fname).suffix.lower() in exts:
                    out.append(os.path.join(path, fname))
        except Exception:
            return []
        return out[:8]

    def extract_descriptors(self, image):
        """Return descriptors for image (ORB)"""
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            kps, desc = self.feature_detector.detectAndCompute(gray, None)
            return desc
        except Exception:
            return None

    def _rotate_image(self, image, angle):
        """Return rotated image (angle in degrees)"""
        if angle == 0:
            return image
        (h, w) = image.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(image, M, (w, h))
        return rotated

    def match_product(self, detected_image, min_good_matches=6):
        """
        Feature matching using KNN + ratio test. Returns (product, confidence, good_count).
        - Tries multiple rotations of the detected image to handle rotated packets.
        - Confidence = good_matches / min(len(desc_q), len(desc_db))
        """
        if detected_image is None or detected_image.size == 0:
            return None, 0.0, 0

        # Resize to a consistent area to stabilize descriptor counts
        try:
            detected_resized = cv2.resize(detected_image, (400, 400))
        except Exception:
            detected_resized = detected_image.copy()

        # Try rotations to increase robustness
        rotations = [0, 90, 180, 270]
        best_overall = None
        best_score = 0.0
        best_good = 0
        best_product = None

        # extract descriptors for each rotated version
        for angle in rotations:
            rotated = self._rotate_image(detected_resized, angle)
            desc_q = self.extract_descriptors(rotated)
            if desc_q is None or len(desc_q) < 4:
                continue

            for p_id, data in self.products_cache.items():
                desc_db = data.get('descriptors')
                if desc_db is None or len(desc_db) < 4:
                    # skip if DB image has no descriptors (we will rely on color histogram fallback later)
                    continue
                try:
                    matches = self.matcher.knnMatch(desc_q, desc_db, k=2)
                except Exception:
                    continue

                good = []
                for m_n in matches:
                    if len(m_n) < 2:
                        continue
                    m, n = m_n
                    if m.distance < 0.75 * n.distance:
                        good.append(m)

                good_count = len(good)
                # normalize confidence by the smaller descriptor count (fairer)
                denom = max(1, min(len(desc_q), len(desc_db)))
                conf = good_count / float(denom)

                # debug short: capture candidate
                # keep the best match across rotations and products
                if conf > best_score:
                    best_score = conf
                    best_overall = (p_id, angle)
                    best_good = good_count
                    best_product = data['product']

        # debug prints (help tuning)
        if best_product:
            print(f"DEBUG match: product={best_product.name} good={best_good} conf={best_score:.3f}")
        else:
            # for visibility, show top candidate counts (optional)
            # print("DEBUG match: no feature candidate found")
            pass

        # require some minimum good matches (caller may still require higher)
        if best_score > 0.03:  # very low floor to allow webcam testing; caller filters higher
            return best_product, best_score, best_good

        return None, 0.0, 0

    def calculate_histogram(self, image):
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1], None, [50, 60], [0, 180, 0, 256])
        hist = cv2.normalize(hist, hist).flatten()
        return hist

    def match_by_color_histogram(self, detected_image):
        """Fallback color histogram match"""
        if detected_image is None or detected_image.size == 0:
            return None, 0.0
        det_hist = self.calculate_histogram(cv2.resize(detected_image, (300, 300)))
        best = None
        best_score = -1.0
        for _, data in self.products_cache.items():
            try:
                prod_img = data['image']
                prod_hist = self.calculate_histogram(cv2.resize(prod_img, (300, 300)))
                sim = cv2.compareHist(det_hist.astype('float32'), prod_hist.astype('float32'), cv2.HISTCMP_CORREL)
                if sim > best_score:
                    best_score = sim
                    best = data['product']
            except Exception:
                continue
        # accept only reasonably strong color matches (tunable)
        if best_score > 0.18:
            # normalize similarity to 0..1-ish
            norm_conf = (best_score - 0.18) / (1.0 - 0.18)
            norm_conf = max(0.0, min(1.0, norm_conf))
            print(f"DEBUG color: product={best.name} sim={best_score:.3f}")
            return best, norm_conf
        return None, 0.0

    def hybrid_match(self, detected_image):
        """Try feature then color fallback"""
        product, confidence, good = self.match_product(detected_image)
        if product:
            return product, confidence, 'feature'
        product, confidence = self.match_by_color_histogram(detected_image)
        if product:
            return product, confidence, 'color'
        return None, 0.0, 'none'
