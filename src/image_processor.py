from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps


def decode(name, data):
    formats = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG"}
    expected = formats.get(Path(name).suffix.lower())
    if not expected or not data or len(data) > 25_000_000:
        raise ValueError("Choose a JPEG or PNG up to 25 MB.")
    try:
        with Image.open(BytesIO(data)) as im:
            if im.format != expected or im.width * im.height > 20_000_000:
                raise ValueError("Check the extension and the 20 megapixel limit.")
            im.verify()
        with Image.open(BytesIO(data)) as im:
            return np.array(ImageOps.exif_transpose(im).convert("RGB"))
    except (OSError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ValueError("Cannot decode image. Export a fresh JPEG or PNG.") from exc


def annotate(rgb, rows, labels):
    image = Image.fromarray(rgb).copy()
    draw = ImageDraw.Draw(image)
    size = max(13, min(image.size) // 35)
    for row in rows:
        x, y, r, b = (row[k] for k in ("x1", "y1", "x2", "y2"))
        draw.rectangle((x, y, r, b), outline="#28e6ff", width=max(2, size // 8))
        title = row["category"]
        if labels:
            title += f" {row['confidence']:.0%}"
        origin = (x, max(0, y - size - 5))
        draw.rectangle(draw.textbbox(origin, title, font_size=size, stroke_width=2),
                       fill="#28e6ff")
        draw.text(origin, title, fill="#071426", font_size=size)
    return np.array(image)


def png(rgb):
    buf = BytesIO()
    Image.fromarray(rgb).save(buf, "PNG")
    return buf.getvalue()
