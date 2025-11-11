from ultralytics import YOLO

# Download the AI model
print("Downloading YOLOv8 model...")
model = YOLO('yolov8n.pt')
print("Model downloaded successfully!")
print("You're ready to detect people!")