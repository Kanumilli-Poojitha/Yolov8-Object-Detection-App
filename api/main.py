import io
import logging
import os
from collections import Counter
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageDraw
from ultralytics import YOLO

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_PATH = os.getenv("MODEL_PATH", "/app/models/yolov8n.pt")
OUTPUT_DIR = Path("/app/output")
OUTPUT_IMAGE_PATH = OUTPUT_DIR / "last_annotated.jpg"
DEFAULT_CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD_DEFAULT", "0.25"))

app = FastAPI(title="YOLOv8 Object Detection API", version="1.0.0")


def _validate_threshold(confidence_threshold: float) -> float:
	if confidence_threshold < 0.0 or confidence_threshold > 1.0:
		raise HTTPException(
			status_code=400,
			detail={"message": "confidence_threshold must be between 0.0 and 1.0"},
		)
	return confidence_threshold


def _is_supported_content_type(content_type: str | None) -> bool:
	return content_type in {"image/jpeg", "image/png", "image/jpg"}


def _parse_image(image_bytes: bytes) -> Image.Image:
	try:
		img = Image.open(io.BytesIO(image_bytes))
		img.verify()
		return Image.open(io.BytesIO(image_bytes)).convert("RGB")
	except Exception as exc:
		raise HTTPException(
			status_code=400,
			detail={"message": "Uploaded file is not a valid image or is corrupted"},
		) from exc


@app.on_event("startup")
def load_model() -> None:
	if not Path(MODEL_PATH).exists():
		raise RuntimeError(f"Model file not found at MODEL_PATH: {MODEL_PATH}")

	OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
	app.state.model = YOLO(MODEL_PATH)
	logger.info("YOLO model loaded from %s", MODEL_PATH)


@app.get("/health")
def health_check() -> dict[str, str]:
	return {"status": "ok"}


@app.post("/detect")
async def detect_objects(
	image: UploadFile | None = File(None),
	confidence_threshold: float = Form(DEFAULT_CONFIDENCE_THRESHOLD),
) -> dict[str, Any]:
	if image is None:
		raise HTTPException(status_code=400, detail={"message": "No image file provided"})

	if not _is_supported_content_type(image.content_type):
		raise HTTPException(
			status_code=400,
			detail={"message": "Only .jpg, .jpeg, and .png files are supported"},
		)

	threshold = _validate_threshold(confidence_threshold)
	image_bytes = await image.read()
	if not image_bytes:
		raise HTTPException(status_code=400, detail={"message": "Uploaded file is empty"})

	pil_image = _parse_image(image_bytes)

	results = app.state.model.predict(source=pil_image, conf=threshold, verbose=False)
	result = results[0]

	detections: list[dict[str, Any]] = []
	draw = ImageDraw.Draw(pil_image)

	for box in result.boxes:
		score = float(box.conf[0].item())
		if score < threshold:
			continue

		cls_id = int(box.cls[0].item())
		label = app.state.model.names.get(cls_id, str(cls_id))
		x_min, y_min, x_max, y_max = [int(v) for v in box.xyxy[0].tolist()]

		detections.append(
			{
				"box": [x_min, y_min, x_max, y_max],
				"label": label,
				"score": round(score, 4),
			}
		)

		draw.rectangle([x_min, y_min, x_max, y_max], outline="red", width=3)
		draw.text((x_min, max(0, y_min - 14)), f"{label} {score:.2f}", fill="red")

	summary = dict(Counter(d["label"] for d in detections))
	pil_image.save(OUTPUT_IMAGE_PATH, format="JPEG")

	return {
		"detections": detections,
		"summary": summary,
	}


app.mount("/output", StaticFiles(directory=str(OUTPUT_DIR)), name="output")
