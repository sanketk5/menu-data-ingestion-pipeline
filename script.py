from __future__ import annotations
import os
import json
import logging
import glob
from typing import Dict, Any, List
from datetime import datetime

import google.generativeai as genai
import pandas as pd
from dotenv import load_dotenv
from jsonschema import validate, ValidationError
from openpyxl import load_workbook
from PIL import Image
from tenacity import retry, stop_after_attempt, wait_exponential

# =====================
# CONFIG & SETUP
# =====================
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model_name = os.getenv("model", "gemini-2.0-flash")
model = genai.GenerativeModel(model_name)

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger(__name__)

# =====================
# EXTRACTION LOGIC
# =====================


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def extract_menu_data(image_path: str) -> Dict[str, Any]:
    """Extracts structured menu data from an image using Gemini."""
    image = Image.open(image_path)
    prompt = """Extract the menu from this image into a JSON object matching this schema: 
    {"categories": [{"name": str, "items": [{"name": str, "price": int, "description": str, "addons": []}]}]}
    Return ONLY pure JSON. If unreadable, return {"error": "IMAGE_UNREADABLE"}."""

    response = model.generate_content([prompt, image])
    text = response.text.replace("```json", "").replace("```", "").strip()

    try:
        data = json.loads(text)
        if data.get("error"):
            raise ValueError(data["error"])
        return data
    except Exception as e:
        raise ValueError(f"LLM parsing failed: {e}")


# =====================
# TRANSFORMATION
# =====================


def transform_data(extracted: Dict, ref: Dict) -> pd.DataFrame:
    """Maps extracted LLM data to the required Excel schema."""
    restaurant = ref["restaurants"][0]
    restaurant_name = restaurant["details"]["restaurantname"]
    area = ref["areas"][0]
    category_lookup = {c["categoryname"].lower(): c for c in ref["categories"]}

    rows = []
    for category in extracted["categories"]:
        cat_id = category_lookup.get(category["name"].lower(), {}).get("categoryid", "")
        for rank, item in enumerate(category["items"], 1):
            rows.append(
                {
                    "restaurant_name": restaurant_name,
                    "area_id": area["areaid"],
                    "area_display_name": area["displayname"],
                    "category_id": cat_id,
                    "category_name": category["name"],
                    "item_name": item["name"],
                    "item_description": item.get("description", ""),
                    "price": item["price"],
                    "rank": rank,
                    "instock": "2",
                    "addon": json.dumps(item.get("addons", [])),
                }
            )
    return pd.DataFrame(rows)


# =====================
# PIPELINE
# =====================


def run_pipeline(input_folder: str, template_path: str):
    all_data = []
    files = glob.glob(os.path.join(input_folder, "*.jpg")) + glob.glob(
        os.path.join(input_folder, "*.png")
    )

    for file in files:
        try:
            logger.info(f"Processing: {file}")
            extracted = extract_menu_data(file)
            ref = json.load(open("data_reference.json"))
            df = transform_data(extracted, ref)
            all_data.append(df)
        except Exception as e:
            logger.error(f"Failed to process {file}: {e}")

    if all_data:
        final_df = pd.concat(all_data, ignore_index=True)
        # Append to Excel template
        wb = load_workbook(template_path)
        ws = wb.active
        for _, row in final_df.iterrows():
            ws.append(list(row))

        output_name = f"final_output_{datetime.now():%Y%m%d}.xlsx"
        wb.save(output_name)
        logger.info(f"Successfully saved {output_name}")


if __name__ == "__main__":
    run_pipeline(input_folder=".", template_path="Python Dev Task Sample.xlsx")
