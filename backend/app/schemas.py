from pydantic import BaseModel, ConfigDict, Field

class MarketOut(BaseModel):
    code: str
    name: str
    currency: str
    symbol: str
    model_config = ConfigDict(from_attributes=True)

class ProductOut(BaseModel):
    id: int
    name: str
    description: str
    category: str
    origin_country: str
    image_url: str
    price: float
    currency: str
    symbol: str
    purchase_market: str | None = Field(default=None, max_length=80)
    purchase_url: str | None = Field(default=None, max_length=1000)

class ProductPriceCreate(BaseModel):
    market_code: str = Field(pattern="^(DE|BD)$")
    amount: float = Field(gt=0)


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    description: str = Field(max_length=1000)
    category: str = Field(max_length=80)
    origin_country: str = Field(pattern="^[A-Z]{2}$")
    image_url: str = Field(max_length=500)
    prices: list[ProductPriceCreate] = Field(min_length=1)
    purchase_market: str | None = Field(default=None, max_length=80)
    purchase_url: str | None = Field(default=None, max_length=1000)

class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=160)
    description: str | None = Field(default=None, max_length=1000)
    category: str | None = Field(default=None, max_length=80)
    origin_country: str | None = Field(default=None, pattern="^[A-Z]{2}$")
    image_url: str | None = Field(default=None, max_length=500)
    prices: list[ProductPriceCreate] | None = None
    purchase_market: str | None = Field(default=None, max_length=80)
    purchase_url: str | None = Field(default=None, max_length=1000)