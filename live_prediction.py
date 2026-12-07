
import cv2
import numpy as np
import tensorflow as tf

# Load trained CNN model
model = tf.keras.models.load_model("hand_gesture_model.keras")

# Gesture categories
categories = [
    "fist",
    "open_palm",
    "pointing",
    "thumbs_up",
    "victory"
]

# Open laptop camera
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera could not be opened!")
    exit()

print("Live gesture recognition started!")
print("Press Q to close the camera.")

while True:
    success, frame = camera.read()

    if not success:
        print("Could not read camera!")
        break

    # Resize image for CNN
    image = cv2.resize(frame, (64, 64))

    # Normalize image
    image = image / 255.0

    # Prepare image
    image = np.expand_dims(image, axis=0)

    # Predict gesture
    prediction = model.predict(image, verbose=0)

    result = np.argmax(prediction)
    confidence = np.max(prediction) * 100

    gesture = categories[result]

    # Display prediction
    text = f"{gesture}: {confidence:.2f}%"

    cv2.putText(
        frame,
        text,
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    cv2.imshow("Live Hand Gesture Recognition", frame)

    # Press Q to exit
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
