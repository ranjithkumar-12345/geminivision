# GeminiVision – AI Image Annotation & Labeling Platform

Automated computer-vision pre-labeling, human-in-the-loop (HITL) verification, and COCO JSON dataset export pipeline built for warehouse and logistics quality assurance workflows.

---

## End-to-End System Architecture

```text
┌───────────────────────────┐
│   Streamlit Frontend UI   │  (Upload image, inspect overlay, edit labels)
└─────────────┬─────────────┘
              │
              ▼
┌───────────────────────────┐
│   Gemini 3.5 Flash-Lite   │  (SOP system prompt + Pydantic JSON schema
│  + Automatic Fallback     │   with 429/503 retry resilience)
└─────────────┬─────────────┘
              │  Normalized [ymin, xmin, ymax, xmax] (0–1000)
              ▼
┌───────────────────────────┐
│  Pydantic Schema & Math   │  (Validates bounds, converts to COCO pixel
│   (app/schemas.py)        │   [x_min, y_min, width, height])
└─────────────┬─────────────┘
              │
              ▼
┌───────────────────────────┐
│ Pillow Visual Renderer    │  (Draws color-coded bounding boxes & labels
│ (app/image_processor.py)  │   to data/annotated_previews/)
└─────────────┬─────────────┘
              │
              ▼
┌───────────────────────────┐
│  Human-in-the-Loop (HITL) │  (Interactive table editor for correcting
│   QA Verification Table   │   misclassified labels & confidence scores)
└───────┬───────────┬───────┘
        │           │
        ▼           ▼
┌──────────────┐  ┌──────────────────────────┐
│  SQLite DB   │  │   COCO JSON Export       │
│  Audit Log   │  │ (data/exports/*_coco.json)│
└──────────────┘  └──────────────────────────┘
```

---

## SOP Labeling Taxonomy

| Class ID | Label | Visual Color | Annotation Rule |
| :--- | :--- | :--- | :--- |
| `1` | `intact_box` | Green (`#00FF00`) | Sealed cardboard carton or shipping parcel with no visible structural damage. |
| `2` | `damaged_box` | Red (`#FF3333`) | Parcel showing crushed corners, torn cardboard, open flaps, or puncture damage. |
| `3` | `barcode` | Blue (`#00BFFF`) | 1D/2D scannable barcode stickers printed on packages or pallets. |
| `4` | `shipping_label` | Yellow (`#FFD700`) | Waybill, address block, or logistics routing sticker attached to a box. |

---

## Repository Structure

```text
geminivision/
├── app/
│   ├── __init__.py
│   ├── config.py              # Environment loading, model settings & SOP prompt
│   ├── schemas.py             # Pydantic validation & normalized-to-COCO coordinate math
│   ├── gemini_client.py       # Google GenAI structured output client with 503 fallback
│   ├── image_processor.py     # Pillow bounding-box rendering (OpenCV-free)
│   └── database.py            # SQLite persistence for raw vs. human-verified audits
├── frontend/
│   └── streamlit_app.py       # Interactive HITL verification & COCO export dashboard
├── tests/
│   └── test_schemas.py        # Unit tests for coordinate validation & COCO conversion
├── data/
│   ├── raw_images/            # Uploaded source images
│   ├── annotated_previews/    # Rendered bounding-box verification overlays
│   └── exports/               # Verified COCO JSON dataset exports
├── .env                       # Local API key (excluded from Git)
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Sample COCO JSON Output Format

Each verified batch exports a standard COCO-compatible JSON file (`data/exports/<image>_coco.json`) ready for downstream quality auditing or model training:

```json
{
  "images": [
    {
      "id": 1,
      "file_name": "warehouse_boxes.png",
      "width": 1920,
      "height": 1080
    }
  ],
  "categories": [
    {"id": 1, "name": "intact_box"},
    {"id": 2, "name": "damaged_box"},
    {"id": 3, "name": "barcode"},
    {"id": 4, "name": "shipping_label"}
  ],
  "annotations": [
    {
      "id": 1,
      "image_id": 1,
      "category_id": 1,
      "bbox": [412.5, 218.0, 340.2, 295.4],
      "area": 100495.08,
      "iscrowd": 0,
      "confidence": 0.96
    }
  ]
}
```

---

## Local Setup & Execution

1. **Clone the repository and activate a virtual environment:**
   ```bash
   git clone [https://github.com/ranjithkumr-12345/geminivision.git](https://github.com/ranjithkumr-12345/geminivision.git)
   cd geminivision
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Create a `.env` file in the root folder:
   ```text
   GEMINI_API_KEY="your_google_ai_studio_key"
   ```

4. **Run unit tests and launch the web application:**
   ```bash
   python -m pytest -v
   streamlit run frontend/streamlit_app.py
   ```