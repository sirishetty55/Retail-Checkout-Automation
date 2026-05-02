"""
Product Management Utility
Add, update, delete, and view products in the database
"""
from database import SessionLocal, Product, init_database
import sys


def list_products():
    """List all products"""
    session = SessionLocal()
    products = session.query(Product).all()
    session.close()
    
    if not products:
        print("No products found in database.")
        return
    
    print("\n" + "="*90)
    print(f"{'ID':<5} {'Name':<25} {'Price':<10} {'Category':<15} {'YOLO Class':<20} {'Stock':<8}")
    print("="*90)
    
    for p in products:
        print(f"{p.id:<5} {p.name[:24]:<25} ₹{p.price:<9.2f} {p.category[:14]:<15} {p.yolo_class_name[:19]:<20} {p.stock_quantity:<8}")
    
    print("="*90)
    print(f"Total products: {len(products)}\n")


def add_product():
    """Add a new product"""
    print("\n" + "="*60)
    print("ADD NEW PRODUCT")
    print("="*60)
    
    try:
        name = input("Product Name: ").strip()
        if not name:
            print("❌ Name cannot be empty")
            return
        
        price = float(input("Price (₹): ").strip())
        if price <= 0:
            print("❌ Price must be positive")
            return
        
        category = input("Category: ").strip() or "General"
        
        print("\nCommon YOLO classes:")
        print("  apple, banana, orange, bottle, cup, laptop, cell phone,")
        print("  book, backpack, chair, keyboard, mouse, etc.")
        yolo_class = input("YOLO Class Name: ").strip().lower()
        if not yolo_class:
            print("❌ YOLO class cannot be empty")
            return
        
        description = input("Description (optional): ").strip() or ""
        stock = int(input("Stock Quantity: ").strip() or "0")
        
        session = SessionLocal()
        product = Product(
            name=name,
            price=price,
            category=category,
            yolo_class_name=yolo_class,
            description=description,
            stock_quantity=stock
        )
        session.add(product)
        session.commit()
        product_id = product.id
        session.close()
        
        print(f"\n✅ Product added successfully! ID: {product_id}")
        
    except ValueError as e:
        print(f"❌ Invalid input: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")


def update_product():
    """Update an existing product"""
    list_products()
    
    try:
        product_id = int(input("\nEnter Product ID to update: ").strip())
        
        session = SessionLocal()
        product = session.query(Product).filter_by(id=product_id).first()
        
        if not product:
            print(f"❌ Product with ID {product_id} not found")
            session.close()
            return
        
        print(f"\nUpdating: {product.name}")
        print("(Press Enter to keep current value)")
        
        name = input(f"Name [{product.name}]: ").strip()
        if name:
            product.name = name
        
        price_input = input(f"Price [{product.price}]: ").strip()
        if price_input:
            product.price = float(price_input)
        
        category = input(f"Category [{product.category}]: ").strip()
        if category:
            product.category = category
        
        yolo_class = input(f"YOLO Class [{product.yolo_class_name}]: ").strip()
        if yolo_class:
            product.yolo_class_name = yolo_class
        
        stock_input = input(f"Stock [{product.stock_quantity}]: ").strip()
        if stock_input:
            product.stock_quantity = int(stock_input)
        
        session.commit()
        session.close()
        
        print(f"\n✅ Product updated successfully!")
        
    except ValueError as e:
        print(f"❌ Invalid input: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")


def delete_product():
    """Delete a product"""
    list_products()
    
    try:
        product_id = int(input("\nEnter Product ID to delete: ").strip())
        
        session = SessionLocal()
        product = session.query(Product).filter_by(id=product_id).first()
        
        if not product:
            print(f"❌ Product with ID {product_id} not found")
            session.close()
            return
        
        confirm = input(f"Delete '{product.name}'? (yes/no): ").strip().lower()
        
        if confirm == 'yes':
            session.delete(product)
            session.commit()
            print(f"\n✅ Product deleted successfully!")
        else:
            print("❌ Deletion cancelled")
        
        session.close()
        
    except ValueError as e:
        print(f"❌ Invalid input: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")


def search_products():
    """Search products by name or category"""
    query = input("\nSearch (name or category): ").strip().lower()
    
    if not query:
        return
    
    session = SessionLocal()
    products = session.query(Product).filter(
        (Product.name.ilike(f'%{query}%')) | 
        (Product.category.ilike(f'%{query}%'))
    ).all()
    session.close()
    
    if not products:
        print(f"No products found matching '{query}'")
        return
    
    print(f"\nFound {len(products)} product(s):")
    print("-"*90)
    for p in products:
        print(f"ID: {p.id} | {p.name} | ₹{p.price} | {p.category} | {p.yolo_class_name}")


def bulk_import():
    """Bulk import products from CSV"""
    print("\n" + "="*60)
    print("BULK IMPORT FROM CSV")
    print("="*60)
    print("\nCSV Format: name,price,category,yolo_class,description,stock")
    print("Example: Apple,50.0,Fruits,apple,Fresh red apples,100")
    
    filename = input("\nEnter CSV filename: ").strip()
    
    try:
        import csv
        
        with open(filename, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            session = SessionLocal()
            count = 0
            
            for row in reader:
                product = Product(
                    name=row['name'],
                    price=float(row['price']),
                    category=row.get('category', 'General'),
                    yolo_class_name=row['yolo_class'],
                    description=row.get('description', ''),
                    stock_quantity=int(row.get('stock', 0))
                )
                session.add(product)
                count += 1
            
            session.commit()
            session.close()
            
            print(f"\n✅ Imported {count} products successfully!")
            
    except FileNotFoundError:
        print(f"❌ File '{filename}' not found")
    except Exception as e:
        print(f"❌ Error: {e}")


def export_products():
    """Export products to CSV"""
    filename = input("\nEnter output filename (e.g., products.csv): ").strip()
    
    if not filename.endswith('.csv'):
        filename += '.csv'
    
    try:
        import csv
        
        session = SessionLocal()
        products = session.query(Product).all()
        session.close()
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'name', 'price', 'category', 'yolo_class', 'description', 'stock'])
            
            for p in products:
                writer.writerow([
                    p.id, p.name, p.price, p.category, 
                    p.yolo_class_name, p.description or '', p.stock_quantity
                ])
        
        print(f"\n✅ Exported {len(products)} products to '{filename}'")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def main_menu():
    """Main menu"""
    while True:
        print("\n" + "="*60)
        print("🛒 PRODUCT MANAGEMENT SYSTEM")
        print("="*60)
        print("\n1. List all products")
        print("2. Add new product")
        print("3. Update product")
        print("4. Delete product")
        print("5. Search products")
        print("6. Bulk import from CSV")
        print("7. Export to CSV")
        print("8. Initialize database")
        print("0. Exit")
        print("\n" + "="*60)
        
        choice = input("\nEnter choice: ").strip()
        
        if choice == '1':
            list_products()
        elif choice == '2':
            add_product()
        elif choice == '3':
            update_product()
        elif choice == '4':
            delete_product()
        elif choice == '5':
            search_products()
        elif choice == '6':
            bulk_import()
        elif choice == '7':
            export_products()
        elif choice == '8':
            print("\nInitializing database...")
            init_database()
            from database import add_sample_products
            add_sample_products()
            print("✅ Database initialized with sample products")
        elif choice == '0':
            print("\n👋 Goodbye!\n")
            break
        else:
            print("\n❌ Invalid choice. Please try again.")


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!\n")
        sys.exit(0)
