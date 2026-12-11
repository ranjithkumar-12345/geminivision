import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
import streamlit as st
from app.config import ALLOWED_CLASSES, EXPORT_DIR, PREVIEW_DIR, RAW_DIR
from app.database import save_annotation_record
from app.gemini_client import run_gemini_annotation
from app.image_processor import get_image_dimensions, render_bounding_boxes
from app.schemas import to_coco_format

st.set_page_config(page_title="GeminiVision | AI Data Annotation", layout="wide")
st.title("GeminiVision – Intelligent Image Annotation & Labeling Platform")
st.caption("Automated SOP-driven pre-labeling, visual verification, and COCO JSON dataset export.")

uploaded = st.file_uploader("Upload a warehouse, parcel, or barcode image", type=["jpg", "jpeg", "png"])

if uploaded:
    raw_path = RAW_DIR / uploaded.name
    preview_path = PREVIEW_DIR / f"annotated_{uploaded.name}"

    with open(raw_path, "wb") as f:
        f.write(uploaded.getbuffer())

    if st.button("Run Gemini Auto-Annotation", type="primary"):
        with st.spinner("Running Gemini 3.5 Flash-Lite object detection..."):
            result = run_gemini_annotation(str(raw_path))
            if isinstance(result, dict):
                raw_list = result.get("objects", [])
            else:
                raw_list = [obj.model_dump() for obj in result.objects]
            st.session_state["ai_raw"] = raw_list
            st.session_state["edited_objects"] = raw_list

    if "edited_objects" in st.session_state:
        render_bounding_boxes(str(raw_path), st.session_state["edited_objects"], str(preview_path))
        col1, col2 = st.columns([1.1, 1])

        with col1:
            st.subheader("1. Visual Bounding-Box Verification")
            st.image(str(preview_path), width="stretch")
        with col2:
            st.subheader("2. Human-in-the-Loop Label Correction")
            edited_data = st.data_editor(
                st.session_state["edited_objects"],
                column_config={
                    "label": st.column_config.SelectboxColumn("Class Label", options=ALLOWED_CLASSES, required=True),
                    "confidence": st.column_config.NumberColumn("Confidence", min_value=0.0, max_value=1.0, format="%.2f"),
                },
                num_rows="dynamic",
                width=True,
            )

            if st.button("Save Verified Annotations & Generate COCO Export"):
                st.session_state["edited_objects"] = edited_data
                save_annotation_record(uploaded.name, st.session_state["ai_raw"], edited_data)

                w, h = get_image_dimensions(str(raw_path))
                coco_payload = to_coco_format(uploaded.name, w, h, edited_data)
                export_file = EXPORT_DIR / f"{Path(uploaded.name).stem}_coco.json"
                export_file.write_text(json.dumps(coco_payload, indent=2))

                st.success(f"Saved to SQLite database and exported COCO JSON ({len(edited_data)} objects).")
                st.download_button(
                    label="Download COCO JSON Dataset",
                    data=json.dumps(coco_payload, indent=2),
                    file_name=export_file.name,
                    mime="application/json",
                )