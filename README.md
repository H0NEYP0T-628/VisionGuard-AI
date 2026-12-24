# VisionGuard AI

**Real-Time Object Detection and Counting System Using Computer Vision**

Umar Malik · FA-23-BSCS-628 · Semester 7th · Section L  
Lahore Garrison University · Computer Vision

VisionGuard is a local Streamlit application for examining objects in photos, recorded clips and webcam frames. Manual counting is slow and difficult to reproduce. This project demonstrates how a pretrained detector can locate visible objects, classify them and summarize each frame without custom training or a paid API.

**Verified on Windows with CPU inference** · 33 tests passed with no skips or failures. See the [test report](docs/test_report.md).

## Try the built-in examples

Open **Image Detection → Try Sample Image**, choose **Animals**, then click **Detect objects**. The default settings produced two dog detections. Choose **Traffic vehicles**, **People**, **Office equipment** or **Household objects** to explore other scenes. Select **Upload a file** for your own input.

Open **Video Detection → Try Sample Video → Demo reel** and click **Process video**. The five-second slideshow includes all five photos. The app checks each encoded frame before offering the MP4. [Sample credits, license and observed results](samples/README.md)

![Annotated dogs and detection metrics](screenshots/image.png)

![Office example analytics](screenshots/analytics.png)

[Home](screenshots/home.png) · [Video](screenshots/video.png) · [Webcam controls](screenshots/webcam.png) · [About](screenshots/about.png)

## Workspace

| Page | Purpose |
| --- | --- |
| Home | Select an input source or reopen the latest analytics |
| Image Detection | Compare JPEG or PNG with annotated output and export PNG |
| Video Detection | Process MP4 or AVI, inspect progress and download silent H.264 video |
| Live Webcam | Start and stop the host camera, see FPS and current counts |
| Analytics | View the latest frame's metrics, bar and pie charts, bounding boxes and CSV |
| About Project | Review methodology, student details and limitations |

Use the sidebar to change confidence, IoU, category selection and confidence labels. Empty category selection includes all 80 COCO classes. Run detection again after changing settings. CPU is the default. Enable CUDA only with compatible hardware and a CUDA-enabled PyTorch build.

## Windows 11 setup

Install 64-bit Python 3.12 with the Python launcher and Git. Open PowerShell in the project directory. Double-click **setup.bat** then **run.bat**, or use these commands for a fresh checkout.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m streamlit run app.py
~~~

Visit [localhost:8501](http://localhost:8501). Press Ctrl+C in the terminal to exit. The existing development .venv uses Python 3.11.18. setup.bat reuses it if present. For a clean 3.12 environment use a fresh checkout. The first prediction needs internet access to obtain yolov8n.pt unless a trusted copy is already in the project root. Weights are excluded from Git. Run a prediction before presenting offline.

## Architecture and methodology

~~~mermaid
flowchart LR
    A[Photo / clip / camera] --> B[Validate and decode]
    B --> C[Resize and normalize]
    C --> D[YOLOv8n prediction]
    D --> E[Confidence filter and NMS]
    E --> F[Boxes and class labels]
    F --> G[Count by category]
    G --> H[Frame analytics]
    H --> I[Visualization and export]
~~~

Python orchestrates processing. Pillow and NumPy handle image arrays. OpenCV reads video and camera frames. Ultralytics and PyTorch handle model preprocessing, inference and non-maximum suppression. NMS uses intersection over union to remove overlapping proposals for the same class. Pandas and Plotly present the results in Streamlit. imageio-ffmpeg supplies the encoder. See [module contracts and resource lifecycle](docs/architecture.md).

## Testing

Run **verify.bat** after installation or use the virtual environment directly.

~~~powershell
.\.venv\Scripts\python.exe -m compileall app.py src tests
.\.venv\Scripts\python.exe -m pytest tests/ -v -rs
~~~

The real inference test uses Ultralytics' bundled bus.jpg sample. The video tests synthesize five frames. For browser testing, keep the server running and execute in a second terminal.

~~~powershell
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe tools/browser_check.py
~~~

The browser script captures all six pages and checks uploads, settings, sample selection, analytics and PNG, CSV and MP4 downloads. Set VISIONGUARD_CAMERA=1 to include a live Start and Stop check. The camera page screenshot is taken before Start.

## Presentation walkthrough

1. Open Image Detection, choose Try Sample Image and select Traffic vehicles. Compare the original and annotated views.
2. Filter to person, raise confidence and rerun. Explain how confidence and IoU affect accepted boxes.
3. Open Analytics and export the CSV. Confidence is a model score, not a measured accuracy rate.
4. Process a short video. Contrast the final frame count with repeated observations across frames.
5. Start the webcam, show FPS and stop it before leaving.

## Limits and future work

The model can miss small, occluded or dimly lit objects. CPU latency varies. Image inputs are limited to 25 MB and 20 megapixels. Prefer short constant-rate video clips. Export omits audio. Repeated appearances count again. Future work could add tracking, line-crossing counts, audio preservation and evaluation against labeled examples.

## References and licensing

- [Ultralytics YOLOv8](https://docs.ultralytics.com/models/yolov8/) supplies the pretrained model and bus.jpg integration fixture. Review [Ultralytics licensing](https://www.ultralytics.com/license) for the AGPL and enterprise options. [COCO](https://cocodataset.org/) defines the object categories.
- The bundled photos and demonstration reel use [Pexels media](samples/README.md) under the [Pexels License](https://www.pexels.com/license/).
- [OpenCV](https://docs.opencv.org/4.x/) and [Streamlit](https://docs.streamlit.io/) provide the capture and application APIs.
- [FFmpeg licensing](https://ffmpeg.org/legal.html) applies to the encoder build, including any GPL components such as libx264. No binary is distributed here.
- Original project code uses [AGPL version 3](LICENSE). PyTorch, torchvision, NumPy, Pandas, Pillow, Plotly, Pytest, OpenCV, Streamlit, imageio-ffmpeg and their dependencies retain their upstream licenses. See installed distribution metadata for their notices.
