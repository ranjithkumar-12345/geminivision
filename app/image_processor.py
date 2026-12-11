from typing import List, Tuple
from PIL import Image, ImageDraw

COLOR_MAP = {
    "intact_box": "#00FF00",
    "damaged_box": "#FF3333",
    "barcode": "#00BFFF",
    "shipping_label": "#FFD700",
}


def get_image_dimensions(image_path: str) -> Tuple[int, int]:
    with Image.open(image_path) as img:
        return img.size


def render_bounding_boxes(image_path: str, objects: List[dict], output_path: str) -> None:
    with Image.open(image_path).convert("RGB") as img:
        draw = ImageDraw.Draw(img)
        w, h = img.size

        for obj in objects:
            ymin, xmin, ymax, xmax = obj["box_2d"]
            coords = [
                (xmin / 1000.0) * w,
                (ymin / 1000.0) * h,
                (xmax / 1000.0) * w,
                (ymax / 1000.0) * h,
            ]
            label = obj.get("label", "unknown")
            conf = obj.get("confidence", 0.0)
            color = COLOR_MAP.get(label, "#FFFFFF")

            draw.rectangle(coords, outline=color, width=4)
            text_y = max(0, coords[1] - 18)
            draw.text((coords[0] + 4, text_y), f"{label} ({conf:.2f})", fill=color)

        img.save(output_path)