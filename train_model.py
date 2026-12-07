
import numpy as np
import tensorflow as tf
from sklearn.model_selection import train_test_split
from tensorflow.keras import layers, models

print("===== HAND GESTURE CNN TRAINING =====")

# 1. Load dataset
data = np.load("gesture_data.npz")

X = data["X"].astype("float32")
y = data["y"].astype("int32")

print("Images shape:", X.shape)
print("Labels shape:", y.shape)

# 2. Normalize images
if X.max() > 1:
    X = X / 255.0

print("Image normalization completed!")

# 3. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Training images:", len(X_train))
print("Testing images:", len(X_test))

# 4. Build CNN model
model = models.Sequential([
    layers.Input(shape=(64, 64, 3)),
    layers.Conv2D(32, (3, 3), activation="relu"),
    layers.MaxPooling2D((2, 2)),
    layers.Conv2D(64, (3, 3), activation="relu"),
    layers.MaxPooling2D((2, 2)),
    layers.Flatten(),
    layers.Dense(128, activation="relu"),
    layers.Dropout(0.3),
    layers.Dense(5, activation="softmax")
])

# 5. Compile model
model.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

model.summary()

# 6. Train model
print("\nStarting CNN training...")

history = model.fit(
    X_train,
    y_train,
    epochs=25,
    batch_size=8,
    validation_split=0.2,
    verbose=1
)

# 7. Evaluate model
print("\nEvaluating model...")

loss, accuracy = model.evaluate(X_test, y_test, verbose=1)

print("\nTest Loss:", loss)
print("Test Accuracy:", round(accuracy * 100, 2), "%")

# 8. Save model
model.save("hand_gesture_model.keras")

print("\nModel saved successfully!")
print("===== TRAINING FINISHED =====")
