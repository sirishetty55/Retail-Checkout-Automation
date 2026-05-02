"""
Import Products from Folder - Easy Product Loading Script

This script loads product images from your folder and adds them to the database.
Simply update the PRODUCT_FOLDER_PATH and run this script.
"""

from database import init_database, load_products_from_folder, SessionLocal, Product
import os
import argparse
from pathlib import Path
import sys

# ============================================================================
# CONFIGURATION - UPDATE THIS WITH YOUR FOLDER PATH
# ============================================================================

# 📁 PASTE YOUR PRODUCT FOLDER PATH HERE
PRODUCT_FOLDER_PATH = r"C:\path\to\your\product\images"

# Default values for new products (you can update these later via manage_products.py)
DEFAULT_PRICE = 100.0           # Default price in rupees
DEFAULT_CATEGORY = "General"    # Default category
DEFAULT_STOCK = 100             # Default stock quantity

# ============================================================================


def main():
    """Main function to import products"""
    print("\n" + "="*70)
    print("📦 PRODUCT IMPORT UTILITY")
    print("="*70)
    
    # Allow overriding product folder path from command-line
    parser = argparse.ArgumentParser(description="Import product images into database")
    parser.add_argument('--path', '-p', type=str, help='Path to product images folder')
    parser.add_argument('--price', type=float, default=DEFAULT_PRICE, help='Default price for imported products')
    parser.add_argument('--category', type=str, default=DEFAULT_CATEGORY, help='Default category')
    parser.add_argument('--stock', type=int, default=DEFAULT_STOCK, help='Default stock quantity')
    args = parser.parse_args()

    if args.path:
        folder_path = args.path
    else:
        folder_path = PRODUCT_FOLDER_PATH

    # Check if folder path is still default and not provided
    if folder_path == r"C:\path\to\your\product\images":
        print("\n⚠️  ERROR: Please provide the product folder path with --path or update PRODUCT_FOLDER_PATH in this script!")
        print("\nExample:")
        print('   python import_products.py --path "C:\\Users\\You\\Pictures\\Products"')
        print("\n" + "="*70 + "\n")
        return
    
    # Check if folder exists
    if not os.path.exists(folder_path):
        print(f"\n❌ ERROR: Folder not found!")
        print(f"📁 Path: {folder_path}")
        print("\n💡 Make sure:")
        print("  • The path is correct")
        print("  • The folder exists")
        print("  • You have access permissions")
        print("\n" + "="*70 + "\n")
        return
    
    # Initialize database
    print("\n🔄 Initializing database...")
    init_database()
    
    # Load products from folder
    print(f"\n🔄 Loading products from folder...")
    print(f"📁 Folder: {folder_path}")
    print(f"💰 Default Price: ₹{args.price}")
    print(f"📂 Default Category: {args.category}")
    print(f"📊 Default Stock: {args.stock}")
    
    # If interactive or use-folder-name options are provided, perform per-file import
    parser2 = argparse.ArgumentParser(add_help=False)
    parser2.add_argument('--interactive', action='store_true', help='Prompt for product name per file')
    parser2.add_argument('--use-folder-name', action='store_true', help='Use provided folder name as base for product names')
    parser2.add_argument('--force', action='store_true', help='Force add even if yolo_class_name exists')
    parser2.add_argument('--recursive', action='store_true', help='Search subdirectories recursively')
    parser2.add_argument('--name-from', choices=['file', 'parent', 'relative'], default='file',
                        help="Where to derive product name from: 'file' (filename), 'parent' (immediate parent folder), or 'relative' (full relative path from provided folder)")
    # Reparse sys.argv to capture the extra flags (they may be present)
    extra_args, _ = parser2.parse_known_args()

    # Gather image files
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.webp']
    image_files = []
    if extra_args.recursive:
        for ext in image_extensions:
            image_files.extend(list(Path(folder_path).rglob(f'*{ext}')))
            image_files.extend(list(Path(folder_path).rglob(f'*{ext.upper()}')))
    else:
        for ext in image_extensions:
            image_files.extend(list(Path(folder_path).glob(f'*{ext}')))
            image_files.extend(list(Path(folder_path).glob(f'*{ext.upper()}')))

    if not image_files:
        print(f"\n❌ No image files found in: {folder_path}")
        return

    # If no special behavior requested, fall back to bulk loader
    if not (extra_args.interactive or extra_args.use_folder_name or extra_args.force):
        load_products_from_folder(
            folder_path=folder_path,
            default_price=args.price,
            default_category=args.category,
            default_stock=args.stock
        )
        return

    # Per-file import logic (interactive or folder-based naming)
    session = SessionLocal()
    added = 0
    skipped = 0
    folder_base = Path(folder_path).stem

    import re

    def normalize_name(s: str) -> str:
        s = s.strip()
        # remove leading numbers and punctuation like '3.' or '02 - '
        s = re.sub(r'^[0-9]+[\.\- _]*', '', s)
        s = s.replace('_', ' ').strip()
        return s

    def looks_generic(stem: str) -> bool:
        low = stem.lower()
        if len(low) <= 3:
            return True
        if re.match(r'^(input|img|image|photo|pic|scan)[\W_]*\d*$', low):
            return True
        if re.match(r'^\d+$', low):
            return True
        return False

    for idx, image_path in enumerate(sorted(image_files), start=1):
        stem = image_path.stem

        # Determine product name based on --name-from
        name_from = extra_args.name_from

        if name_from == 'file':
            # if filename is generic, prefer parent folder
            if looks_generic(stem) and image_path.parent != Path(folder_path):
                suggested_name = normalize_name(image_path.parent.name)
            elif extra_args.use_folder_name:
                suggested_name = f"{folder_base} {idx}"
            else:
                suggested_name = normalize_name(stem).title()

        elif name_from == 'parent':
            suggested_name = normalize_name(image_path.parent.name)

        else:  # relative
            try:
                rel = Path(image_path).relative_to(folder_path).parent
                if str(rel) in ('', '.'):
                    suggested_name = normalize_name(stem).title()
                else:
                    parts = [normalize_name(p) for p in rel.parts]
                    suggested_name = ' '.join(parts + [normalize_name(stem)])
            except Exception:
                suggested_name = normalize_name(stem).title()

        if extra_args.interactive:
            try:
                user_input = input(f"Product name for '{image_path.name}' [{suggested_name}]: ").strip()
            except KeyboardInterrupt:
                print("\nImport cancelled by user")
                session.close()
                return
            product_name = user_input or suggested_name
        else:
            product_name = suggested_name

        yolo_class_name = product_name.lower().replace('_', ' ')

        # Check if exists
        existing = session.query(Product).filter_by(yolo_class_name=yolo_class_name).first()
        if existing and not extra_args.force:
            print(f"⏭️  Skipped (exists): {product_name} -> {yolo_class_name}")
            skipped += 1
            continue

        # Create product
        product = Product(
            name=product_name,
            price=args.price,
            category=args.category,
            yolo_class_name=yolo_class_name,
            description=f"Imported from {image_path.name}",
            image_path=str(image_path),
            stock_quantity=args.stock
        )
        session.add(product)
        session.commit()
        print(f"Added: {product.name} (YOLO class: {yolo_class_name})")
        added += 1

    session.close()
    print("="*60)
    print(f"Added {added} new products")
    print(f"Skipped {skipped} existing products")
    print("Import complete")
    
    print("\n" + "="*70)
    print("✅ IMPORT COMPLETE!")
    print("="*70)
    print("\n📝 Next Steps:")
    print("  1. Run: python manage_products.py")
    print("  2. Update prices and categories for your products")
    print("  3. Run: python run_detection.py to test")
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Import cancelled by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
