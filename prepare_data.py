
import cv2
import os
import numpy as np

dataset_path = "dataset"

categories = [
    "fist",
    "open_palm",
    "pointing",
    "thumbs_up",
    "victory"
]

X = []
y = []

for label, category in enumerate(categories):

    folder_path = os.path.join(dataset_path, category)

    for image_name in os.listdir(folder_path):

        image_path = os.path.join(folder_path, image_name)

        image = cv2.imread(image_path)

        if image is None:
            continue

        image = cv2.resize(image, (64, 64))

        X.append(image)
        y.append(label)

X = np.array(X, dtype="float32")
y = np.array(y)

X = X / 255.0

print("Images shape:", X.shape)
print("Labels shape:", y.shape)
print("Total images:", len(X))

np.savez("gesture_data.npz", X=X, y=y)

print("New dataset saved successfully!")
