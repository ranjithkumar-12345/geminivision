import pytest
from app.schemas import DetectedObject, to_coco_format


def test_valid_detected_object():
    obj = DetectedObject(label="intact_box", description="Clean cardboard box", confidence=0.95, box_2d=[100, 200, 500, 600])
    assert obj.label == "intact_box"


def test_invalid_box_coordinates_raise_error():
    with pytest.raises(ValueError):
        DetectedObject(label="damaged_box", description="Bad coords", confidence=0.8, box_2d=[500, 200, 100, 600])


def test_coco_conversion_math():
    sample = [{"label": "barcode", "description": "Side label", "confidence": 0.9, "box_2d": [100, 200, 300, 500]}]
    coco = to_coco_format("test.jpg", width=1000, height=2000, objects=sample)
    bbox = coco["annotations"][0]["bbox"]
    assert bbox == [200.0, 200.0, 300.0, 400.0]