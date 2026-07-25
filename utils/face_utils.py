"""
Face Detection & Recognition Utility
Uses:
- OpenCV Haar Cascade for Face Detection
- OpenCV LBPH Face Recognizer for Recognition

Author: Hotel Management System
"""

import os
import cv2
import numpy as np

# -------------------------------------------------------
# Paths
# -------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FACE_DATA_DIR = os.path.join(BASE_DIR, "static", "face_data")
os.makedirs(FACE_DATA_DIR, exist_ok=True)

MODEL_PATH = os.path.join(FACE_DATA_DIR, "lbph_model.yml")
LABELS_PATH = os.path.join(FACE_DATA_DIR, "labels.txt")

CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"

# -------------------------------------------------------
# Load Haar Cascade
# -------------------------------------------------------

if not os.path.exists(CASCADE_PATH):
    raise FileNotFoundError(
        f"Haar Cascade not found:\n{CASCADE_PATH}"
    )

face_cascade = cv2.CascadeClassifier(CASCADE_PATH)

if face_cascade.empty():
    raise RuntimeError("Failed to load Haar Cascade.")

print("✓ Haar Cascade Loaded")
print("Cascade:", CASCADE_PATH)

# -------------------------------------------------------
# Helpers
# -------------------------------------------------------

def detect_face_box(image):
    """
    Detect the biggest face in image.

    Returns:
        (x,y,w,h) or None
    """

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(80, 80)
    )

    if len(faces) == 0:
        return None

    faces = sorted(
        faces,
        key=lambda f: f[2] * f[3],
        reverse=True
    )

    return faces[0]


def crop_face(image, box):

    x, y, w, h = box

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    face = gray[y:y+h, x:x+w]

    face = cv2.resize(face, (200, 200))

    return face


# -------------------------------------------------------
# Label Helpers
# -------------------------------------------------------

def load_labels():

    labels = {}

    if os.path.exists(LABELS_PATH):

        with open(LABELS_PATH, "r") as f:

            for line in f:

                if not line.strip():
                    continue

                label, customer = line.strip().split(",")

                labels[int(label)] = int(customer)

    return labels


def save_labels(labels):

    with open(LABELS_PATH, "w") as f:

        for label, customer in labels.items():

            f.write(f"{label},{customer}\n")


# -------------------------------------------------------
# Recognizer
# -------------------------------------------------------

def get_recognizer():
    """
    Create LBPH Recognizer
    """

    if not hasattr(cv2, "face"):
        raise RuntimeError(
            "opencv-contrib-python is required."
        )

    return cv2.face.LBPHFaceRecognizer_create()


# -------------------------------------------------------
# Enroll Face
# -------------------------------------------------------

def enroll_face(image, customer_id):

    box = detect_face_box(image)

    if box is None:
        return False

    face = crop_face(image, box)

    recognizer = get_recognizer()

    labels = load_labels()

    next_label = max(labels.keys(), default=-1) + 1

    labels[next_label] = int(customer_id)

    faces = [face]

    ids = np.array([next_label])

    if os.path.exists(MODEL_PATH):

        try:

            recognizer.read(MODEL_PATH)

            recognizer.update(faces, ids)

        except Exception:

            recognizer.train(faces, ids)

    else:

        recognizer.train(faces, ids)

    recognizer.write(MODEL_PATH)

    save_labels(labels)

    return True


# -------------------------------------------------------
# Recognize Face
# -------------------------------------------------------

def recognize_face(image, confidence_threshold=70):

    if not os.path.exists(MODEL_PATH):
        return None

    if not os.path.exists(LABELS_PATH):
        return None

    box = detect_face_box(image)

    if box is None:
        return None

    face = crop_face(image, box)

    recognizer = get_recognizer()

    try:

        recognizer.read(MODEL_PATH)

    except Exception:

        return None

    label, confidence = recognizer.predict(face)

    if confidence > confidence_threshold:
        return None

    labels = load_labels()

    return labels.get(label)


# -------------------------------------------------------
# Delete Model
# -------------------------------------------------------

def reset_face_database():
    """
    Delete trained model and labels.
    """

    if os.path.exists(MODEL_PATH):
        os.remove(MODEL_PATH)

    if os.path.exists(LABELS_PATH):
        os.remove(LABELS_PATH)

    print("Face database reset.")


# -------------------------------------------------------
# Capture Webcam
# -------------------------------------------------------

def capture_from_webcam():

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        return None

    print("Press SPACE to Capture")
    print("Press ESC to Exit")

    image = None

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        cv2.imshow("Camera", frame)

        key = cv2.waitKey(1)

        if key == 32:
            image = frame.copy()
            break

        elif key == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

    return image


# -------------------------------------------------------
# Test
# -------------------------------------------------------

if __name__ == "__main__":

    img = capture_from_webcam()

    if img is None:

        print("No image captured.")

    else:

        box = detect_face_box(img)

        if box is None:

            print("No Face Detected")

        else:

            x, y, w, h = box

            cv2.rectangle(img, (x, y), (x+w, y+h), (0,255,0), 2)

            cv2.imshow("Detected Face", img)

            cv2.waitKey(0)

            cv2.destroyAllWindows()