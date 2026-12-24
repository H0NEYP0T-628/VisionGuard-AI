# Architecture and data flow

Streamlit runs app.py once per full interaction. Session state holds the last upload result, the latest frame for Analytics and an optional camera. A digest of the input, filename, mode and settings determines whether a saved output matches the current upload. Changing settings requires a new detection run. Analytics retains the last completed observation.

## Frame contract

1. image_processor checks size, extension, file format and integrity, applies EXIF orientation and converts to RGB. Video and webcam adapters convert OpenCV BGR frames to contiguous RGB arrays.
2. Detector converts RGB to BGR for Ultralytics' NumPy interface. A cached YOLOv8n instance is shared across sessions. A lock serializes calls that mutate the predictor. CPU is the default.
3. YOLO handles letterboxing, normalization, forward inference, confidence filtering, class selection, class-aware NMS and coordinate rescaling. Increasing the IoU threshold permits more overlapping boxes. No second NMS pass runs.
4. Each row contains a COCO category, a fractional confidence and integer x1, y1, x2, y2 coordinates in original pixels. Inference time measures predict through extraction of CPU box data, including first-call warmup but excluding lock wait, drawing and file I/O.
5. Pillow draws rectangles and text on a copy. Analytics computes category frequencies and the arithmetic mean score. An empty frame has zero objects and undefined mean confidence. CSV includes a header even for empty results.

## Media lifecycle

Video input is staged in a temporary directory. OpenCV reads sequential frames. FFmpeg receives RGB bytes on stdin and writes a silent H.264 MP4 with even dimensions and yuv420p pixels. A second OpenCV pass decodes the expected number of output frames. Context managers close captures, the encoder pipe and temporary files. Only the final frame is retained for frame analytics. A running sum counts every box in every frame, so the same person appearing in five frames can contribute five detections.

The webcam uses device zero on the host. A Streamlit fragment requests one frame per tick with a nominal 100 ms interval. FPS measures elapsed time between completed calls, including scheduling overhead. Stop, navigation and handled read errors release the capture. An abrupt browser disconnect may delay cleanup until session collection. A stalled hardware driver can still delay a read.

## Boundaries

Uploads and generated downloads consume memory. Use short constant-frame-rate clips. Container frame counts may be inaccurate. An early end can be indistinguishable from normal EOF if the input frame count is unknown. The app does not track identities, preserve audio, authenticate remote users or persist a database.
