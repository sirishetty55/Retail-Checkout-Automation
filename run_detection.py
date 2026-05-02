"""
Standalone script to run real-time product detection
"""
from product_detector import RealtimeCheckout
from billing import BillingSystem
from database import init_database, add_sample_products
import sys


def main():
    """Main function to run detection and checkout"""
    print("\n" + "="*70)
    print("🛒 RETAIL CHECKOUT AUTOMATION - REAL-TIME DETECTION")
    print("="*70)
    print("\nInitializing system...")
    
    # Initialize database
    init_database()
    add_sample_products()
    
    print("✅ Database initialized")
    print("✅ YOLOv8 model loading...")
    
    # Create checkout system
    checkout = RealtimeCheckout()
    
    print("\n" + "="*70)
    print("📹 Starting camera detection...")
    print("="*70)
    print("\n💡 Instructions:")
    print("   • Point camera at products")
    print("   • Press SPACE to add detected items to cart")
    print("   • Press C to clear cart")
    print("   • Press S to save and checkout")
    print("   • Press Q to quit")
    print("\n" + "="*70 + "\n")
    
    # Run detection
    cart_result = checkout.run()
    
    if cart_result and cart_result['item_count'] > 0:
        print("\n" + "="*70)
        print("💳 PROCESSING CHECKOUT")
        print("="*70)
        
        # Get customer details (optional)
        print("\n📱 Enter customer phone (optional, press Enter to skip):")
        customer_phone = input("   Phone: ").strip()
        if not customer_phone:
            customer_phone = None
        
        print("\n💰 Select payment method:")
        print("   1. Cash")
        print("   2. Card")
        print("   3. UPI")
        print("   4. Other")
        
        payment_choice = input("   Choice (1-4): ").strip()
        payment_methods = {
            '1': 'Cash',
            '2': 'Card',
            '3': 'UPI',
            '4': 'Other'
        }
        payment_method = payment_methods.get(payment_choice, 'Cash')
        
        # Process checkout
        billing = BillingSystem()
        result = billing.process_checkout(cart_result, customer_phone, payment_method)
        
        if result.get('success'):
            print("\n" + "="*70)
            print("✅ CHECKOUT SUCCESSFUL!")
            print("="*70)
            print(f"\n📋 Transaction ID: #{result['transaction_id']}")
            print(f"💵 Subtotal:      ₹{result['subtotal']:.2f}")
            print(f"📊 Tax (18%):     ₹{result['tax_amount']:.2f}")
            print(f"💰 Final Total:   ₹{result['final_total']:.2f}")
            print(f"💳 Payment:       {payment_method}")
            print(f"\n📄 Invoice saved: {result['invoice_path']}")
            print(f"📱 QR Code saved: {result['qr_path']}")
            
            # Ask if user wants to send invoice via WhatsApp
            if customer_phone:
                print("\n📲 Send invoice via WhatsApp? (y/n):")
                send_choice = input("   Choice: ").strip().lower()
                
                if send_choice == 'y':
                    from send_whatsapp import send_whatsapp_with_retry
                    print("📲 Sending invoice via WhatsApp...")
                    whatsapp_result = send_whatsapp_with_retry(
                        customer_phone, 
                        result['invoice_path'],
                        transaction_id=result['transaction_id'],
                        total_amount=result['final_total']
                    )
                    if whatsapp_result['success']:
                        print("✅ Invoice sent via WhatsApp!")
                        print(f"📱 Message ID: {whatsapp_result.get('message_sid', 'N/A')}")
                    else:
                        print(f"⚠️  Failed to send WhatsApp: {whatsapp_result.get('error', 'Unknown error')}")
            
            print("\n" + "="*70)
            print("🎉 Thank you for shopping with us!")
            print("="*70 + "\n")
        else:
            print("\n❌ Checkout failed:", result.get('error'))
    else:
        print("\n⚠️  No items in cart. Checkout cancelled.")
    
    print("\n👋 Goodbye!\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Detection interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
