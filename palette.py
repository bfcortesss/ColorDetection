"""Dominant image colors using Lab conversion and k-means from the notebook."""

from dataclasses import dataclass
from io import BytesIO

import cv2
import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError
from sklearn.cluster import KMeans
from threadpoolctl import threadpool_limits

MAX_BYTES = 8 * 1024 * 1024
MAX_PIXELS = 4_000_000
FORMATS = {"PNG", "JPEG", "WEBP"}


@dataclass(frozen=True)
class Swatch:
    hex_code: str
    percentage: float


def load_image(data: bytes) -> Image.Image:
    """Validate an image and return correctly oriented, opaque RGB pixels."""
    if len(data) > MAX_BYTES:
        raise ValueError("Choose an image under 8 MB.")
    try:
        with Image.open(BytesIO(data), formats=sorted(FORMATS)) as source:
            if source.width * source.height > MAX_PIXELS:
                raise ValueError("Choose an image with at most 4 million pixels.")
            if getattr(source, "n_frames", 1) != 1:
                raise ValueError("Choose a still image rather than an animation.")
            oriented = ImageOps.exif_transpose(source).convert("RGBA")
            background = Image.new("RGBA", oriented.size, "white")
            return Image.alpha_composite(background, oriented).convert("RGB")
    except Image.DecompressionBombError as exc:
        raise ValueError("Choose an image with at most 4 million pixels.") from exc
    except (UnidentifiedImageError, OSError, SyntaxError) as exc:
        raise ValueError("Could not read that image. Try a JPG, PNG, or WebP.") from exc


def extract_palette(image: Image.Image, colors: int = 5) -> list[Swatch]:
    """Fit on a deterministic sample; calculate coverage over the full image."""
    if not 1 <= colors <= 8:
        raise ValueError("The number of colors must be between 1 and 8.")
    rgb = np.asarray(image.convert("RGB"))
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).reshape(-1, 3)
    if len(lab) > 10_000:
        ids = np.random.default_rng(42).choice(len(lab), 10_000, replace=False)
        sample = lab[ids]
    else:
        sample = lab
    count = min(colors, len(np.unique(sample, axis=0)))
    model = KMeans(n_clusters=count, n_init=10, random_state=42)
    totals = np.zeros(count, dtype=np.int64)

    # Limit compute threads and predict in chunks to keep memory bounded.
    with threadpool_limits(limits=1):
        model.fit(sample.astype(np.float32))
        for start in range(0, len(lab), 65_536):
            labels = model.predict(lab[start : start + 65_536].astype(np.float32))
            totals += np.bincount(labels, minlength=count)

    centers = np.rint(model.cluster_centers_).clip(0, 255).astype(np.uint8)
    rgb_centers = cv2.cvtColor(centers.reshape(1, count, 3), cv2.COLOR_LAB2RGB)[0]
    # A color-space round trip can map two centers to the same display color.
    combined = {}
    for center, pixels in zip(rgb_centers, totals):
        if pixels:
            code = "#" + "".join(f"{channel:02X}" for channel in center)
            combined[code] = combined.get(code, 0) + int(pixels)
    return [
        Swatch(code, amount * 100 / len(lab))
        for code, amount in sorted(combined.items(), key=lambda pair: (-pair[1], pair[0]))
    ]
