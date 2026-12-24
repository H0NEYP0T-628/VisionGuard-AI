import hashlib
import logging
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analytics import FIELDS, report, summary
from src.detector import Detector, Settings
from src.image_processor import decode, png
from src.video_processor import process
from src.webcam import Camera

st.set_page_config(page_title="VisionGuard AI", page_icon="◉", layout="wide")
st.markdown("""
<style>
.block-container{max-width:1320px;padding-top:3.6rem}
[data-testid=stMetric],.hero{background:linear-gradient(115deg,#122947,#0c1b32);
border:1px solid #244566;border-radius:16px;padding:1rem}
.hero{padding:clamp(1.2rem,4vw,3.5rem);margin-bottom:1.5rem;
background:radial-gradient(circle at 92% 0%,#164da5,transparent 50%),#0d223f}
.hero h1{font-size:clamp(2rem,5vw,4rem);letter-spacing:-.045em}
.hero p{max-width:620px;color:#c6def9;font-size:1.1rem}
.eyebrow{color:#52e1f3;letter-spacing:.16em;font-size:.78rem;font-weight:700}
.stButton button,.stDownloadButton button{border-radius:10px}
.results{max-height:340px;overflow:auto;border:1px solid #244566;border-radius:12px}
.results table{width:100%;font-variant-numeric:tabular-nums}
.results th{position:sticky;top:0;background:#10213a;color:#52e1f3}
.results td,.results th{padding:.55rem .8rem;text-align:right}
.results tr>*:first-child{text-align:left}
</style>""", unsafe_allow_html=True)
s = st.session_state
pages = ["Home", "Image Detection", "Video Detection", "Live Webcam", "Analytics", "About Project"]
names = ("person|bicycle|car|motorcycle|airplane|bus|train|truck|boat|traffic light|fire hydrant|"
         "stop sign|parking meter|bench|bird|cat|dog|horse|sheep|cow|elephant|bear|zebra|giraffe|"
         "backpack|umbrella|handbag|tie|suitcase|frisbee|skis|snowboard|sports ball|kite|baseball bat|"
         "baseball glove|skateboard|surfboard|tennis racket|bottle|wine glass|cup|fork|knife|spoon|"
         "bowl|banana|apple|sandwich|orange|broccoli|carrot|hot dog|pizza|donut|cake|chair|couch|"
         "potted plant|bed|dining table|toilet|tv|laptop|mouse|remote|keyboard|cell phone|microwave|"
         "oven|toaster|sink|refrigerator|book|clock|vase|scissors|teddy bear|hair drier|toothbrush").split("|")


@st.cache_resource(show_spinner="Loading YOLOv8n weights…")
def model():
    return Detector()


def reset():
    s.update(conf=.35, iou=.45, classes=[], labels=True, gpu=False)


def navigate(page):
    s.page = page


def stop():
    camera = s.pop("camera", None)
    if camera:
        camera.close()


with st.sidebar:
    st.header("◉ VisionGuard AI")
    page = st.radio("Workspace", pages, key="page")
    st.divider()
    st.subheader("Detection settings")
    conf = st.slider("Confidence", .10, .95, .35, .05, key="conf")
    iou = st.slider("IoU threshold", .0, 1., .45, .05, key="iou")
    classes = st.multiselect("Categories", names, placeholder="All 80 categories", key="classes")
    labels = st.toggle("Show confidence", True, key="labels")
    gpu = st.toggle("Use CUDA GPU", key="gpu", help="Requires a CUDA-enabled PyTorch installation.")
    st.button("Reset settings", on_click=reset, use_container_width=True)
    st.caption("YOLOv8n  /  " + ("CUDA" if gpu else "CPU"))
settings = Settings(conf, iou, tuple(names.index(c) for c in classes), labels, "0" if gpu else "cpu")
if page != pages[3]:
    stop()


def detect(rgb):
    return model().detect(rgb, settings)


def metrics(result):
    counts, avg = summary(result.rows)
    values = [len(result.rows), len(counts), "—" if avg is None else f"{avg:.1%}", f"{result.ms:.1f} ms"]
    for col, title, value in zip(st.columns(4), ["Objects", "Categories", "Mean confidence", "Inference"], values):
        col.metric(title, value)
    return counts


def dashboard(result, source):
    st.subheader("Detection summary")
    st.caption(source)
    counts = metrics(result)
    if counts:
        df = pd.DataFrame(counts.most_common(), columns=["Category", "Count"])
        charts = [px.bar(df, x="Category", y="Count", title="Objects by category",
                         color_discrete_sequence=["#28cde0"]),
                  px.pie(df, names="Category", values="Count", hole=.55, title="Share of detections",
                         color_discrete_sequence=px.colors.qualitative.Safe)]
        for col, chart in zip(st.columns(2), charts):
            chart.update_layout(height=320, margin=dict(l=12, r=12, t=55, b=12))
            col.plotly_chart(chart, use_container_width=True)
    else:
        st.info("No detections. Try lowering confidence or clearing category filters.")
    # Native st.dataframe requires PyArrow, which is blocked on some Windows hosts.
    table = pd.DataFrame(result.rows, columns=FIELDS).to_html(
        index=False, escape=True, border=0, formatters={"confidence": "{:.1%}".format})
    st.html(f'<div class="results">{table}</div>')
    st.download_button("Download CSV", report(result.rows), "detections.csv", "text/csv")


def upload(video):
    choices = ({"Demo reel": "demo.mp4"} if video else {
        "People": "people.jpg", "Traffic vehicles": "vehicles.jpg", "Animals": "animals.jpg",
        "Office equipment": "office.jpg", "Household objects": "home.jpg"})
    mode = st.radio("Video source" if video else "Image source",
                    ["Upload a file", "Try Sample Video" if video else "Try Sample Image"],
                    horizontal=True)
    if mode != "Upload a file":
        choice = st.selectbox("Sample video" if video else "Sample image", list(choices))
        file = Path(__file__).parent / "samples" / choices[choice]
        data = file.read_bytes()
        if video:
            st.video(data)
    else:
        file = st.file_uploader("Choose an MP4 or AVI clip" if video else "Choose a JPEG or PNG image",
                                type=["mp4", "avi"] if video else ["jpg", "jpeg", "png"])
        if not file:
            return
        data = file.getvalue()
    key = (video, file.name, hashlib.sha256(data).digest(), settings)
    if video:
        st.caption("Output is silent H.264. Use short clips for CPU processing.")
    else:
        original = decode(file.name, data)
        left, right = st.columns(2)
        left.image(original, caption="Original", use_container_width=True)
    if st.button("Process video" if video else "Detect objects", type="primary"):
        with st.spinner("Running detection…"):
            if video:
                bar = st.progress(0)

                def update(n, total):
                    bar.progress(min(.99, n / total) if total > 0 else 0., text=f"Processed {n} frames")

                output, result, frames, hits = process(file.name, data, detect, update)
                bar.progress(1., text="Output verified")
                source = f"Final frame ({frames}) · {hits} detections across all frames, including repeats"
            else:
                result = detect(original)
                output, source = png(result.image), "Single image"
            s.saved = key, output, result, source
            s.latest = result, source
    if "saved" in s and s.saved[0] == key:
        _, output, result, source = s.saved
        if video:
            st.video(output)
            st.download_button("Download MP4", output, "annotated.mp4", "video/mp4")
            st.image(result.image, caption="Final frame", width=420)
        else:
            right.image(result.image, caption="Annotated", use_container_width=True)
            right.download_button("Download PNG", output, "annotated.png", "image/png")
        dashboard(result, source)


@st.fragment(run_every=.1)
def live():
    if "camera" not in s:
        return
    try:
        result = detect(s.camera.frame())
        s.latest = result, "Latest webcam frame"
        st.image(result.image, caption=f"{s.camera.fps():.1f} FPS", use_container_width=True)
        metrics(result)
    except Exception as exc:
        stop()
        s.camera_error = str(exc)
        st.rerun()


def main():
    if page == "Home":
        st.markdown("""<div class="hero"><div class="eyebrow">COMPUTER VISION &nbsp; / &nbsp; LGU</div>
        <h1>VisionGuard AI</h1><p>Detect and count objects across 80 categories.
        Inspect each bounding box, compare confidence scores and export your results.</p></div>""",
                    unsafe_allow_html=True)
        for i, (col, desc) in enumerate(zip(st.columns(3), [
                "Compare a photo with its annotated copy and save a PNG.",
                "Process a clip frame by frame and download a verified MP4.",
                "See current counts and frame rate from the local camera."]), 1):
            with col.container(border=True):
                st.caption(f"0{i}  /  INPUT")
                st.subheader(pages[i])
                st.write(desc)
                st.button("Open " + pages[i], on_click=navigate, args=(pages[i],), use_container_width=True)
        st.button("View latest analytics →", on_click=navigate, args=(pages[4],))
        return
    st.title(page)
    if page in pages[1:3]:
        upload(page == pages[2])
    elif page == pages[3]:
        st.caption("Uses the camera on the computer running Streamlit. Stop before closing this tab.")
        if "camera_error" in s:
            st.error(s.pop("camera_error"))
        a, b = st.columns(2)
        if a.button("Start", disabled="camera" in s, type="primary"):
            model()
            s.camera = Camera()
            st.rerun()
        b.button("Stop", on_click=stop, disabled="camera" not in s)
        if "camera" in s:
            live()
    elif page == pages[4]:
        if "latest" in s:
            dashboard(*s.latest)
        else:
            st.info("Run detection to see your most recent image or frame here.")
    else:
        st.subheader("Real-Time Object Detection and Counting System Using Computer Vision")
        st.write("**Umar Malik** · FA-23-BSCS-628 · Semester 7th · Section L")
        st.write("Lahore Garrison University · Computer Vision")
        st.markdown("""
### Objective
Locate and classify common objects, then count visible instances in each frame.
### Method
Pillow and OpenCV decode inputs. Ultralytics YOLOv8n resizes, pads and normalizes
the pixels. Confidence filtering removes low scores. Class-aware non-maximum suppression
uses intersection over union (IoU) to discard overlapping proposals.
NumPy and Pillow produce annotated images. Pandas, Plotly and Streamlit display the results.
### Limitations
The pretrained model covers 80 COCO categories. Small or obscured objects can be missed.
Video totals include repeated sightings. CPU speed and lighting affect live performance.
""")


try:
    main()
except Exception as error:
    logging.exception("Operation failed on %s", page)
    st.error(f"Could not complete this operation. {error}")
    st.caption("Check the input, CPU setting and availability of yolov8n.pt. First use needs internet access.")
