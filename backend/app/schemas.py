from pydantic import BaseModel, ConfigDict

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
