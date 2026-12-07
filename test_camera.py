
import cv2
import numpy as np
import tensorflow as tf

print("Loading trained CNN model...")

# 1. Load trained model
model = tf.keras.models.load_model("hand_gesture_model.keras")

print("Model loaded successfully!")

# 2. Gesture names
gestures = [
    "fist",
    "open_palm",
    "pointing",
    "thumbs_up",
    "victory"
]

# 3. Open laptop camera
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("Camera could not be opened!")
    exit()

print("Camera started!")
print("Show your hand gestures.")
print("Press Q to exit.")

# 4. Live gesture recognition
while True:

    ret, frame = cap.read()

    if not ret:
        print("Camera not working!")
        break

    # Flip camera frame
    frame = cv2.flip(frame, 1)

    # Convert BGR to RGB
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    
    # Resize image (keep BGR format)
    img = cv2.resize(frame, (64, 64))
    
    # Normalize image
    img = img.astype("float32") / 255.0

    # Prepare image for prediction
    img = np.expand_dims(img, axis=0)

    # Predict gesture
    prediction = model.predict(img, verbose=0)

    class_id = np.argmax(prediction)
    confidence = np.max(prediction) * 100

    gesture = gestures[class_id]

    # Display prediction
    text = f"{gesture}: {confidence:.2f}%"

    cv2.putText(
        frame,
        text,
        (20, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    # Display camera window
    cv2.imshow("Hand Gesture Recognition", frame)

    # Press Q to exit
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# 5. Close camera
cap.release()
cv2.destroyAllWindows()

print("Camera closed successfully!")
