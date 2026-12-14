from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select
from .database import get_db
from .models import Market, Product, ProductPrice
from .schemas import (
    MarketOut,
    ProductOut,
    ProductCreate,
    ProductUpdate,
)
from .seed import init_db
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="Lumina Global Traders API", version="0.1.0", lifespan=lifespan)
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok", "service": "lumina-api"}

@app.get("/api/v1/markets", response_model=list[MarketOut])
def markets(db: Session = Depends(get_db)):
    return db.scalars(select(Market).order_by(Market.code)).all()

def product_response(product: Product, market: Market, db: Session):
    price = db.scalar(select(ProductPrice).where(
        ProductPrice.product_id == product.id,
        ProductPrice.market_code == market.code
    ))

    if price is None:
        return None

    return ProductOut(
        id=product.id,
        name=product.name,
        description=product.description,
        category=product.category,
        origin_country=product.origin_country,
        image_url=product.image_url,
        price=float(price.amount),
        currency=market.currency,
        symbol=market.symbol,
        purchase_market=product.purchase_market,
        purchase_url=product.purchase_url
    )

@app.post("/api/v1/products", status_code=201)
def create_product(data: ProductCreate, db: Session = Depends(get_db)):
    # Check for duplicate market codes
    market_codes = [price.market_code for price in data.prices]

    if len(market_codes) != len(set(market_codes)):
        raise HTTPException(
            status_code=400,
            detail="Duplicate market codes are not allowed"
        )

    # Check that all requested markets exist
    markets = db.scalars(
        select(Market).where(Market.code.in_(market_codes))
    ).all()

    if len(markets) != len(market_codes):
        raise HTTPException(
            status_code=400,
            detail="One or more markets do not exist"
        )

    # Create the product
    product = Product(
        name=data.name,
        description=data.description,
        category=data.category,
        origin_country=data.origin_country,
        image_url=data.image_url,
        purchase_market=data.purchase_market,
        purchase_url=data.purchase_url,
    )

    db.add(product)
    db.flush()  # Generates the product ID without committing yet

    # Add prices for the selected markets
    for price in data.prices:
        db.add(
            ProductPrice(
                product_id=product.id,
                market_code=price.market_code,
                amount=price.amount,
            )
        )

    db.commit()

    return {
        "message": "Product created successfully",
        "product_id": product.id,
    }

@app.put("/api/v1/products/{product_id}")
def update_product(
    product_id: int,
    data: ProductUpdate,
    db: Session = Depends(get_db)
):
    product = db.get(Product, product_id)

    if not product or not product.active:
        raise HTTPException(status_code=404, detail="Product not found")

    # Update product information
    updates = data.model_dump(exclude_unset=True, exclude={"prices"})

    for field, value in updates.items():
        if value is None:
            raise HTTPException(
                status_code=400,
                detail=f"{field} cannot be null"
            )
        setattr(product, field, value)

    # Replace prices if provided
    if data.prices is not None:
        market_codes = [price.market_code for price in data.prices]

        if len(market_codes) != len(set(market_codes)):
            raise HTTPException(
                status_code=400,
                detail="Duplicate market codes are not allowed"
            )

        existing_markets = db.scalars(
            select(Market).where(Market.code.in_(market_codes))
        ).all()

        if len(existing_markets) != len(market_codes):
            raise HTTPException(
                status_code=400,
                detail="One or more markets do not exist"
            )

        db.query(ProductPrice).filter(
            ProductPrice.product_id == product_id
        ).delete()

        for price in data.prices:
            db.add(ProductPrice(
                product_id=product_id,
                market_code=price.market_code,
                amount=price.amount
            ))

    db.commit()

    return {
        "message": "Product updated successfully",
        "product_id": product_id
    }

@app.patch("/api/v1/products/{product_id}/deactivate")
def deactivate_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    product = db.get(Product, product_id)

    if not product or not product.active:
        raise HTTPException(
            status_code=404,
            detail="Product not found or already deactivated"
        )

    product.active = False
    db.commit()

    return {
        "message": "Product deactivated successfully",
        "product_id": product_id
    }

@app.get("/api/v1/products", response_model=list[ProductOut])
def products(market: str = Query("DE", pattern="^(DE|BD)$"), db: Session = Depends(get_db)):
    selected_market = db.get(Market, market)
    if not selected_market:
        raise HTTPException(status_code=404, detail="Market not found")
    items = db.scalars(select(Product).where(Product.active.is_(True)).order_by(Product.id)).all()
    return [result for item in items if (result := product_response(item, selected_market, db)) is not None]

@app.get("/api/v1/products/{product_id}", response_model=ProductOut)
def product_detail(product_id: int, market: str = Query("DE", pattern="^(DE|BD)$"), db: Session = Depends(get_db)):
    selected_market = db.get(Market, market)
    product = db.get(Product, product_id)
    if not selected_market or not product or not product.active:
        raise HTTPException(status_code=404, detail="Product or market not found")
    result = product_response(product, selected_market, db)
    if result is None:
        raise HTTPException(status_code=404, detail="Product is not available in this market")
    return result
