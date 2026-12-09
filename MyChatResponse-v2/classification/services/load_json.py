from functools import lru_cache
import json
from pathlib import Path
from django.conf import settings

@lru_cache(maxsize=1)
def load_json_data():
    # Find the JSON file from the Django project root
    print("Loading JSON Data.....")
    # json_path = Path(settings.BASE_DIR) / "demo.json"
    json_path = Path(settings.BASE_DIR) / "all_tariff_data.json"
    # Open and read the JSON file
    if not json_path:
        raise FileNotFoundError(f"JSON file not found at: {json_path}")
    try:
        with open(json_path, "r", encoding="utf-8") as file:
            tariff_data = json.load(file)
        print("JSON data loaded successfully.....")
        return tariff_data
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON Format in {json_path}: {error}")