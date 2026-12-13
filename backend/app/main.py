from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select
from .database import get_db
from .models import Market, Product, ProductPrice
from .schemas import MarketOut, ProductOut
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
        id=product.id, name=product.name, description=product.description,
        category=product.category, origin_country=product.origin_country,
        image_url=product.image_url, price=float(price.amount),
        currency=market.currency, symbol=market.symbol
    )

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
