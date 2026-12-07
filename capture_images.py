

import cv2
import os
import time

categories = [
    "fist",
    "open_palm",
    "pointing",
    "thumbs_up",
    "victory"
]

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera could not be opened!")
    exit()

for category in categories:

    folder = os.path.join("dataset", category)
    os.makedirs(folder, exist_ok=True)

    count = len([
        f for f in os.listdir(folder)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ])

    print("\nShow gesture:", category)
    print("Press SPACE to capture.")
    print("Press Q to skip to the next gesture.")

    while count < 25:

        success, frame = camera.read()

        if not success:
            print("Camera error!")
            break

        display = frame.copy()

        cv2.putText(
            display,
            f"{category} | {count}/25",
            (10, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.imshow("Gesture Collection", display)

        key = cv2.waitKey(1) & 0xFF

        if key == 32:
            count += 1

            path = os.path.join(
                folder, f"image_{count}.jpg"
            )

            cv2.imwrite(path, frame)
            print("Saved:", path)

            time.sleep(0.15)

        elif key == ord("q"):
            break

    print(category, "completed:", count, "images")

camera.release()
cv2.destroyAllWindows()

print("Collection finished!")

