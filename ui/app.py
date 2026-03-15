import os
from urllib.parse import urlparse

import requests
import streamlit as st
from PIL import Image

st.set_page_config(page_title="YOLOv8 Object Detection", layout="wide")
st.title("YOLOv8 Real-Time Object Detection")

API_URL = os.getenv("API_URL", "http://api:8000/detect")
DEFAULT_CONFIDENCE = float(os.getenv("CONFIDENCE_THRESHOLD_DEFAULT", "0.25"))


def _build_annotated_image_url(detect_url: str) -> str:
	parsed = urlparse(detect_url)
	base = f"{parsed.scheme}://{parsed.netloc}"
	return f"{base}/output/last_annotated.jpg"


uploaded_file = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])
confidence = st.slider("Confidence Threshold", 0.0, 1.0, DEFAULT_CONFIDENCE, 0.05)

if uploaded_file is not None:
	preview = Image.open(uploaded_file)
	st.image(preview, caption="Uploaded Image", use_column_width=True)

if st.button("Detect", disabled=uploaded_file is None):
	if uploaded_file is None:
		st.error("Please upload an image first.")
	else:
		mime_type = uploaded_file.type or "image/jpeg"
		files = {
			"image": (uploaded_file.name, uploaded_file.getvalue(), mime_type),
		}
		data = {"confidence_threshold": str(confidence)}

		try:
			with st.spinner("Running detection..."):
				response = requests.post(API_URL, files=files, data=data, timeout=120)
		except requests.RequestException as exc:
			st.error(f"Failed to call API: {exc}")
		else:
			if response.status_code != 200:
				st.error(f"Detection failed ({response.status_code}): {response.text}")
			else:
				result = response.json()
				st.success("Detection complete")

				annotated_url = _build_annotated_image_url(API_URL)
				st.subheader("Annotated Image")
				st.image(f"{annotated_url}?cache_bust={os.urandom(4).hex()}", use_column_width=True)

				st.subheader("Summary")
				st.json(result.get("summary", {}))

				st.subheader("Full API Response")
				st.json(result)
