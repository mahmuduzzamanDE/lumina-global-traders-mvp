from sqlalchemy import select
from .database import Base, engine, SessionLocal
from .models import Market, Product, ProductPrice

SAMPLE_PRODUCTS = [
    dict(id=1, name="Jute Everyday Tote", description="A versatile reusable tote made with natural jute fibres.", category="Bags & Accessories", origin_country="BD", image_url="https://images.unsplash.com/photo-1590879377892-6d3b6d6a5a58?w=900"),
    dict(id=2, name="Woven Table Runner", description="A simple woven textile accent for your dining table.", category="Home & Living", origin_country="BD", image_url="https://images.unsplash.com/photo-1600214088544-3c7c5c6c1a8b?w=900"),
    dict(id=4, name="Ceramic Desk Cup", description="A minimal ceramic holder for pens and small desk essentials.", category="Home & Living", origin_country="DE", image_url="https://images.unsplash.com/photo-1578749556568-bc2c40e68b61?w=900"),
    dict(id=3,name="NIVEA Pflegeseife Creme Soft 250ml",description="A gentle liquid hand soap enriched with almond oil. Suitable for all skin types.",category="Personal Care",origin_country="DE",image_url="https://cdn.shop-apotheke.com/images/D11/325/484/D11325484-p1.jpg"),
]
PRICES = {
    1: {"DE": 18.90, "BD": 650.00},
    2: {"DE": 24.00, "BD": 850.00},
    4: {"DE": 14.90, "BD": 700.00},
    3: {"BD": 400.00},
}

def init_db():
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if not db.scalar(select(Market.code).limit(1)):
            db.add_all([
                Market(code="DE", name="Germany", currency="EUR", symbol="€"),
                Market(code="BD", name="Bangladesh", currency="BDT", symbol="৳"),
            ])
        
        for item in SAMPLE_PRODUCTS:
            product = db.get(Product, item["id"])

            if product is None:
                product = Product(**item)
                db.add(product)
            else:
                for key, value in item.items():
                    setattr(product, key, value)

            existing_prices = db.scalars(
                select(ProductPrice).where(
                    ProductPrice.product_id == item["id"]
                )
            ).all()

            for old_price in existing_prices:
                db.delete(old_price)

            for market, amount in PRICES[item["id"]].items():
                db.add(
                    ProductPrice(
                        product_id=item["id"],
                        market_code=market,
                        amount=amount
                    )
                )
        db.commit()
