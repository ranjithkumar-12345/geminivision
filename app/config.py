import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
MODEL_NAME = "gemini-3.5-flash-lite"
RAW_DIR = BASE_DIR / "data" / "raw_images"
PREVIEW_DIR = BASE_DIR / "data" / "annotated_previews"
EXPORT_DIR = BASE_DIR / "data" / "exports"
DB_PATH = BASE_DIR / "geminivision.db"

for folder in (RAW_DIR, PREVIEW_DIR, EXPORT_DIR):
    folder.mkdir(parents=True, exist_ok=True)

ALLOWED_CLASSES = ["intact_box", "damaged_box", "barcode", "shipping_label"]

SOP_SYSTEM_PROMPT = """
You are an Amazon GO-AI warehouse computer-vision data annotator.
Follow these Standard Operating Procedure (SOP) rules strictly:
1. Detect all visible shipping boxes, barcodes, and shipping labels.
2. Classify undamaged parcels as 'intact_box'.
3. Classify crushed, torn, wet, or open parcels as 'damaged_box'.
4. Classify 1D/2D barcodes as 'barcode' and address stickers as 'shipping_label'.
5. Return tight bounding boxes in [ymin, xmin, ymax, xmax] format scaled 0 to 1000.
"""