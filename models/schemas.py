import re
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional
from datetime import datetime

class RealEstateProperty(BaseModel):
    title: str = Field(..., description="Title of the property")
    price: int = Field(..., description="Price in pounds")
    area_sqm: Optional[float] = Field(None, description="Area in square meters")
    price_per_sqm: Optional[float] = Field(None, description="Price per square meter")
    latitude: Optional[float] = Field(None, description="Latitude")
    longitude: Optional[float] = Field(None, description="Longitude")
    url: str = Field(..., description="URL of the property listing")
    added_on: str = Field("Unknown", description="Date of listing")

    @field_validator("added_on", mode="before")
    @classmethod
    def format_date(cls, v):
        if not v or v == "Unknown":
            return "Unknown"
        v = str(v).strip()
                        
        if len(v) == 8 and v.isdigit():         # ( YYYYMMDD from Rightmove)
            try:
                # Reverse to YYYY-MM-DD
                return datetime.strptime(v, "%Y%m%d").strftime("%Y-%m-%d")
            except ValueError:
                return v
        return v

    @field_validator("price", mode="before")
    @classmethod
    def clean_price(cls, v):
        if isinstance(v, str):
            # Cut non-digit characters (like "£", ",", "pcm", etc.) and convert to int
            cleaned = re.sub(r'[^\d]', '', v)
            return int(cleaned) if cleaned else 0
        return v

    @model_validator(mode='after')
    def calculate_sqm_price(self):
        # Automatic calculation of price per square meter
        if self.price and self.area_sqm and self.area_sqm > 0:
            self.price_per_sqm = round(self.price / self.area_sqm, 2)
        return self