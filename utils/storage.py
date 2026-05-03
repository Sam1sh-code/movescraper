import csv
from pathlib import Path
from typing import List
from models.schemas import RealEstateProperty
import json
from loguru import logger


def save_to_json(data: List[RealEstateProperty], filename: str = "data/rightmove_results.json"):
    """Saves a list of RealEstateProperty objects to a JSON file."""
    Path("data").mkdir(parents=True, exist_ok=True) # Ensure the data folder exists
    
    try:
        data_dicts = [item.model_dump() for item in data]
        
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data_dicts, f, ensure_ascii=False, indent=4)
        logger.success(f"Data successfully saved to {filename}")
    except Exception as e:
        logger.error(f"Error occurred while saving to JSON: {e}")


def save_to_csv(data: List[RealEstateProperty], filename: str = "data/rightmove_results.csv"):
    """Saves a list of RealEstateProperty objects to a CSV file."""
    Path("data").mkdir(parents=True, exist_ok=True)
    
    if not data:
        logger.warning("No data to save to CSV.")
        return

    try:
        headers = list(data[0].model_dump().keys())
        
        # Utf-8
        with open(filename, "w", encoding="utf-8-sig", newline='') as f:
            writer = csv.DictWriter(f, fieldnames=headers, delimiter=';')
            writer.writeheader()
            
            for item in data:
                writer.writerow(item.model_dump())
                
        logger.success(f"Data successfully saved to {filename} (Records: {len(data)})")
    except Exception as e:
        logger.error(f"Error occurred while saving to CSV: {e}")