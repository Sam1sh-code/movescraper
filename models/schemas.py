import re
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional

class RealEstateProperty(BaseModel):
    title: str = Field(..., description="Заголовок объявления")
    price: int = Field(..., description="Цена в фунтах")
    area_sqm: Optional[float] = Field(None, description="Площадь в кв. метрах")
    price_per_sqm: Optional[float] = Field(None, description="Цена за квадратный метр")
    latitude: Optional[float] = Field(None, description="Широта")
    longitude: Optional[float] = Field(None, description="Долгота")
    url: str = Field(..., description="Ссылка на объявление")
    added_on: str = Field("Неизвестно", description="Дата публикации")

    @field_validator("price", mode="before")
    @classmethod
    def clean_price(cls, v):
        if isinstance(v, str):
            # Вырезаем все знаки фунта, запятые и текст
            cleaned = re.sub(r'[^\d]', '', v)
            return int(cleaned) if cleaned else 0
        return v

    @model_validator(mode='after')
    def calculate_sqm_price(self):
        # Автоматический расчет цены за квадратный метр
        if self.price and self.area_sqm and self.area_sqm > 0:
            self.price_per_sqm = round(self.price / self.area_sqm, 2)
        return self