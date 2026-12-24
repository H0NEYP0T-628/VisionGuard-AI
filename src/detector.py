from dataclasses import dataclass
from threading import Lock
from time import perf_counter

from .image_processor import annotate


@dataclass(frozen=True)
class Settings:
    confidence: float = .35
    iou: float = .45
    classes: tuple = ()
    labels: bool = True
    device: str = "cpu"

    def __post_init__(self):
        if not .1 <= self.confidence <= .95 or not 0 <= self.iou <= 1:
            raise ValueError("Confidence must be 0.10–0.95 and IoU 0–1.")


@dataclass
class Result:
    image: object
    rows: list
    ms: float


class Detector:
    def __init__(self, factory=None):
        if factory is None:
            from ultralytics import YOLO
            factory = YOLO
        self.model = factory("yolov8n.pt")
        self.lock = Lock()

    def detect(self, rgb, settings):
        # Ultralytics interprets numpy arrays as BGR.
        bgr = rgb[:, :, ::-1].copy()
        with self.lock:
            start = perf_counter()
            pred = self.model.predict(bgr, conf=settings.confidence, iou=settings.iou,
                                      classes=list(settings.classes) or None,
                                      device=settings.device, verbose=False)[0]
            boxes = pred.boxes.data.cpu().tolist()
            ms = (perf_counter() - start) * 1000
        rows = [dict(category=pred.names[int(cls)], confidence=float(score),
                     x1=int(x), y1=int(y), x2=int(r), y2=int(b))
                for x, y, r, b, score, cls in boxes]
        return Result(annotate(rgb, rows, settings.labels), rows, ms)
