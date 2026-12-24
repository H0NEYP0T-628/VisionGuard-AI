from io import BytesIO

import numpy as np
import pytest
from PIL import Image

from src.image_processor import decode, png, annotate


@pytest.mark.parametrize("ext", ["JPG", "jpeg", "png"])
def test_image(ext):
    buf = BytesIO()
    Image.new("L", (25, 17)).save(buf, "PNG" if ext == "png" else "JPEG")
    rgb = decode("test." + ext, buf.getvalue())
    assert rgb.shape == (17, 25, 3)
    assert np.array_equal(rgb, decode("result.png", png(rgb)))
    assert np.array_equal(rgb, annotate(rgb, [], True))


@pytest.mark.parametrize("name,data", [("x.jpg", b""), ("x.png", b"bad"), ("x.bmp", b"bm")])
def test_invalid(name, data):
    with pytest.raises(ValueError):
        decode(name, data)


def test_truncated_and_disguised():
    data = png(np.zeros((100, 100, 3), dtype=np.uint8))
    with pytest.raises(ValueError):
        decode("x.png", data[:40])
    with pytest.raises(ValueError):
        decode("x.jpeg", data)
