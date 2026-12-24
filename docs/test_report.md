# Verification report

Windows · 24 December 2026 · Python 3.11.18 · YOLOv8n CPU

## Investigation

The original 27 tests passed even though the user-facing dashboard failed. The original startup test exercised navigation without rendering prediction rows. A separate call to dashboard with real bus.jpg predictions reproduced the error. The relevant traceback from the original checkout was:

~~~text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "app.py", line 100, in dashboard
    st.dataframe(pd.DataFrame(result.rows, columns=FIELDS), hide_index=True, use_container_width=True,
  File "streamlit/runtime/metrics_util.py", line 443, in wrapped_func
    result = non_optional_func(*args, **kwargs)
  File "streamlit/elements/arrow.py", line 535, in dataframe
    import pyarrow as pa
  File "pyarrow/__init__.py", line 71, in <module>
    from pyarrow.lib import (BuildInfo, CppBuildInfo, RuntimeInfo, set_timezone_db_path,
ImportError: DLL load failed while importing lib: An Application Control policy has blocked this file.
~~~

Windows Code Integrity events 3033 and 3077 identified .venv/Lib/site-packages/pyarrow/lib.cp311-win_amd64.pyd under the project root. PyArrow 27.0.0 failed a direct import. Independent imports succeeded for torch 2.6.0+cpu, torchvision 0.21.0+cpu, OpenCV 4.11.0, NumPy 1.26.4, pandas 2.2.3, SciPy 1.17.1, Plotly 6.1.2 and Streamlit 1.46.1. pip check passed and a requirements dry run found no pending installs.

The dashboard now uses pandas to_html with escaping and Streamlit st.html. The resulting scrollable table retains category, score and coordinates. The native interactive grid's sorting is unavailable. CSV retains raw numeric values. The original policy still applies to direct PyArrow use. No security setting or runtime dependency was changed.

## Results

| Check | Observed result |
| --- | --- |
| python -m compileall app.py src tests tools | Passed |
| python -m pytest tests/ -v | 33 passed, 0 failed, 0 skipped |
| Pretrained weights | Existing yolov8n.pt loaded. Independent CPU run on Ultralytics bus.jpg found one bus and three people |
| Five sample photos | All produced the expected example category, valid box bounds, scores above threshold and changed pixels. [Detailed predictions](../samples/README.md) |
| Sample video | 25 input frames, 185 detections with repeats, two dogs on final frame. OpenCV verified the encoded output frame by frame |
| Web server | Streamlit served localhost port 8501 and /_stcore/health returned ok |
| Hardware | Integrated Camera returned a 640 × 480 frame. CPU prediction completed and capture was released |
| Chromium | Uploaded animals.jpg, verified two rows, both charts, CSV dog count, PNG signature, confidence adjustment and reset, office sample, Analytics and MP4 export |
| Unit coverage | Corrupt and mismatched images, empty detections, mocked inference, thresholds, reports, signatures, resource cleanup and missing cameras |

The Pytest cache was moved to .cache/tests after a permissions warning in the prior cache. The camera screenshot shows idle controls to protect privacy. The sample video is a slideshow. Predictions are not ground-truth labels. CUDA, remote CI, Python 3.12 and arbitrary third-party video codecs were not verified.

## Browser retest

After restarting the server to load the revised source controls, Chromium exercised Try Sample Image and Try Sample Video. A test selector initially matched both the Streamlit toolbar Stop action and the webcam Stop button. Scoping it to the main page fixed the ambiguity. The final run exited successfully after all six pages, a live FPS reading, camera Stop and re-enabled Start. The six screenshots in screenshots/ were captured from this run.
