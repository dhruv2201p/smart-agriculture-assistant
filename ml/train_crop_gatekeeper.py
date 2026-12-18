"""
13-Crop Gatekeeper (Router) Model Trainer
=========================================
Trains a lightweight MobileNetV2 classifier to identify WHICH of the 13 crops
a leaf photo belongs to (Stage 1), before running the crop-specific ResNet50
disease model (Stage 2).

Why MobileNetV2?
- Much smaller (~9 MB .tflite) and faster on CPU than ResNet50 (~23 MB).
- Uses the exact same [0.0, 1.0] input range as our disease models because
  `Rescaling(255.0)` and `mobilenet_v2.preprocess_input` are baked inside.

Usage (from project root):
    .venv\\Scripts\\python.exe ml\\train_crop_gatekeeper.py
"""

import os
import sys
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METADATA_PATH = os.path.join(ROOT_DIR, "ml", "reports", "results", "disease_final_metadata.csv")
OUTPUT_TFLITE = os.path.join(ROOT_DIR, "backend", "models", "disease", "crop_gatekeeper.tflite")

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 8
MAX_TRAIN_PER_CROP = 600
MAX_EVAL_PER_CROP = 150
RANDOM_SEED = 42

# Maps Dataset names in disease_final_metadata.csv -> backend/config.py keys
DATASET_TO_KEY = {
    "apple": "apple",
    "Black Gram Leaf": "black_gram_leaf",
    "Coconut": "coconut",
    "coffee": "coffee",
    "grapes": "grapes",
    "jute": "jute",
    "maize": "maize",
    "mango": "mango",
    "orange": "orange",
    "pigonpea": "pigonpea",
    "plant wild": "plant_wild",
    "rice": "rice",
    "Watermelon": "watermelon",
}

# Alphabetical order of crop keys (must match GATEKEEPER_LABELS in backend/config.py)
CROP_KEYS = sorted(DATASET_TO_KEY.values())
KEY_TO_IDX = {k: i for i, k in enumerate(CROP_KEYS)}


def load_image(path, label):
    """Load, decode, resize to 224x224, and scale to [0.0, 1.0]."""
    img = tf.io.read_file(path)
    img = tf.image.decode_image(img, channels=3, expand_animations=False)
    img = tf.image.resize(img, IMAGE_SIZE)
    img = tf.cast(img, tf.float32) / 255.0
    return img, label


def make_dataset(df: pd.DataFrame, shuffle: bool = False) -> tf.data.Dataset:
    ds = tf.data.Dataset.from_tensor_slices((df["Path"].values, df["CropIdx"].values))
    if shuffle:
        ds = ds.shuffle(len(df), seed=RANDOM_SEED)
    ds = ds.map(load_image, num_parallel_calls=tf.data.AUTOTUNE)
    ds = ds.batch(BATCH_SIZE).prefetch(tf.data.AUTOTUNE)
    return ds


def sample_balanced(df: pd.DataFrame, split: str, max_per_crop: int) -> pd.DataFrame:
    sub = df[df["Split"] == split]
    parts = []
    for key in CROP_KEYS:
        crop_rows = sub[sub["CropKey"] == key]
        if len(crop_rows) > max_per_crop:
            crop_rows = crop_rows.sample(n=max_per_crop, random_state=RANDOM_SEED)
        parts.append(crop_rows)
    return pd.concat(parts, ignore_index=True)


def main():
    if not os.path.isfile(METADATA_PATH):
        print(f"[ERROR] Metadata file not found: {METADATA_PATH}")
        sys.exit(1)

    print("[*] Loading metadata...")
    df = pd.read_csv(METADATA_PATH)
    df["CropKey"] = df["Dataset"].map(DATASET_TO_KEY)
    df = df.dropna(subset=["CropKey"]).copy()
    df["CropIdx"] = df["CropKey"].map(KEY_TO_IDX).astype(np.int32)

    # Remap old absolute paths (e.g. OneDrive\...\data\plant\...) to this repo's ml/data/plant/
    local_plant_dir = os.path.join(ROOT_DIR, "ml", "data", "plant")
    def remap_path(old_path: str) -> str:
        marker = os.sep + "data" + os.sep + "plant" + os.sep
        if marker in old_path:
            rel = old_path.split(marker, 1)[1]
            return os.path.join(local_plant_dir, rel)
        return old_path

    df["Path"] = df["Path"].apply(remap_path)
    df = df[df["Path"].apply(os.path.isfile)].copy()

    train_df = sample_balanced(df, "train", MAX_TRAIN_PER_CROP)
    val_df = sample_balanced(df, "val", MAX_EVAL_PER_CROP)
    test_df = sample_balanced(df, "test", MAX_EVAL_PER_CROP)
    print(f"[*] Balanced splits -> train: {len(train_df)}, val: {len(val_df)}, test: {len(test_df)}")

    train_ds = make_dataset(train_df, shuffle=True)
    val_ds = make_dataset(val_df, shuffle=False)
    test_ds = make_dataset(test_df, shuffle=False)

    # Build MobileNetV2 with internal [0,1] -> [0,255] -> preprocess_input
    base_model = MobileNetV2(
        input_shape=(224, 224, 3),
        include_top=False,
        weights="imagenet",
    )
    base_model.trainable = False

    inputs = layers.Input(shape=(224, 224, 3), name="image_input")
    x = layers.RandomFlip("horizontal")(inputs)
    x = layers.RandomRotation(0.10)(x)
    x = layers.Rescaling(scale=255.0)(x)
    x = layers.Lambda(preprocess_input)(x)
    x = base_model(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(len(CROP_KEYS), activation="softmax")(x)

    model = models.Model(inputs, outputs, name="Crop_Gatekeeper_MobileNetV2")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )

    print("\n[*] Training Stage-1 Crop Gatekeeper...")
    model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=EPOCHS,
        callbacks=[
            tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=2, restore_best_weights=True)
        ],
    )

    loss, acc = model.evaluate(test_ds, verbose=0)
    print(f"\n[OK] Gatekeeper Test Accuracy: {acc * 100:.2f}% (loss={loss:.4f})")

    # Export to TFLite
    os.makedirs(os.path.dirname(OUTPUT_TFLITE), exist_ok=True)
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    tflite_bytes = converter.convert()
    with open(OUTPUT_TFLITE, "wb") as f:
        f.write(tflite_bytes)

    size_mb = os.path.getsize(OUTPUT_TFLITE) / (1024 * 1024)
    print(f"[OK] Saved {OUTPUT_TFLITE} ({size_mb:.1f} MB)")
    print("Next step: run `python scripts/upload_models_to_hf.py` to upload it to Hugging Face.")


if __name__ == "__main__":
    main()
