import time
from google import genai
from google.genai import types
from google.genai.errors import APIError
from PIL import Image
from app.config import GEMINI_API_KEY, MODEL_NAME, SOP_SYSTEM_PROMPT
from app.schemas import ImageAnnotationResult

FALLBACK_MODELS = [MODEL_NAME, "gemini-3.5-flash", "gemini-2.5-flash-lite"]


def run_gemini_annotation(image_path: str) -> ImageAnnotationResult:
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it to your .env file.")

    client = genai.Client(api_key=GEMINI_API_KEY)
    last_error = None

    with Image.open(image_path) as img:
        for model in dict.fromkeys(FALLBACK_MODELS):
            for attempt in range(2):
                try:
                    response = client.models.generate_content(
                        model=model,
                        contents=[img, "Annotate all target warehouse objects in this image following the SOP."],
                        config=types.GenerateContentConfig(
                            system_instruction=SOP_SYSTEM_PROMPT,
                            response_mime_type="application/json",
                            response_schema=ImageAnnotationResult,
                            temperature=0.1,
                        ),
                    )
                    return ImageAnnotationResult.model_validate_json(response.text)
                except APIError as e:
                    last_error = e
                    if e.code in (429, 503):
                        time.sleep(2)
                        continue
                    break

    raise RuntimeError(f"Gemini annotation failed across fallback models: {last_error}")