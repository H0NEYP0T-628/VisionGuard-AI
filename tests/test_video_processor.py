import shutil
from subprocess import check_output
from unittest.mock import Mock

import numpy as np
import pytest

from src.detector import Result
from src.video_processor import capture, encoder, process, validate
from src.webcam import Camera


@pytest.mark.parametrize("name,data", [("a.mov", b"1234ftyp"), ("a.mp4", b""), ("a.avi", b"RIFF")])
def test_invalid(name, data):
    with pytest.raises(ValueError):
        validate(name, data)


def test_signatures():
    assert validate("a.AVI", b"RIFF0000AVI ") == ".avi"
    assert validate("a.mp4", b"1234ftyp") == ".mp4"


@pytest.mark.parametrize("opened", [True, False])
def test_cleanup(opened):
    cap = Mock()
    cap.isOpened.return_value = opened
    with pytest.raises(ValueError):
        with capture("file", lambda _: cap):
            raise ValueError("simulated inference failure")
    cap.release.assert_called_once()


def test_missing_camera():
    cap = Mock()
    cap.isOpened.return_value = False
    with pytest.raises(RuntimeError):
        Camera(lambda _: cap)
    cap.release.assert_called_once()


def test_stop_and_disconnect():
    cap = Mock()
    cap.read.side_effect = [(True, np.zeros((16, 16, 3))), (False, None)]
    camera = Camera(lambda _: cap)
    assert camera.frame().shape == (16, 16, 3)
    assert camera.fps() > 0
    with pytest.raises(RuntimeError):
        camera.frame()
    camera.close()
    cap.release.assert_called_once()


def make_clip(path, exe):
    with encoder(path, 64, 48, 5, exe) as stream:
        for i in range(5):
            stream.write(bytes([i * 40]) * (64 * 48 * 3))


def test_h264(tmp_path):
    exe = shutil.which("ffmpeg")
    if not exe:
        exe = pytest.importorskip("imageio_ffmpeg").get_ffmpeg_exe()
    path = tmp_path / "example.mp4"
    make_clip(path, exe)
    decoded = check_output([exe, "-v", "error", "-i", str(path), "-pix_fmt", "rgb24",
                            "-f", "rawvideo", "-"])
    assert len(decoded) == 64 * 48 * 3 * 5
    assert decoded[-1] > 140 and decoded[0] < 5


def test_opencv_roundtrip(tmp_path):
    pytest.importorskip("cv2")
    ff = pytest.importorskip("imageio_ffmpeg")
    path = tmp_path / "input.mp4"
    make_clip(path, ff.get_ffmpeg_exe())
    progress = Mock()
    output, last, frames, hits = process(path.name, path.read_bytes(),
                                        lambda rgb: Result(rgb, [{}], 0), progress)
    assert output[4:8] == b"ftyp"
    assert frames == hits == 5 and len(last.rows) == 1
    progress.assert_called_with(5, 5)
