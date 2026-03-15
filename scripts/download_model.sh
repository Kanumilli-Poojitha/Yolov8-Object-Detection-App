#!/bin/bash
set -e

if [ -d "/app" ]; then
	BASE_DIR="/app"
else
	BASE_DIR="."
fi

mkdir -p "$BASE_DIR/models"

MODEL_URL="https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt"
MODEL_PATH="$BASE_DIR/models/yolov8n.pt"

if [ -f "$MODEL_PATH" ]; then
	echo "Model already exists at $MODEL_PATH"
	exit 0
fi

if command -v wget >/dev/null 2>&1; then
	wget -O "$MODEL_PATH" "$MODEL_URL"
elif command -v curl >/dev/null 2>&1; then
	curl -L "$MODEL_URL" -o "$MODEL_PATH"
else
	echo "Error: neither wget nor curl is available"
	exit 1
fi

echo "Model downloaded successfully to $MODEL_PATH"
