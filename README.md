# YOLOv8 Real-Time Object Detection API and Web App

Production-ready, containerized object detection system using YOLOv8, FastAPI, and Streamlit.

## Project Overview

This project provides:

- A FastAPI backend (`api`) that serves object detection predictions using YOLOv8.
- A Streamlit frontend (`ui`) for image upload, threshold control, and result visualization.
- Dockerized deployment with Docker Compose orchestration.
- Persistent model and output storage via mounted volumes.

## Architecture Diagram

```mermaid
flowchart LR
		U[User Browser] --> S[Streamlit UI :8501]
		S -->|POST /detect| A[FastAPI API :8000]
		A --> M[(YOLOv8 Model\n/app/models/yolov8n.pt)]
		A --> O[(Annotated Output\n/app/output/last_annotated.jpg)]
		S -->|Display image from| A
```

## Project Structure

```text
yolov8-object-detection/
├── api/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── ui/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── models/
├── scripts/
│   └── download_model.sh
├── output/
├── .env.example
├── docker-compose.yml
├── README.md
└── .gitignore
```

## API Endpoints

### `GET /health`

Returns service status.

```json
{
	"status": "ok"
}
```

### `POST /detect`

Consumes multipart form data:

- `image`: `.jpg`, `.jpeg`, or `.png`
- `confidence_threshold`: float in range `[0.0, 1.0]` (optional)

Response:

```json
{
	"detections": [
		{
			"box": [150, 200, 250, 400],
			"label": "person",
			"score": 0.92
		}
	],
	"summary": {
		"person": 1
	}
}
```

Annotated image is always written to:

- `/app/output/last_annotated.jpg` (inside container)
- `output/last_annotated.jpg` (host via volume mount)

## Environment Variables

Defined in `.env.example`:

- `API_PORT=8000`
- `UI_PORT=8501`
- `MODEL_PATH=/app/models/yolov8n.pt`
- `CONFIDENCE_THRESHOLD_DEFAULT=0.25`

## Setup Instructions

1. Copy env template:

```bash
cp .env.example .env
```

2. Build and start services:

```bash
docker-compose up --build
```

3. Access services:

- API docs: `http://localhost:8000/docs`
- Health endpoint: `http://localhost:8000/health`
- Streamlit UI: `http://localhost:8501`

## Docker Notes

- The API image runs `scripts/download_model.sh` during build to ensure the model exists.
- Model and output data are persisted through these volumes:
	- `./models:/app/models`
	- `./output:/app/output`
- `ui` waits for `api` healthcheck before startup.

## API Usage Examples

Health check:

```bash
curl http://localhost:8000/health
```

Detection example:

```bash
curl -X POST "http://localhost:8000/detect" \
	-F "image=@sample.jpg" \
	-F "confidence_threshold=0.25"
```

## Error Handling

The API returns HTTP 400 for:

- missing image file
- unsupported file type
- empty file upload
- corrupted or invalid image
- invalid confidence threshold

Example error response:

```json
{
	"detail": {
		"message": "Uploaded file is not a valid image or is corrupted"
	}
}
```


Demo video:
https://drive.google.com/file/d/1H6tTUTmOIj5xeIJE4ox_I_87HRJELpis/view?usp=sharing

Live video:
https://drive.google.com/file/d/1WVVvK-6-Wc1E0BhpxV5HJRToH-LPY-zl/view?usp=sharing


Author
Kanumilli Poojitha