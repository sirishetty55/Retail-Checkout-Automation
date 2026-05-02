"""
Smart Product Import - Handles Nested Folder Structure
Automatically extracts: Section → Category → Brand → Product Images

Folder Structure Example:
retail_checkout/
├── Electronics/
│   ├── Laptops/
│   │   ├── Dell/
│   │   │   ├── image1.jpg
│   │   │   ├── image2.jpg
│   │   │   └── ...
│   │   └── HP/
│   └── Phones/
└── Groceries/
    └── Fruits/
        └── Fresh/

Run this script whenever you add new product images.
It will automatically skip already imported products.
"""

import os
from pathlib import Path
from database import SessionLocal, Product, init_database


# ============================================================================
# CONFIGURATION - UPDATE THIS PATH
# ============================================================================

# Your main product folder path
PRODUCT_ROOT_FOLDER = r"C:\Users\SIRI A SHETTY\OneDrive\ドキュメント\Retail Checkout Automation\retail_checkout"

# Default values (can be updated later via manage_products.py)
DEFAULT_PRICE = 100.0
DEFAULT_STOCK = 100

# ============================================================================


def extract_folder_structure(image_path, root_folder):
    """
    Extract section, category, brand from folder structure
    
    Example path:
    root/Electronics/Laptops/Dell/product.jpg
    → section=Electronics, category=Laptops, brand=Dell
    """
    relative_path = Path(image_path).relative_to(root_folder)
    parts = relative_path.parts[:-1]  # Exclude filename
    
    section = parts[0] if len(parts) > 0 else "General"
    category = parts[1] if len(parts) > 1 else "Uncategorized"
    brand = parts[2] if len(parts) > 2 else "Generic"
    
    return section, category, brand


def get_yolo_class_from_path(image_path):
    """
    Extract YOLO class name from folder structure or filename
    Priority: filename > parent folder > grandparent folder
    """
    path_obj = Path(image_path)
    
    # Try filename first (without extension)
    filename = path_obj.stem.lower()
    if filename and not filename.startswith('image') and not filename.isdigit():
        return filename.replace('_', ' ').replace('-', ' ')
    
    # Try parent folder
    parent = path_obj.parent.name.lower()
    if parent and parent not in ['images', 'photos', 'pics']:
        return parent.replace('_', ' ').replace('-', ' ')
    
    # Try grandparent folder
    grandparent = path_obj.parent.parent.name.lower()
    return grandparent.replace('_', ' ').replace('-', ' ')


def find_all_images(root_folder):
    """Find all image files in nested folder structure"""
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}
    image_files = []
    
    for root, dirs, files in os.walk(root_folder):
        for file in files:
            if Path(file).suffix.lower() in image_extensions:
                image_files.append(os.path.join(root, file))
    
    return image_files


def group_images_by_product(image_files, root_folder):
    """
    Group images by product (same folder = same product)
    Returns: {product_key: [image_paths]}
    """
    products = {}
    
    for image_path in image_files:
        # Use parent folder as product identifier
        product_folder = str(Path(image_path).parent)
        
        if product_folder not in products:
            products[product_folder] = []
        
        products[product_folder].append(image_path)
    
    return products


def import_products_smart(root_folder=PRODUCT_ROOT_FOLDER):
    """
    Smart import with nested folder support
    Automatically skips already imported products
    """
    if not os.path.exists(root_folder):
        print(f"\n❌ Folder not found: {root_folder}")
        print("💡 Update PRODUCT_ROOT_FOLDER in this script")
        return
    
    print("\n" + "="*70)
    print("📦 SMART PRODUCT IMPORT")
    print("="*70)
    print(f"📁 Root Folder: {root_folder}")
    print("="*70 + "\n")
    
    # Initialize database
    init_database()
    session = SessionLocal()
    
    # Find all images
    print("🔍 Scanning for images...")
    image_files = find_all_images(root_folder)
    print(f"✅ Found {len(image_files)} images\n")
    
    if not image_files:
        print("❌ No images found!")
        print("💡 Make sure images are in nested folders under:")
        print(f"   {root_folder}")
        session.close()
        return
    
    # Group images by product
    print("📦 Grouping images by product...")
    products_dict = group_images_by_product(image_files, root_folder)
    print(f"✅ Found {len(products_dict)} products\n")
    
    # Import products
    added_count = 0
    skipped_count = 0
    updated_count = 0
    
    print("🔄 Importing products...")
    print("-"*70)
    
    for product_folder, image_paths in products_dict.items():
        # Extract metadata from folder structure
        section, category, brand = extract_folder_structure(image_paths[0], root_folder)
        
        # Generate unique YOLO class name (include brand/category for uniqueness)
        folder_name = Path(product_folder).name.lower()
        yolo_class_name = f"{brand.lower()} {folder_name}".replace('_', ' ').replace('-', ' ')
        
        # Generate product name
        product_name = f"{brand} {Path(product_folder).name}".title()
        
        # Check if product already exists (ONLY by unique folder path)
        existing = session.query(Product).filter(
            Product.image_path == product_folder
        ).first()
        
        if existing:
            # Update image count if needed
            if len(image_paths) > 5:
                print(f"⏭️  Skipped: {product_name} (already exists)")
            else:
                print(f"⏭️  Skipped: {product_name} (already exists)")
            skipped_count += 1
            continue
        
        # Create new product
        product = Product(
            name=product_name,
            price=DEFAULT_PRICE,
            category=category,
            yolo_class_name=yolo_class_name,
            description=f"{brand} {category} - {len(image_paths)} images",
            image_path=product_folder,  # Store folder path
            stock_quantity=DEFAULT_STOCK,
            brand=brand,
            section=section
        )
        
        session.add(product)
        print(f"✅ Added: {product_name}")
        print(f"   Section: {section} | Category: {category} | Brand: {brand}")
        print(f"   YOLO Class: {yolo_class_name} | Images: {len(image_paths)}")
        added_count += 1
    
    session.commit()
    session.close()
    
    print("-"*70)
    print(f"\n📊 IMPORT SUMMARY:")
    print(f"   ✅ Added: {added_count} new products")
    print(f"   ⏭️  Skipped: {skipped_count} existing products")
    print(f"   📁 Total Products: {added_count + skipped_count}")
    print("\n💡 Next Steps:")
    print("   1. Run: python manage_products.py")
    print("   2. Update prices for your products")
    print("   3. Run: python auto_checkout.py to test")
    print("\n" + "="*70 + "\n")


def show_folder_structure(root_folder=PRODUCT_ROOT_FOLDER):
    """Display current folder structure"""
    if not os.path.exists(root_folder):
        print(f"❌ Folder not found: {root_folder}")
        return
    
    print("\n" + "="*70)
    print("📁 CURRENT FOLDER STRUCTURE")
    print("="*70 + "\n")
    
    for root, dirs, files in os.walk(root_folder):
        level = root.replace(root_folder, '').count(os.sep)
        indent = ' ' * 2 * level
        folder_name = os.path.basename(root)
        print(f'{indent}📂 {folder_name}/')
        
        subindent = ' ' * 2 * (level + 1)
        image_count = sum(1 for f in files if Path(f).suffix.lower() in {'.jpg', '.jpeg', '.png', '.bmp', '.webp'})
        if image_count > 0:
            print(f'{subindent}🖼️  {image_count} images')
    
    print("\n" + "="*70 + "\n")


def main():
    """Main menu"""
    print("\n" + "="*70)
    print("🛒 SMART PRODUCT IMPORT SYSTEM")
    print("="*70)
    print("\n1. Import Products (Auto-skip existing)")
    print("2. Show Folder Structure")
    print("3. Update Configuration")
    print("0. Exit")
    print("\n" + "="*70)
    
    choice = input("\nEnter choice: ").strip()
    
    if choice == '1':
        import_products_smart()
    elif choice == '2':
        show_folder_structure()
    elif choice == '3':
        print(f"\n📝 Current Configuration:")
        print(f"   Root Folder: {PRODUCT_ROOT_FOLDER}")
        print(f"   Default Price: ₹{DEFAULT_PRICE}")
        print(f"   Default Stock: {DEFAULT_STOCK}")
        print(f"\n💡 Edit this file to change configuration")
        print(f"   File: smart_import_products.py")
        print(f"   Lines: 22-28")
    elif choice == '0':
        print("\n👋 Goodbye!\n")
    else:
        print("\n❌ Invalid choice")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!\n")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
