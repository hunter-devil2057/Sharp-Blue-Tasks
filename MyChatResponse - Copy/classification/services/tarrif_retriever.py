import json
from pathlib import Path
from django.conf import settings


def load_tariff_data():
    # Find the JSON file from the Django project root
    json_path = Path(settings.BASE_DIR) / "all_tariff_data.json"

    # Open and read the JSON file
    with open(json_path, "r", encoding="utf-8") as file:
        tariff_data = json.load(file)

    return tariff_data
