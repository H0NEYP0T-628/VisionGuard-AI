from time import perf_counter


class Camera:
    def __init__(self, factory=None):
        if factory is None:
            import cv2
            factory = cv2.VideoCapture
        self.capture = factory(0)
        self.last = perf_counter()
        if not self.capture.isOpened():
            self.close()
            raise RuntimeError("Camera unavailable. Check Windows camera permissions and close other camera apps.")

    def frame(self):
        ok, frame = self.capture.read()
        if not ok or frame is None:
            self.close()
            raise RuntimeError("Camera disconnected. Check access and restart.")
        return frame[:, :, ::-1].copy()

    def fps(self):
        now = perf_counter()
        elapsed, self.last = now - self.last, now
        return 1 / max(elapsed, 1e-6)

    def close(self):
        if self.capture is not None:
            self.capture.release()
            self.capture = None

    def __del__(self):
        if getattr(self, "capture", None) is not None:
            self.close()
