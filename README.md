# Image to Palette

Find the dominant colors in any photo. Try the included alpine-lake image or upload a JPG, PNG, or WebP to get hex codes and the approximate coverage of each color.

![Image to Palette showing an alpine lake next to five color swatches and coverage percentages](docs/demo.jpg)

[Open the original Colab notebook](https://colab.research.google.com/github/bfcortesss/ColorDetection/blob/main/ColorDetection.ipynb) · [View the source notebook](ColorDetection.ipynb)

## What I built

This demo grew out of my computer vision final project at MSU Denver. OpenCV converts image pixels to Lab, then scikit-learn fits k-means on a repeatable sample of up to 10,000 pixels. The app assigns every pixel to a cluster, so the percentages describe the full image rather than the training sample. Cluster centers are converted back to RGB for display.

The palette covers the whole image, including its background. It does not isolate objects. Transparent regions are composited over white. Uploads are limited to still images of at most 8 MB and 4 megapixels. The bundled alpine-lake image is AI-generated.

## Run locally

[Visit streamlit WebApp](https://colordetction.streamlit.app)
