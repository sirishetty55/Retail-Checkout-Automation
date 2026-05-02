"""
Database models and management for Retail Checkout System
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
import config

# Create engine
engine = create_engine(config.DATABASE_URL, echo=False)
Base = declarative_base()
SessionLocal = sessionmaker(bind=engine)


class Product(Base):
    """Product model for storing product information"""
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    price = Column(Float, nullable=False)
    category = Column(String(100))
    description = Column(String(500))
    image_path = Column(String(300))
    stock_quantity = Column(Integer, default=0)
    yolo_class_name = Column(String(100))  # YOLO detected class name for auto-detection
    brand = Column(String(100))  # Brand name
    section = Column(String(100))  # Section/Department in store
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'price': self.price,
            'category': self.category,
            'description': self.description,
            'image_path': self.image_path,
            'stock_quantity': self.stock_quantity,
            'yolo_class_name': self.yolo_class_name,
            'is_active': self.is_active
        }


class Transaction(Base):
    """Transaction model for storing checkout history"""
    __tablename__ = 'transactions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    transaction_date = Column(DateTime, default=datetime.utcnow)
    total_amount = Column(Float, nullable=False)
    tax_amount = Column(Float, default=0.0)
    discount_amount = Column(Float, default=0.0)
    final_amount = Column(Float, nullable=False)
    payment_method = Column(String(50))
    customer_phone = Column(String(20))
    invoice_path = Column(String(300))
    items_json = Column(String(2000))  # JSON string of cart items
    
    def to_dict(self):
        return {
            'id': self.id,
            'transaction_date': self.transaction_date.isoformat(),
            'total_amount': self.total_amount,
            'tax_amount': self.tax_amount,
            'discount_amount': self.discount_amount,
            'final_amount': self.final_amount,
            'payment_method': self.payment_method,
            'customer_phone': self.customer_phone,
            'invoice_path': self.invoice_path
        }


def init_database():
    """Initialize database and create tables"""
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully!")


def load_products_from_folder(folder_path, default_price=100.0, default_category="General", default_stock=100):
    """
    Load products from a folder of images and add to database
    
    Args:
        folder_path: Path to folder containing product images
        default_price: Default price for products (can be updated later)
        default_category: Default category
        default_stock: Default stock quantity
    
    Image naming convention:
        - productname.jpg or productname.png
        - Example: apple.jpg, banana.png, laptop.jpg
        
    The filename (without extension) will be used as the YOLO class name
    """
    import os
    from pathlib import Path
    
    session = SessionLocal()
    
    if not os.path.exists(folder_path):
        print(f"❌ Folder not found: {folder_path}")
        session.close()
        return
    
    # Get all image files
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.webp']
    image_files = []
    
    for ext in image_extensions:
        image_files.extend(Path(folder_path).glob(f'*{ext}'))
        image_files.extend(Path(folder_path).glob(f'*{ext.upper()}'))
    
    if not image_files:
        print(f"❌ No image files found in: {folder_path}")
        session.close()
        return
    
    added_count = 0
    skipped_count = 0
    
    print(f"\n📂 Loading products from: {folder_path}")
    print("="*60)
    
    for image_path in image_files:
        # Extract product name from filename (without extension)
        product_name = image_path.stem
        yolo_class_name = product_name.lower().replace('_', ' ')
        
        # Check if product already exists
        existing = session.query(Product).filter_by(yolo_class_name=yolo_class_name).first()
        if existing:
            print(f"⏭️  Skipped (exists): {product_name}")
            skipped_count += 1
            continue
        
        # Create new product
        product = Product(
            name=product_name.replace('_', ' ').title(),
            price=default_price,
            category=default_category,
            yolo_class_name=yolo_class_name,
            description=f"Product: {product_name}",
            image_path=str(image_path),
            stock_quantity=default_stock
        )
        
        session.add(product)
        print(f"Added: {product.name} (YOLO class: {yolo_class_name})")
        added_count += 1
    
    session.commit()
    session.close()
    
    print("="*60)
    print(f"Added {added_count} new products")
    print(f"Skipped {skipped_count} existing products")
    print(f"Total products in database: {added_count + skipped_count}")
    print("\nTip: Use manage_products.py to update prices and categories")


def add_sample_products():
    """Add sample products for testing purposes"""
    session = SessionLocal()
    
    # Check if products already exist
    existing_count = session.query(Product).count()
    if existing_count > 0:
        print(f"Database already has {existing_count} products. Skipping sample data.")
        session.close()
        return
    
    # Sample products for testing
    sample_products = [
        {'name': 'Apple', 'price': 50.0, 'category': 'Fruits', 'yolo_class_name': 'apple'},
        {'name': 'Banana', 'price': 30.0, 'category': 'Fruits', 'yolo_class_name': 'banana'},
        {'name': 'Orange', 'price': 40.0, 'category': 'Fruits', 'yolo_class_name': 'orange'},
        {'name': 'Coca Cola Bottle', 'price': 60.0, 'category': 'Beverages', 'yolo_class_name': 'bottle'}
    ]
    
    for product_data in sample_products:
        product = Product(
            name=product_data['name'],
            price=product_data['price'],
            category=product_data['category'],
            yolo_class_name=product_data['yolo_class_name'],
            description=f"Sample product: {product_data['name']}",
            stock_quantity=100
        )
        session.add(product)
    
    session.commit()
    session.close()
    print(f"Added {len(sample_products)} sample products to database.")


def get_product_by_yolo_class(class_name):
    """Get product from database by YOLO class name"""
    session = SessionLocal()
    product = session.query(Product).filter(
        Product.yolo_class_name == class_name,
        Product.is_active == True
    ).first()
    session.close()
    return product


def get_all_products():
    """Get all active products"""
    session = SessionLocal()
    products = session.query(Product).filter(Product.is_active == True).all()
    session.close()
    return products


if __name__ == "__main__":
    print("Initializing database...")
    init_database()
    add_sample_products()
    print("Database setup complete!")
