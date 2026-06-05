import os
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
import bcrypt
from dotenv import load_dotenv
from .models import db, User, Category, Product, Sale, SaleItem
from .seed import seed_database

load_dotenv()
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(BASE, "static")
DOCS = os.path.join(BASE, "docs")


def create_app():
    app = Flask(__name__, static_folder=STATIC, static_url_path="/static")
    db_url = os.getenv("DATABASE_URL", "sqlite:///poslite.db")
    if not db_url.startswith("sqlite"):
        db_url = "sqlite:///poslite.db"
    app.config.update(
        SECRET_KEY=os.getenv("FLASK_SECRET_KEY", "dev"),
        JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY", "jwt-dev"),
        SQLALCHEMY_DATABASE_URI=db_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )
    CORS(app)
    db.init_app(app)
    JWTManager(app)

    def admin_only(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*a, **k):
            u = db.session.get(User, int(get_jwt_identity()))
            if u.role != "ADMIN":
                return jsonify({"error": "Forbidden"}), 403
            return fn(u, *a, **k)
        return wrapper

    def prod_json(p):
        return {
            "id": p.id, "name": p.name, "price": p.price, "stock_quantity": p.stock_quantity,
            "low_stock_threshold": p.low_stock_threshold, "category_id": p.category_id,
            "category_name": p.category.name if p.category else None,
            "sku": p.sku, "is_active": p.is_active,
            "low_stock": p.stock_quantity <= p.low_stock_threshold,
        }

    @app.route("/api/v1/health")
    def health():
        return jsonify({"status": "ok", "app": "POS Lite POC"})

    @app.route("/api/v1/auth/login", methods=["POST"])
    def login():
        d = request.get_json() or {}
        u = User.query.filter_by(email=d.get("email", "").strip().lower()).first()
        if not u or not bcrypt.checkpw((d.get("password") or "").encode(), u.password_hash.encode()):
            return jsonify({"error": "Invalid credentials"}), 401
        return jsonify({"access_token": create_access_token(str(u.id)),
                        "user": {"id": u.id, "name": u.name, "email": u.email, "role": u.role}})

    @app.route("/api/v1/categories")
    @jwt_required()
    def categories():
        return jsonify([{"id": c.id, "name": c.name} for c in Category.query.all()])

    @app.route("/api/v1/products")
    @jwt_required()
    def products():
        q = Product.query.filter_by(is_active=True)
        search = request.args.get("q")
        if search:
            q = q.filter(Product.name.ilike(f"%{search}%"))
        return jsonify([prod_json(p) for p in q.all()])

    @app.route("/api/v1/products", methods=["POST"])
    @admin_only
    def create_product(user):
        d = request.get_json() or {}
        p = Product(name=d["name"], price=float(d["price"]), stock_quantity=int(d.get("stock_quantity", 0)),
                    category_id=d["category_id"], sku=d.get("sku"), low_stock_threshold=int(d.get("low_stock_threshold", 10)))
        db.session.add(p)
        db.session.commit()
        return jsonify(prod_json(p)), 201

    @app.route("/api/v1/sales", methods=["POST"])
    @jwt_required()
    def checkout():
        u = db.session.get(User, int(get_jwt_identity()))
        lines = (request.get_json() or {}).get("items", [])
        if not lines:
            return jsonify({"error": "Empty cart"}), 400
        try:
            total = 0
            sale = Sale(cashier_id=u.id, total_price=0)
            db.session.add(sale)
            db.session.flush()
            for line in lines:
                p = db.session.get(Product, line["product_id"])
                qty = int(line["quantity"])
                if not p or qty <= 0 or p.stock_quantity < qty:
                    raise ValueError(f"Insufficient stock for {p.name if p else 'product'}")
                lt = round(p.price * qty, 2)
                total += lt
                p.stock_quantity -= qty
                db.session.add(SaleItem(sale_id=sale.id, product_id=p.id, quantity=qty, price=p.price, line_total=lt))
            sale.total_price = round(total, 2)
            db.session.commit()
            return jsonify({"id": sale.id, "total_price": sale.total_price}), 201
        except ValueError as e:
            db.session.rollback()
            return jsonify({"error": str(e)}), 409

    @app.route("/api/v1/sales")
    @jwt_required()
    def sales_history():
        sales = Sale.query.order_by(Sale.date.desc()).limit(30).all()
        return jsonify([{"id": s.id, "total_price": s.total_price,
                         "date": s.date.isoformat(), "cashier_id": s.cashier_id} for s in sales])

    @app.route("/api/v1/dashboard/summary")
    @admin_only
    def dashboard(user):
        today = datetime.utcnow().date()
        today_sales = Sale.query.filter(Sale.date >= datetime.combine(today, datetime.min.time())).all()
        low = Product.query.filter(Product.stock_quantity <= Product.low_stock_threshold).count()
        return jsonify({
            "sales_today": round(sum(s.total_price for s in today_sales), 2),
            "transactions_today": len(today_sales),
            "low_stock_count": low,
            "total_products": Product.query.count(),
        })

    @app.route("/api/v1/dashboard/low-stock")
    @jwt_required()
    def low_stock():
        rows = Product.query.filter(Product.stock_quantity <= Product.low_stock_threshold).all()
        return jsonify([prod_json(p) for p in rows])

    @app.route("/")
    def index():
        return send_from_directory(STATIC, "index.html")

    @app.route("/docs/manual")
    def manual():
        return send_from_directory(DOCS, "user-manual.html")

    @app.route("/docs/future-plan")
    def future_plan():
        return send_from_directory(BASE, "future-plan.html")

    @app.route("/docs/developer-guide")
    def developer_guide():
        return send_from_directory(DOCS, "developer-guide.html")

    with app.app_context():
        db.create_all()
        seed_database()
    return app
