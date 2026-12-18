"""
Central Configuration File
==========================
All crop names, disease class labels, model filenames, scaler constants,
and environment-based settings live in this single file so they are easy
to inspect, explain, and keep consistent with model training.
"""

import os
import tempfile
from dotenv import load_dotenv

# Load environment variables from .env files during local development.
# On Vercel, environment variables are injected automatically by the platform.
load_dotenv()

# Base paths
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BACKEND_DIR, "models")
LOCAL_DISEASE_MODELS_DIR = os.path.join(MODELS_DIR, "disease")
CROP_MODEL_PATH = os.path.join(MODELS_DIR, "crop_trees.npz")

# Vercel's deployment filesystem is read-only, except /tmp.
# tempfile.gettempdir() resolves to "/tmp" on Linux/Vercel and %TEMP% on Windows.
TMP_MODELS_DIR = os.path.join(tempfile.gettempdir(), "models")

# Base URL for downloading *_resnet50.tflite files from Hugging Face.
# Example: https://huggingface.co/<username>/smart-agriculture-models/resolve/main/disease
MODEL_REPO_URL = os.getenv("MODEL_REPO_URL", "").strip().rstrip("/")

# Gemini API key for the farming chatbot
GEMINI_API_KEY = "".join(os.getenv("GEMINI_API_KEY", "").split())

# Allowed CORS origins (comma-separated). Defaults to "*" for local/testing convenience.
raw_cors = os.getenv("CORS_ORIGINS", "*")
CORS_ORIGINS = [origin.strip() for origin in raw_cors.split(",") if origin.strip()] or ["*"]

# Disease detection settings (must match training!)
IMAGE_SIZE = (224, 224)
CONFIDENCE_THRESHOLD = float(os.getenv("DISEASE_CONFIDENCE_THRESHOLD", "0.60"))
MAX_IMAGE_SIZE_BYTES = int(os.getenv("MAX_IMAGE_SIZE_BYTES", str(4_500_000)))  # ~4.5 MB Vercel limit

# Stage-1 Crop Gatekeeper (optional MobileNetV2 router model to catch wrong-crop uploads)
GATEKEEPER_MODEL_FILE = "crop_gatekeeper.tflite"
GATEKEEPER_THRESHOLD = float(os.getenv("GATEKEEPER_THRESHOLD", "0.70"))

# StandardScaler parameters saved from crop_scaler.pkl (mean and std per feature).
# Keeping these 7 pairs here avoids bundling scikit-learn + scipy (~168 MB) on Vercel.
CROP_FEATURE_NAMES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
CROP_SCALER_MEAN = [
    50.54772727,
    53.33977273,
    48.14318182,
    25.60940920,
    71.41676188,
    6.47383024,
    103.45158990,
]
CROP_SCALER_SCALE = [
    36.85234659,
    32.93825849,
    50.69439362,
    5.07892764,
    22.27449743,
    0.78306787,
    54.97698970,
]

# All 13 supported crops for leaf disease detection.
# The "labels" list for each crop matches the exact LabelEncoder class order from training.
DISEASE_CROPS = {
    "apple": {
        "name": "Apple",
        "tflite": "apple_resnet50.tflite",
        "labels": [
            "Alternaria leaf spot",
            "Brown spot",
            "Gray spot",
            "Healthy leaf",
            "Rust",
        ],
    },
    "black_gram_leaf": {
        "name": "Black Gram",
        "tflite": "black_gram_leaf_resnet50.tflite",
        "labels": [
            "Cercospora leaf spot",
            "Healthy",
            "Insect",
            "Leaf Crinkle",
            "Yellow Mosaic",
        ],
    },
    "coconut": {
        "name": "Coconut",
        "tflite": "coconut_resnet50.tflite",
        "labels": [
            "Bud Root Dropping",
            "Bud Rot",
            "Gray Leaf Spot",
            "Leaf Rot",
            "Stem Bleeding",
        ],
    },
    "coffee": {
        "name": "Coffee",
        "tflite": "coffee_resnet50.tflite",
        "labels": [
            "Cerscospora",
            "Healthy",
            "Leaf rust",
            "Miner",
            "Phoma",
        ],
    },
    "grapes": {
        "name": "Grapes",
        "tflite": "grapes_resnet50.tflite",
        "labels": [
            "Bacterial Leaf Spot",
            "Downy Mildew",
            "Healthy Leaves",
            "Powdery Mildew",
        ],
    },
    "jute": {
        "name": "Jute",
        "tflite": "jute_resnet50.tflite",
        "labels": [
            "Cescospora Leaf Spot",
            "Golden Mosaic",
            "Healthy Leaf",
        ],
    },
    "maize": {
        "name": "Maize",
        "tflite": "maize_resnet50.tflite",
        "labels": [
            "Blight",
            "Common_Rust",
            "Gray_Leaf_Spot",
            "Healthy",
        ],
    },
    "mango": {
        "name": "Mango",
        "tflite": "mango_resnet50.tflite",
        "labels": [
            "Alternaria",
            "Anthracnose",
            "Black Mould Rot",
            "Healthy",
            "Stem and Rot",
            "Stem end Rot",
        ],
    },
    "orange": {
        "name": "Orange",
        "tflite": "orange_resnet50.tflite",
        "labels": [
            "blackspot",
            "canker",
            "fresh",
            "grenning",
        ],
    },
    "pigonpea": {
        "name": "Pigeon Pea",
        "tflite": "pigonpea_resnet50.tflite",
        "labels": [
            "Healthy",
            "Leaf_Spot",
            "Leaf_webber",
            "Sterilic_mosaic",
        ],
    },
    "plant_wild": {
        "name": "Wild Plant",
        "tflite": "plant_wild_resnet50.tflite",
        "labels": [
            "apple black rot", "apple leaf", "apple mosaic virus", "apple rust", "apple scab",
            "banana leaf", "banana panama disease", "basil downy mildew", "basil leaf",
            "bean halo blight", "bean leaf", "bean mosaic virus", "bean rust",
            "bell pepper leaf", "bell pepper leaf spot", "blueberry leaf", "blueberry rust",
            "broccoli downy mildew", "broccoli leaf", "cabbage alternaria leaf spot", "cabbage leaf",
            "carrot cavity spot", "cauliflower alternaria leaf spot", "cauliflower leaf",
            "celery anthracnose", "celery early blight", "celery leaf",
            "cherry leaf", "cherry leaf spot", "cherry powdery mildew",
            "citrus canker", "citrus greening disease", "coffee leaf", "coffee leaf rust",
            "corn gray leaf spot", "corn leaf", "corn northern leaf blight", "corn rust", "corn smut",
            "cucumber angular leaf spot", "cucumber bacterial wilt", "cucumber leaf", "cucumber powdery mildew",
            "eggplant cercospora leaf spot", "eggplant leaf", "garlic leaf", "garlic leaf blight", "garlic rust",
            "ginger leaf", "ginger leaf spot", "ginger sheath blight",
            "grape black rot", "grape downy mildew", "grape leaf", "grape leaf spot", "grapevine leafroll disease",
            "lettuce downy mildew", "lettuce leaf", "lettuce mosaic virus",
            "maple leaf", "maple tar spot", "peach leaf", "peach leaf curl",
            "plum leaf", "plum pocket disease", "potato early blight", "potato late blight", "potato leaf",
            "raspberry leaf", "rice blast", "rice leaf", "rice sheath blight",
            "soybean leaf", "squash leaf", "squash powdery mildew",
            "strawberry anthracnose", "strawberry leaf", "strawberry leaf scorch",
            "tobacco leaf", "tobacco mosaic virus",
            "tomato bacterial leaf spot", "tomato early blight", "tomato late blight",
            "tomato leaf", "tomato leaf mold", "tomato mosaic virus",
            "tomato septoria leaf spot", "tomato yellow leaf curl virus",
            "zucchini yellow mosaic virus",
        ],
    },
    "rice": {
        "name": "Rice",
        "tflite": "rice_resnet50.tflite",
        "labels": [
            "BrownSpot",
            "Healthy",
            "Hispa",
            "LeafBlast",
        ],
    },
    "watermelon": {
        "name": "Watermelon",
        "tflite": "watermelon_resnet50.tflite",
        "labels": [
            "Anthracnose",
            "Downy_Mildew",
            "Healthy",
            "Mosaic_Virus",
        ],
    },
}
