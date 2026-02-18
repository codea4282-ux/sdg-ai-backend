from ultralytics import YOLO
import numpy as np
import cv2
import hashlib

# -----------------------------
# LOAD BETTER MODEL (UPGRADED)
# -----------------------------
# Upgraded from yolov8n → yolov8s for better accuracy
model = YOLO("yolov8s.pt")


# -----------------------------
# SDG MAP
# -----------------------------
SDG_MAP = {
    "bottle": "SDG 12 - Responsible Consumption",
    "cup": "SDG 12 - Responsible Consumption",
    "vase": "SDG 12 - Responsible Consumption",
    "wine glass": "SDG 12 - Responsible Consumption",

    "car": "SDG 13 - Climate Action",
    "truck": "SDG 13 - Climate Action",
    "bus": "SDG 13 - Climate Action",

    "potted plant": "SDG 15 - Life on Land",
    "tree": "SDG 15 - Life on Land",

    "bench": "SDG 11 - Sustainable Cities",
}


# -----------------------------
# SCAN IMAGE FUNCTION
# -----------------------------
def scan_image(image_bytes):

    # Generate unique hash (anti-cheat)
    image_hash = hashlib.md5(image_bytes).hexdigest()

    # Convert image bytes → OpenCV format
    np_array = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(np_array, cv2.IMREAD_COLOR)

    # Run YOLO detection
    results = model(image)

    detected_objects = []
    sdg_categories = set()

    CONFIDENCE_THRESHOLD = 0.3  # filter weak detections

    for r in results:
        for box in r.boxes:
            confidence = float(box.conf[0])

            # Only accept strong detections
            if confidence < CONFIDENCE_THRESHOLD:
                continue

            class_id = int(box.cls[0])
            label = model.names[class_id]

            detected_objects.append(label)

            if label in SDG_MAP:
                sdg_categories.add(SDG_MAP[label])

    return {
        "image_hash": image_hash,
        "detected_objects": detected_objects,
        "sdg_categories": list(sdg_categories)
    }
