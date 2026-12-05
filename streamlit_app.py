from pathlib import Path

import streamlit as st

from palette import extract_palette, load_image


SAMPLE = Path(__file__).parent / "assets" / "alpine-lake.jpg"

st.set_page_config(page_title="Image to Palette", page_icon="🎨", layout="wide")

st.html("""
<style>
.block-container { max-width: 72rem; padding-top: 4.6rem; padding-bottom: 3rem; }
.palette-title { font-size: clamp(2.3rem, 5vw, 4rem); line-height: 1.04;
  margin: .1rem 0 .4rem; letter-spacing: -.055em; font-weight: 750; }
.palette-kicker { color: #39786a; font-size: .77rem; letter-spacing: .17em;
  font-weight: 700; margin: 0 0 .5rem; }
.palette-deck { font-size: 1.06rem; line-height: 1.6; opacity: .78; }
.swatch-list { display: grid; gap: .65rem; }
.swatch-row { display: grid; grid-template-columns: 4.1rem 1fr auto;
  gap: .85rem; align-items: center; padding: .6rem .75rem; border-radius: .65rem;
  border: 1px solid color-mix(in srgb, currentColor 15%, transparent); }
.swatch-chip { height: 2.6rem; border-radius: .35rem;
  border: 1px solid color-mix(in srgb, currentColor 20%, transparent); }
.swatch-label { font-family: ui-monospace, monospace; font-weight: 650; }
.swatch-percent { font-variant-numeric: tabular-nums; font-size: .88rem; opacity: .85; }
</style>
<p class="palette-kicker">COMPUTER VISION DEMO</p>
<h1 class="palette-title">Image to Palette</h1>
<p class="palette-deck">Find the dominant colors in any image, from the biggest color region to the smallest.</p>
""")

controls = st.columns((3, 2), gap="large")
with controls[0]:
    source = st.radio("Image source", ("Try a sample", "Upload an image"), horizontal=True)
with controls[1]:
    count = st.slider("Number of colors", 2, 8, 5)

if source == "Try a sample":
    data = SAMPLE.read_bytes()
else:
    upload = st.file_uploader("Choose a JPG, PNG, or WebP image", type=["jpg", "jpeg", "png", "webp"])
    if upload is None:
        st.info("Upload a still image up to 8 MB and 4 megapixels, or select the sample above.")
        st.stop()
    data = upload.getvalue()

try:
    with st.spinner("Finding the dominant colors…"):
        image = load_image(data)
        palette = extract_palette(image, count)
except ValueError as exc:
    st.error(str(exc))
    st.stop()

preview, results = st.columns((3, 2), gap="large")
with preview:
    st.subheader("Source image")
    st.image(image, width="stretch")
    if source == "Try a sample":
        st.caption("Alpine lake · generated sample image")
with results:
    st.subheader("Dominant colors")
    st.caption("Approximate share of image pixels assigned to each color.")
    swatches = "".join(
        '<div class="swatch-row">'
        f'<span class="swatch-chip" style="background:{swatch.hex_code}" aria-hidden="true"></span>'
        f'<span class="swatch-label">{swatch.hex_code}</span>'
        f'<span class="swatch-percent">{swatch.percentage:.1f}%</span></div>'
        for swatch in palette
    )
    st.html(f'<div class="swatch-list">{swatches}</div>')

with st.expander("How it works"):
    st.write(
        "The app converts RGB pixels into Lab, uses k-means to find representative colors "
        "in up to 10,000 sampled pixels, then assigns every image pixel to a cluster to "
        "measure coverage. Percentages are rounded. Transparent areas are treated as white."
    )
    st.markdown("[Open the original notebook](https://github.com/bfcortesss/ColorDetection/blob/main/ColorDetection.ipynb)")
