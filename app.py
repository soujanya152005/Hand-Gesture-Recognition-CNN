
import base64
import cv2
import numpy as np
import tensorflow as tf

from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

print("Loading CNN model...")

model = tf.keras.models.load_model("hand_gesture_model.keras")

gestures = [
    "fist",
    "open_palm",
    "pointing",
    "thumbs_up",
    "victory"
]

print("Model loaded successfully!")


@app.route("/")
def home():
    return "Hand Gesture Recognition Backend is Running!"


@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()
        image_data = data["image"]

        image_data = image_data.split(",")[1]
        image_bytes = base64.b64decode(image_data)

        image_array = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

        if frame is None:
            return jsonify({"error": "Invalid image"}), 400

        frame = cv2.resize(frame, (64, 64))
        frame = frame.astype("float32") / 255.0
        frame = np.expand_dims(frame, axis=0)

        predictions = model.predict(frame, verbose=0)

        index = int(np.argmax(predictions[0]))
        gesture = gestures[index]
        confidence = float(predictions[0][index]) * 100

        return jsonify({
            "gesture": gesture,
            "confidence": round(confidence, 2)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
