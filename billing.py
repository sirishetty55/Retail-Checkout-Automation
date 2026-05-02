"""
Billing and Invoice Generation System
"""
from fpdf import FPDF
import qrcode
import os
from datetime import datetime
import json
import config
from database import SessionLocal, Transaction


class InvoiceGenerator:
    """Generate professional invoices with QR codes"""
    
    def __init__(self):
        self.store_name = config.STORE_NAME
        self.store_address = config.STORE_ADDRESS
        self.store_phone = config.STORE_PHONE
        self.store_email = config.STORE_EMAIL
        self.tax_rate = config.TAX_RATE
    
    def calculate_totals(self, cart_items):
        """Calculate subtotal, tax, and final total"""
        subtotal = sum(item['subtotal'] for item in cart_items)
        tax_amount = subtotal * self.tax_rate
        final_total = subtotal + tax_amount
        
        return {
            'subtotal': subtotal,
            'tax_amount': tax_amount,
            'tax_rate': self.tax_rate * 100,  # Convert to percentage
            'final_total': final_total
        }
    
    def generate_qr_code(self, transaction_id, total_amount):
        """Generate QR code for payment/verification"""
        qr_data = f"Transaction ID: {transaction_id}\nAmount: Rs.{total_amount:.2f}\nStore: {self.store_name}"
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        qr_image = qr.make_image(fill_color="black", back_color="white")
        qr_path = os.path.join(config.STATIC_DIR, f'qr_{transaction_id}.png')
        qr_image.save(qr_path)
        
        return qr_path
    
    def create_invoice(self, cart_summary, customer_phone=None, payment_method="Cash"):
        """Create detailed invoice PDF"""
        # Calculate totals
        totals = self.calculate_totals(cart_summary['items'])
        
        # Create transaction record
        session = SessionLocal()
        transaction = Transaction(
            total_amount=totals['subtotal'],
            tax_amount=totals['tax_amount'],
            discount_amount=0.0,
            final_amount=totals['final_total'],
            payment_method=payment_method,
            customer_phone=customer_phone,
            items_json=json.dumps(cart_summary['items'])
        )
        session.add(transaction)
        session.commit()
        transaction_id = transaction.id
        session.close()
        
        # Generate QR code
        qr_path = self.generate_qr_code(transaction_id, totals['final_total'])
        
        # Create PDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        
        # Header - Store Information
        pdf.set_font("Arial", 'B', 20)
        pdf.cell(0, 10, self.store_name, ln=True, align='C')
        
        pdf.set_font("Arial", '', 10)
        pdf.cell(0, 5, self.store_address, ln=True, align='C')
        pdf.cell(0, 5, f"Phone: {self.store_phone} | Email: {self.store_email}", ln=True, align='C')
        
        pdf.ln(5)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(5)
        
        # Invoice Title
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, "INVOICE", ln=True, align='C')
        pdf.ln(2)
        
        # Transaction Details
        pdf.set_font("Arial", '', 10)
        pdf.cell(95, 6, f"Transaction ID: #{transaction_id}", border=0)
        pdf.cell(95, 6, f"Date: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}", ln=True, align='R')
        
        if customer_phone:
            pdf.cell(95, 6, f"Customer Phone: {customer_phone}", ln=True)
        
        pdf.cell(95, 6, f"Payment Method: {payment_method}", ln=True)
        pdf.ln(5)
        
        # Table Header
        pdf.set_fill_color(200, 220, 255)
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(10, 8, "No.", 1, 0, 'C', True)
        pdf.cell(80, 8, "Item Name", 1, 0, 'C', True)
        pdf.cell(30, 8, "Price (Rs.)", 1, 0, 'C', True)
        pdf.cell(25, 8, "Qty", 1, 0, 'C', True)
        pdf.cell(45, 8, "Subtotal (Rs.)", 1, 1, 'C', True)
        
        # Table Content
        pdf.set_font("Arial", '', 10)
        for idx, item in enumerate(cart_summary['items'], 1):
            pdf.cell(10, 8, str(idx), 1, 0, 'C')
            pdf.cell(80, 8, item['name'][:30], 1, 0, 'L')
            pdf.cell(30, 8, f"{item['price']:.2f}", 1, 0, 'R')
            pdf.cell(25, 8, str(item['quantity']), 1, 0, 'C')
            pdf.cell(45, 8, f"{item['subtotal']:.2f}", 1, 1, 'R')
        
        pdf.ln(3)
        
        # Totals Section
        pdf.set_font("Arial", 'B', 10)
        
        # Subtotal
        pdf.cell(145, 8, "Subtotal:", 0, 0, 'R')
        pdf.cell(45, 8, f"Rs. {totals['subtotal']:.2f}", 1, 1, 'R')
        
        # Tax
        pdf.cell(145, 8, f"Tax ({totals['tax_rate']:.0f}%):", 0, 0, 'R')
        pdf.cell(45, 8, f"Rs. {totals['tax_amount']:.2f}", 1, 1, 'R')
        
        # Final Total
        pdf.set_font("Arial", 'B', 12)
        pdf.set_fill_color(200, 220, 255)
        pdf.cell(145, 10, "TOTAL:", 0, 0, 'R')
        pdf.cell(45, 10, f"Rs. {totals['final_total']:.2f}", 1, 1, 'R', True)
        
        pdf.ln(10)
        
        # QR Code
        if os.path.exists(qr_path):
            pdf.set_font("Arial", 'B', 10)
            pdf.cell(0, 6, "Scan QR Code for Payment/Verification:", ln=True, align='C')
            pdf.image(qr_path, x=80, y=pdf.get_y(), w=50)
            pdf.ln(55)
        
        # Footer
        pdf.ln(5)
        pdf.set_font("Arial", 'I', 9)
        pdf.cell(0, 5, "Thank you for shopping with us!", ln=True, align='C')
        pdf.cell(0, 5, "Please visit again!", ln=True, align='C')
        
        # Save PDF
        invoice_filename = f"invoice_{transaction_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        invoice_path = os.path.join(config.INVOICES_DIR, invoice_filename)
        pdf.output(invoice_path)
        
        # Update transaction with invoice path
        session = SessionLocal()
        transaction = session.query(Transaction).filter_by(id=transaction_id).first()
        if transaction:
            transaction.invoice_path = invoice_path
            session.commit()
        session.close()
        
        print(f"Invoice generated: {invoice_path}")
        
        return {
            'transaction_id': transaction_id,
            'invoice_path': invoice_path,
            'qr_path': qr_path,
            'totals': totals
        }


class BillingSystem:
    """Complete billing system with transaction management"""
    
    def __init__(self):
        self.invoice_generator = InvoiceGenerator()
    
    def process_checkout(self, cart_summary, customer_phone=None, payment_method="Cash"):
        """Process complete checkout with invoice generation"""
        if not cart_summary or cart_summary['item_count'] == 0:
            return {'error': 'Cart is empty'}
        
        # Generate invoice
        invoice_data = self.invoice_generator.create_invoice(
            cart_summary, 
            customer_phone, 
            payment_method
        )

        # Ensure invoice PDF exists
        invoice_path = invoice_data.get('invoice_path')
        if not invoice_path or not os.path.exists(invoice_path) or not invoice_path.lower().endswith('.pdf'):
            return {'success': False, 'error': 'Invoice PDF was not generated correctly', 'invoice_path': invoice_path}

        # Optionally send invoice via WhatsApp automatically
        whatsapp_result = None
        try:
            # Auto-send if customer_phone provided or config enables AUTO_SEND_WHATSAPP
            if customer_phone or config.AUTO_SEND_WHATSAPP:
                try:
                    from send_whatsapp import send_whatsapp_with_retry

                    # Prefer explicit customer phone; fallback to store phone if configured
                    phone_to_send = customer_phone if customer_phone else config.STORE_PHONE

                    whatsapp_result = send_whatsapp_with_retry(
                        phone_to_send,
                        invoice_path,
                        transaction_id=invoice_data['transaction_id'],
                        total_amount=invoice_data['totals']['final_total']
                    )
                except Exception as e:
                    whatsapp_result = {'success': False, 'error': f'WhatsApp send failed: {e}'}
        except Exception:
            # Non-fatal by default: don't break checkout on messaging errors
            whatsapp_result = {'success': False, 'error': 'WhatsApp send attempt failed unexpectedly'}

        # If the customer phone was provided and sending is required, optionally fail the checkout
        if customer_phone and whatsapp_result and not whatsapp_result.get('success') and config.FAIL_ON_WHATSAPP_FAILURE:
            return {
                'success': False,
                'error': 'Failed to deliver invoice via WhatsApp to customer phone',
                'whatsapp': whatsapp_result,
                'transaction_id': invoice_data['transaction_id'],
                'invoice_path': invoice_path
            }

        response = {
            'success': True,
            'transaction_id': invoice_data['transaction_id'],
            'invoice_path': invoice_path,
            'qr_path': invoice_data['qr_path'],
            'subtotal': invoice_data['totals']['subtotal'],
            'tax_amount': invoice_data['totals']['tax_amount'],
            'final_total': invoice_data['totals']['final_total'],
            'items': cart_summary['items'],
            'whatsapp': whatsapp_result
        }

        return response
    
    def get_transaction_history(self, limit=10):
        """Get recent transaction history"""
        session = SessionLocal()
        transactions = session.query(Transaction).order_by(
            Transaction.transaction_date.desc()
        ).limit(limit).all()
        
        history = [t.to_dict() for t in transactions]
        session.close()
        
        return history
    
    def get_transaction_by_id(self, transaction_id):
        """Get specific transaction details"""
        session = SessionLocal()
        transaction = session.query(Transaction).filter_by(id=transaction_id).first()
        session.close()
        
        if transaction:
            return transaction.to_dict()
        return None


if __name__ == "__main__":
    # Test billing system
    from database import init_database, add_sample_products
    
    print("Initializing database...")
    init_database()
    add_sample_products()
    
    # Create sample cart
    sample_cart = {
        'items': [
            {'id': 1, 'name': 'Apple', 'price': 50.0, 'quantity': 2, 'subtotal': 100.0},
            {'id': 2, 'name': 'Banana', 'price': 30.0, 'quantity': 3, 'subtotal': 90.0},
            {'id': 4, 'name': 'Coca Cola Bottle', 'price': 60.0, 'quantity': 1, 'subtotal': 60.0}
        ],
        'total': 250.0,
        'item_count': 3
    }
    
    billing = BillingSystem()
    result = billing.process_checkout(sample_cart, customer_phone="+1234567890", payment_method="Cash")
    
    if result.get('success'):
        print(f"\nCheckout successful!")
        print(f"Transaction ID: {result['transaction_id']}")
        print(f"Subtotal: Rs.{result['subtotal']:.2f}")
        print(f"Tax: Rs.{result['tax_amount']:.2f}")
        print(f"Final Total: Rs.{result['final_total']:.2f}")
        print(f"Invoice: {result['invoice_path']}")
