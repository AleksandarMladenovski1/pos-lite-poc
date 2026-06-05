from datetime import datetime, timedelta
import bcrypt
from .models import db, User, Category, Product, Sale, SaleItem


def _hash(pw):
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt(12)).decode()


def seed_database():
    if User.query.first():
        return
    admin = User(name="Store Admin", email="admin@pos.local", password_hash=_hash("admin123"), role="ADMIN")
    cashier = User(name="Cashier One", email="cashier@pos.local", password_hash=_hash("cashier123"), role="CASHIER")
    db.session.add_all([admin, cashier])
    cats = [Category(name=n) for n in ["Electronics", "Food", "Clothes", "Home"]]
    db.session.add_all(cats)
    db.session.flush()
    products = [
        Product(name="USB Cable", price=9.99, stock_quantity=50, category_id=cats[0].id, sku="USB-01"),
        Product(name="Wireless Mouse", price=24.99, stock_quantity=8, low_stock_threshold=10, category_id=cats[0].id, sku="MOU-02"),
        Product(name="Organic Pasta", price=3.49, stock_quantity=120, category_id=cats[1].id),
        Product(name="T-Shirt Blue", price=14.99, stock_quantity=5, low_stock_threshold=10, category_id=cats[2].id),
        Product(name="Desk Lamp", price=29.99, stock_quantity=15, category_id=cats[3].id),
    ]
    db.session.add_all(products)
    db.session.flush()
    sale = Sale(total_price=34.98, date=datetime.utcnow() - timedelta(days=1), cashier_id=cashier.id)
    db.session.add(sale)
    db.session.flush()
    db.session.add(SaleItem(sale_id=sale.id, product_id=products[0].id, quantity=2, price=9.99, line_total=19.98))
    db.session.add(SaleItem(sale_id=sale.id, product_id=products[2].id, quantity=1, price=3.49, line_total=3.49))
    sale.total_price = 23.47
    db.session.commit()
