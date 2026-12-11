from typing import List
from pydantic import BaseModel, Field, field_validator
from app.config import ALLOWED_CLASSES


class DetectedObject(BaseModel):
    label: str = Field(..., description=f"One of: {', '.join(ALLOWED_CLASSES)}")
    description: str = Field(..., description="Short condition or visual note")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Estimated confidence 0.0-1.0")
    box_2d: List[int] = Field(..., min_length=4, max_length=4, description="[ymin, xmin, ymax, xmax] 0-1000")

    @field_validator("box_2d")
    @classmethod
    def validate_box_bounds(cls, v: List[int]) -> List[int]:
        ymin, xmin, ymax, xmax = v
        if not (0 <= ymin < ymax <= 1000 and 0 <= xmin < xmax <= 1000):
            raise ValueError(f"Invalid bounding box coordinates: {v}")
        return v


class ImageAnnotationResult(BaseModel):
    objects: List[DetectedObject]


def to_coco_format(image_name: str, width: int, height: int, objects: List[dict]) -> dict:
    """Converts normalized [ymin, xmin, ymax, xmax] boxes into standard COCO JSON format."""
    categories = [{"id": idx + 1, "name": name} for idx, name in enumerate(ALLOWED_CLASSES)]
    cat_map = {name: idx + 1 for idx, name in enumerate(ALLOWED_CLASSES)}

    annotations = []
    for idx, obj in enumerate(objects, start=1):
        ymin, xmin, ymax, xmax = obj["box_2d"]
        abs_x = round((xmin / 1000.0) * width, 2)
        abs_y = round((ymin / 1000.0) * height, 2)
        abs_w = round(((xmax - xmin) / 1000.0) * width, 2)
        abs_h = round(((ymax - ymin) / 1000.0) * height, 2)

        annotations.append({
            "id": idx,
            "image_id": 1,
            "category_id": cat_map.get(obj["label"], 1),
            "category_name": obj["label"],
            "bbox": [abs_x, abs_y, abs_w, abs_h],
            "area": round(abs_w * abs_h, 2),
            "description": obj.get("description", ""),
            "iscrowd": 0,
        })

    return {
        "images": [{"id": 1, "file_name": image_name, "width": width, "height": height}],
        "categories": categories,
        "annotations": annotations,
    }