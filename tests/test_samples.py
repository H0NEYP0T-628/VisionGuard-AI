from pathlib import Path

import pytest

from src.detector import Detector, Settings
from src.image_processor import decode
from src.video_processor import process

SAMPLES = Path(__file__).resolve().parents[1] / "samples"


@pytest.fixture(scope="module")
def model():
    return Detector()


@pytest.mark.parametrize("name,expected", [
    ("people", "person"), ("office", "laptop"), ("animals", "dog"),
    ("vehicles", "car"), ("home", "couch"),
])
def test_photo(model, name, expected):
    photo = SAMPLES / f"{name}.jpg"
    rgb = decode(photo.name, photo.read_bytes())
    result = model.detect(rgb, Settings())
    assert (result.image != rgb).any()
    assert expected in {row["category"] for row in result.rows}
    for row in result.rows:
        assert .35 <= row["confidence"] <= 1
        assert 0 <= row["x1"] < row["x2"] <= rgb.shape[1]
        assert 0 <= row["y1"] < row["y2"] <= rgb.shape[0]


def test_demo_video(model):
    clip = SAMPLES / "demo.mp4"
    data, last, frames, hits = process(
        clip.name, clip.read_bytes(), lambda rgb: model.detect(rgb, Settings()),
        lambda n, total: None)
    assert data[4:8] == b"ftyp"
    assert frames == 25 and hits > len(last.rows) > 0
