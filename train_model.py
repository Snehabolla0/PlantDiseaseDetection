import tensorflow as tf
from tensorflow.keras.preprocessing import image_dataset_from_directory
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras import layers, models

# -----------------------------
# Dataset Paths
# -----------------------------
TRAIN_PATH = "dataset/PlantVillage/train"
VAL_PATH = "dataset/PlantVillage/val"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32

# -----------------------------
# Load Dataset
# -----------------------------
train_dataset = image_dataset_from_directory(
    TRAIN_PATH,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE
)

validation_dataset = image_dataset_from_directory(
    VAL_PATH,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE
)

class_names = train_dataset.class_names
NUM_CLASSES = len(class_names)

print("Classes:", class_names)
print("Total Classes:", NUM_CLASSES)

# -----------------------------
# Improve Performance
# -----------------------------
AUTOTUNE = tf.data.AUTOTUNE

train_dataset = train_dataset.prefetch(AUTOTUNE)
validation_dataset = validation_dataset.prefetch(AUTOTUNE)

# -----------------------------
# Load MobileNetV2
# -----------------------------
base_model = MobileNetV2(
    weights="imagenet",
    include_top=False,
    input_shape=(224, 224, 3)
)

# Freeze pretrained layers
base_model.trainable = False

# -----------------------------
# Build Final Model
# -----------------------------
model = models.Sequential([
    base_model,

    layers.GlobalAveragePooling2D(),

    layers.Dropout(0.3),

    layers.Dense(
        NUM_CLASSES,
        activation="softmax"
    )
])

# -----------------------------
# Compile Model
# -----------------------------
model.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

# -----------------------------
# Display Model
# -----------------------------
model.summary()
# -----------------------------
# Train Model
# -----------------------------

EPOCHS = 5

history = model.fit(
    train_dataset,
    validation_data=validation_dataset,
    epochs=EPOCHS
)

# -----------------------------
# Save Model
# -----------------------------

model.save("models/plant_disease_model.keras")

print("\n====================================")
print("✅ Model Trained Successfully!")
print("✅ Model Saved Successfully!")
print("====================================")