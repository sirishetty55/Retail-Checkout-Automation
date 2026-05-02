# list_products.py
from database import SessionLocal, Product
import os

session = SessionLocal()
prods = session.query(Product).all()
print(f"Found {len(prods)} products in DB\n")
for p in prods:
    print(f"ID: {p.id} | name: {p.name!r} | price: {getattr(p,'price',None)} | image_path: {p.image_path!r}")
    if p.image_path:
        exists = os.path.exists(p.image_path)
        print("   -> exists:", exists)
session.close()
