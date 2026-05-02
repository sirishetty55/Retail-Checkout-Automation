"""
Store Setup Wizard
Configure your store details for invoices
Run this once to set up your store information
"""

from database import SessionLocal, Base, engine
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
import os


class StoreSetting(Base):
    """Store settings model"""
    __tablename__ = 'store_settings'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    store_name = Column(String(200))
    store_address = Column(String(500))
    store_phone = Column(String(20))
    store_email = Column(String(100))
    updated_at = Column(DateTime, default=datetime.utcnow)


def get_store_settings():
    """Get current store settings"""
    session = SessionLocal()
    settings = session.query(StoreSetting).first()
    session.close()
    return settings


def save_store_settings(name, address, phone, email):
    """Save or update store settings"""
    session = SessionLocal()
    
    # Check if settings exist
    settings = session.query(StoreSetting).first()
    
    if settings:
        # Update existing
        settings.store_name = name
        settings.store_address = address
        settings.store_phone = phone
        settings.store_email = email
        settings.updated_at = datetime.utcnow()
    else:
        # Create new
        settings = StoreSetting(
            store_name=name,
            store_address=address,
            store_phone=phone,
            store_email=email
        )
        session.add(settings)
    
    session.commit()
    session.close()
    
    # Also update config.py
    update_config_file(name, address, phone, email)


def update_config_file(name, address, phone, email):
    """Update config.py with store details"""
    config_path = os.path.join(os.path.dirname(__file__), 'config.py')
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Update store details in config
        content = content.replace(
            'STORE_NAME = os.getenv(\'STORE_NAME\', "Your Store Name")',
            f'STORE_NAME = os.getenv(\'STORE_NAME\', "{name}")'
        )
        content = content.replace(
            'STORE_ADDRESS = os.getenv(\'STORE_ADDRESS\', "Your Store Address")',
            f'STORE_ADDRESS = os.getenv(\'STORE_ADDRESS\', "{address}")'
        )
        content = content.replace(
            'STORE_PHONE = os.getenv(\'STORE_PHONE\', "+1234567890")',
            f'STORE_PHONE = os.getenv(\'STORE_PHONE\', "{phone}")'
        )
        content = content.replace(
            'STORE_EMAIL = os.getenv(\'STORE_EMAIL\', "your-email@example.com")',
            f'STORE_EMAIL = os.getenv(\'STORE_EMAIL\', "{email}")'
        )
        
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("✅ Config file updated")
    except Exception as e:
        print(f"⚠️  Could not update config file: {e}")


def setup_wizard():
    """Interactive setup wizard"""
    print("\n" + "="*70)
    print("🏪 STORE SETUP WIZARD")
    print("="*70)
    
    # Check if settings already exist
    existing = get_store_settings()
    if existing:
        print("\n⚠️  Store settings already exist:")
        print(f"   Name: {existing.store_name}")
        print(f"   Address: {existing.store_address}")
        print(f"   Phone: {existing.store_phone}")
        print(f"   Email: {existing.store_email}")
        
        update = input("\nDo you want to update these settings? (yes/no): ").strip().lower()
        if update != 'yes':
            print("\n✅ Keeping existing settings")
            return
    
    print("\n📝 Enter your store details:")
    print("   (These will appear on invoices)")
    print("-"*70)
    
    # Get store details
    store_name = input("\n🏪 Store Name: ").strip()
    if not store_name:
        store_name = "Your Store Name"
    
    store_address = input("📍 Store Address: ").strip()
    if not store_address:
        store_address = "Your Store Address"
    
    store_phone = input("📞 Store Phone: ").strip()
    if not store_phone:
        store_phone = "+1234567890"
    
    store_email = input("📧 Store Email: ").strip()
    if not store_email:
        store_email = "your-email@example.com"
    
    # Confirm
    print("\n" + "="*70)
    print("📋 CONFIRM DETAILS:")
    print("="*70)
    print(f"   Store Name: {store_name}")
    print(f"   Address: {store_address}")
    print(f"   Phone: {store_phone}")
    print(f"   Email: {store_email}")
    print("="*70)
    
    confirm = input("\nSave these settings? (yes/no): ").strip().lower()
    
    if confirm == 'yes':
        # Create table if doesn't exist
        Base.metadata.create_all(bind=engine)
        
        # Save settings
        save_store_settings(store_name, store_address, store_phone, store_email)
        
        print("\n✅ Store settings saved successfully!")
        print("\n💡 These details will appear on all invoices")
        print("💡 Run this script again anytime to update")
    else:
        print("\n❌ Settings not saved")
    
    print("\n" + "="*70 + "\n")


def display_current_settings():
    """Display current store settings"""
    settings = get_store_settings()
    
    if not settings:
        print("\n⚠️  No store settings found")
        print("💡 Run the setup wizard to configure your store")
        return
    
    print("\n" + "="*70)
    print("🏪 CURRENT STORE SETTINGS")
    print("="*70)
    print(f"   Store Name: {settings.store_name}")
    print(f"   Address: {settings.store_address}")
    print(f"   Phone: {settings.store_phone}")
    print(f"   Email: {settings.store_email}")
    print(f"   Last Updated: {settings.updated_at}")
    print("="*70 + "\n")


def main():
    """Main menu"""
    print("\n" + "="*70)
    print("🏪 STORE CONFIGURATION")
    print("="*70)
    print("\n1. Setup/Update Store Details")
    print("2. View Current Settings")
    print("0. Exit")
    print("\n" + "="*70)
    
    choice = input("\nEnter choice: ").strip()
    
    if choice == '1':
        setup_wizard()
    elif choice == '2':
        display_current_settings()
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
