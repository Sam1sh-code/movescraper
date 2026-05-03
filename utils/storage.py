import csv
from pathlib import Path
from typing import List
from models.schemas import RealEstateProperty
import json
from loguru import logger


def save_to_json(data: List[RealEstateProperty], filename: str = "data/rightmove_results.json"):
    """Сохраняет список объектов Rightmove в JSON-файл."""
    Path("data").mkdir(parents=True, exist_ok=True) # Убедимся, что папка data существует
    
    try:
        # Преобразуем каждую Pydantic-модель в словарь
        data_dicts = [item.model_dump() for item in data]
        
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data_dicts, f, ensure_ascii=False, indent=4)
        logger.success(f"Данные успешно сохранены в {filename}")
    except Exception as e:
        logger.error(f"Ошибка при сохранении в JSON: {e}")


def save_to_csv(data: List[RealEstateProperty], filename: str = "data/rightmove_results.csv"):
    """Сохраняет список объектов недвижимости в CSV-файл."""
    Path("data").mkdir(parents=True, exist_ok=True)
    
    if not data:
        logger.warning("Нет данных для сохранения в CSV.")
        return

    try:
        # Получаем ключи (заголовки столбцов) из первой модели
        headers = list(data[0].model_dump().keys())
        
        # Открываем файл с utf-8-sig, чтобы Excel правильно читал кириллицу (если она будет)
        with open(filename, "w", encoding="utf-8-sig", newline='') as f:
            writer = csv.DictWriter(f, fieldnames=headers, delimiter=';')
            writer.writeheader()
            
            for item in data:
                # model_dump() выгружает проверенные данные
                writer.writerow(item.model_dump())
                
        logger.success(f"Данные успешно сохранены в {filename} (Записей: {len(data)})")
    except Exception as e:
        logger.error(f"Ошибка при сохранении в CSV: {e}")