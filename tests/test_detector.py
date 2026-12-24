from unittest.mock import Mock

import numpy as np
import pytest

from src.detector import Detector, Settings


@pytest.mark.parametrize("value", [.09, .96, float("nan")])
def test_threshold(value):
    with pytest.raises(ValueError):
        Settings(confidence=value)


def test_iou():
    with pytest.raises(ValueError):
        Settings(iou=1.1)


def test_detection():
    factory = Mock()
    model = Detector(factory)
    factory.assert_called_once_with("yolov8n.pt")
    pred = Mock(names={0: "person"})
    pred.boxes.data.cpu.return_value.tolist.return_value = [[3, 30, 80, 90, .89, 0]]
    factory.return_value.predict.return_value = [pred]
    image = np.zeros((100, 100, 3), dtype=np.uint8)
    image[0, 0] = [255, 0, 0]
    result = model.detect(image, Settings(.7, .6, (0,)))
    args, kwargs = factory.return_value.predict.call_args
    assert args[0][0, 0].tolist() == [0, 0, 255]
    assert kwargs == dict(conf=.7, iou=.6, classes=[0], device="cpu", verbose=False)
    assert result.rows == [dict(category="person", confidence=.89, x1=3, y1=30, x2=80, y2=90)]
    assert result.ms >= 0
    assert result.image[90, 80].tolist() == [40, 230, 255]
    assert not image[90, 80].any()


def test_real_yolo():
    ultra = pytest.importorskip("ultralytics")
    from pathlib import Path
    from src.image_processor import decode
    path = Path(ultra.__file__).parent / "assets" / "bus.jpg"
    result = Detector().detect(decode(path.name, path.read_bytes()), Settings())
    assert "bus" in {row["category"] for row in result.rows}
    assert all(.35 <= row["confidence"] <= 1 for row in result.rows)
