from contextlib import contextmanager
from math import isfinite
from pathlib import Path
from subprocess import PIPE, DEVNULL, Popen
from tempfile import TemporaryDirectory


def validate(name, data):
    ext = Path(name).suffix.lower()
    if ext == ".mp4" and data[4:8] == b"ftyp":
        return ext
    if ext == ".avi" and data[:4] == b"RIFF" and data[8:12] == b"AVI ":
        return ext
    raise ValueError("Select a valid MP4 or AVI file.")


@contextmanager
def capture(path, factory):
    cap = factory(str(path))
    try:
        if not cap.isOpened():
            raise ValueError("Cannot open video. Re-export as H.264 MP4.")
        yield cap
    finally:
        cap.release()


@contextmanager
def encoder(path, width, height, fps, executable):
    cmd = [executable, "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{width}x{height}", "-r", str(fps), "-i", "-", "-an",
           "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-c:v", "libx264",
           "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
    with Popen(cmd, stdin=PIPE, stdout=DEVNULL) as proc:
        try:
            yield proc.stdin
        finally:
            try:
                proc.stdin.close()
            finally:
                if proc.wait() != 0:
                    raise RuntimeError("H.264 encoding failed. Check FFmpeg and free disk space.")


def process(name, data, detect, progress):
    ext = validate(name, data)
    import cv2
    from imageio_ffmpeg import get_ffmpeg_exe

    with TemporaryDirectory() as tmp:
        source, target = Path(tmp) / ("input" + ext), Path(tmp) / "result.mp4"
        source.write_bytes(data)
        frames = hits = 0
        with capture(source, cv2.VideoCapture) as cap:
            fps = cap.get(cv2.CAP_PROP_FPS)
            total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            if not isfinite(fps) or not 0 < fps <= 240:
                raise ValueError("Invalid frame rate. Use a constant-rate video up to 240 FPS.")
            ok, frame = cap.read()
            if not ok:
                raise ValueError("No readable frames.")
            h, w = frame.shape[:2]
            with encoder(target, w, h, fps, get_ffmpeg_exe()) as stream:
                while ok:
                    if frame.shape[:2] != (h, w):
                        raise ValueError("Video resolution changed during decoding.")
                    last = detect(frame[:, :, ::-1].copy())
                    stream.write(last.image.tobytes())
                    frames += 1
                    hits += len(last.rows)
                    if frames == 1 or frames % 5 == 0:
                        progress(frames, total)
                    ok, frame = cap.read()
            if total > 0 and frames < total:
                raise ValueError(f"Video ended early at frame {frames} of {total}. Try re-exporting.")
        with capture(target, cv2.VideoCapture) as check:
            for _ in range(frames):
                if not check.read()[0]:
                    raise ValueError("Output verification failed. Try a shorter clip.")
        progress(frames, frames)
        return target.read_bytes(), last, frames, hits
