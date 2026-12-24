# Verification report

Local Windows session, 24 December 2026. The Store Python 3.12 launcher was inaccessible. A fresh Python 3.12 download was blocked. The virtual environment used Python 3.11.18 with locally cached Pytest 9.0.3, NumPy 2.4.4 and Pillow 12.2.0. System FFmpeg was available. These versions differ from the proposed requirements.

| Check | Observed result |
| --- | --- |
| python -m compileall app.py src tests | Passed, tools also compiled |
| python -m pytest tests/ -v | 27 collected, 24 passed, 3 skipped, 0 failed, 0 errors |
| Analytics | 3 passed including known counts, mean, empty results and CSV |
| Detector | 5 passed including threshold boundaries, invalid IoU and mock prediction with box pixels. Real model skipped |
| Images | 7 passed including JPEG, PNG, grayscale conversion, invalid data, truncation and mismatched extension |
| Video and webcam | 9 passed including signatures, release on failure, disconnected and missing cameras, H.264 encode and decode. OpenCV round trip skipped |
| Streamlit AppTest | Skipped because Streamlit was absent |
| Server launch and HTTP | Failed. No module named streamlit. Localhost port 8501 did not respond |
| Playwright | Browser script stopped at missing Ultralytics import. No browser results or screenshots |
| GitHub Actions | Workflow written, no remote execution |

## Failures and repairs

- pip install encountered WinError 10013 connecting to PyPI, including on retry. Escalated installation was rejected by sandbox policy. No SSL settings were changed. Cached distributions were copied to the isolated environment. pip check initially flagged packaging. Restoring its cached metadata resolved that check for the installed subset only.
- Initial Pytest run had 23 passes, two skips and two temporary-directory setup errors. Setting TEMP and TMP to the workspace .cache directory resolved both errors. FFmpeg decoded all five frames of a synthetic 64 by 48 clip. This exercises the encoder independently of OpenCV.
- Review found a double-escaped PNG signature in the browser test and a potential stale widget reset. Both were corrected and the available tests rerun. The UI changes remain unverified.
- Root Git initialization worked but index.lock creation was denied. A separate local repository captured the source history. GitHub CLI was unavailable.

## Outstanding checks

Install requirements and run verify.bat. The real integration test expects a bus in the Ultralytics package's assets/bus.jpg. It requires yolov8n.pt or a successful first download. No real inference or accuracy measurement was obtained. OpenCV processing, full dependency compatibility, dashboard rendering, downloads, CUDA and physical camera behavior remain unverified. The Windows CI workflow includes a Chromium check. Manually test Start, Stop and camera reuse, then try an AVI and an MP4 on the presentation laptop.
