# Smart Agriculture Assistant — Interview Guide

Everything here comes directly from the project's actual code, notebooks, and training reports. Any number not recorded in the saved outputs is marked `TODO` so you can fill it from your own logs.

---

## a) 30-Second Pitch & 2-Minute Explanation

### 30-Second Pitch
> "I built the **Smart Agriculture Assistant**, an end-to-end AI web app for farmers with three modules: a **CatBoost** crop recommender (`99.77%` test accuracy across 22 crops), **ResNet50** plant leaf disease classifiers across 13 crops converted to **TFLite** for lightweight inference, and a context-aware **Gemini** farming chatbot. To deploy the entire React + FastAPI app cleanly on Vercel serverless, I moved the 13 TFLite models to Hugging Face, replaced TensorFlow with `ai-edge-litert`, and added lazy `/tmp/models` caching plus client-side image compression."

### 2-Minute Explanation
> "Farmers often need three things in one place: what crop suits their soil, what disease is attacking a leaf, and practical follow-up advice.
>
> For **Crop Recommendation**, I compared 8 ML models on a balanced 2,200-sample dataset (N, P, K, temperature, humidity, pH, rainfall across 22 crops). Baseline **CatBoost** achieved `99.77%` accuracy on the 440-sample test split, so I kept it with `StandardScaler` normalization.
>
> For **Leaf Disease Detection**, I trained per-crop **ResNet50** transfer-learning models across 13 crop datasets—first training only the classification head (baseline), then fine-tuning the top 30 ResNet50 layers with a low learning rate (`1e-5`). I exported those models to `.tflite` (~23 MB each instead of ~200 MB `.keras`).
>
> For **Deployment on Vercel**, bundling 13 models (~300 MB of `.tflite` files) and full TensorFlow (>400 MB) inside a serverless function wasn't practical. So I separated model weights onto Hugging Face Hub, used `ai-edge-litert` instead of TensorFlow, and wrote a lazy loader in `backend/utils/model_loader.py` that downloads only the requested crop's `.tflite` file into `/tmp/models` on its first request and caches the interpreter in a Python dictionary. The React frontend compresses uploaded photos to max `1024px` JPEG in the browser so uploads stay well under Vercel's ~4.5 MB request body limit. Finally, any prediction can be sent straight into the Gemini chatbot as active context."

---

## b) Architecture in Simple Words

1. **One Vercel Project (`vercel.json`)**:
   - All normal page URLs serve the static **React + Vite** app built into `frontend/dist`.
   - Any request starting with `/api/` is forwarded to **`api/index.py`**, which exports our **FastAPI** app (`backend/main.py`).
2. **Backend Modules (`backend/`)**:
   - `config.py`: One file holding crop names, exact training class labels, `StandardScaler` constants, and environment variables.
   - `routes/`: Thin HTTP endpoints (`health.py`, `crop.py`, `disease.py`, `chat.py`).
   - `services/`: Business logic (`crop_service.py`, `disease_service.py`, `chat_service.py`, `treatments.py`).
   - `utils/model_loader.py`: Lazy `.tflite` downloader + `/tmp/models` cache + in-memory interpreter dict.
3. **External Model Storage**:
   - Only `crop_trees.npz` (`1.95 MB`, the exported CatBoost oblivious trees) lives inside the repo.
   - The 13 `*_resnet50.tflite` files (~23 MB each) live on Hugging Face and are fetched on demand.

---

## c) Disease Prediction Flow (Step by Step)

1. **Upload & Browser Resize (`frontend/src/components/DiseaseTab.jsx`)**:
   - User picks one of 13 crops and selects/captures a leaf photo (JPG/PNG/WEBP).
   - HTML5 `<canvas>` resizes the image to max `1024px` on its longest edge and compresses it as JPEG (`quality = 0.85`, dropping to `768px / 0.72` if still > 4 MB) so the upload stays under Vercel's ~4.5 MB body limit.
2. **API Request (`frontend/src/api.js` -> `backend/routes/disease.py`)**:
   - Frontend sends `POST /api/disease/predict` as `multipart/form-data` with `file` and `crop_name`.
   - Route validates the file type and passes the raw bytes to `predict_disease()`.
3. **Image Preprocessing (`backend/services/disease_service.py`)**:
   - Pillow decodes and verifies the image, converts it to 3-channel `RGB`, resizes it to `(224, 224)` with `BILINEAR`, converts to `float32`, and divides by `255.0` -> tensor shape `(1, 224, 224, 3)` in `[0.0, 1.0]`.
4. **Lazy Model Load + TFLite Inference (`backend/utils/model_loader.py`)**:
   - Checks `_INTERPRETER_CACHE[crop_key]`. If missing, checks `/tmp/models/<crop>_resnet50.tflite` (or local `backend/models/disease/`), downloads it from `MODEL_REPO_URL` if missing, initializes `ai_edge_litert.interpreter.Interpreter`, allocates tensors, and caches it in `_INTERPRETER_CACHE`.
   - Runs `interpreter.set_tensor(...)`, `interpreter.invoke()`, and reads softmax probabilities.
5. **Label Mapping, Confidence Check & Remedies**:
   - Maps top-3 indices using `DISEASE_CROPS[crop_key]["labels"]` from `backend/config.py`.
   - If top probability `< 0.60` (`60%`), marks `is_uncertain = True` and asks for a clearer photo instead of guessing.
   - Otherwise looks up organic, chemical, and prevention advice in `backend/services/treatments.py` and returns JSON to `ResultCard.jsx`.

---

## d) Key ML & Cloud Concepts (Simple Explanations)

- **Why ResNet50 and Transfer Learning?**
  - Training a deep CNN from scratch needs huge datasets and days of GPU time. **ResNet50** pretrained on ImageNet already knows edges, textures, spots, and color gradients, and its residual skip connections prevent vanishing gradients in deep layers. We reused those learned visual features and only trained a small head (`GlobalAveragePooling2D -> Dropout(0.3) -> Dense softmax`) for leaf diseases.
- **Baseline vs. Fine-Tuned Models:**
  - **Baseline:** Freeze all `ResNet50` layers (`trainable = False`) and train only the new classifier head at `lr = 0.001` so random head weights don't destroy pretrained ImageNet filters.
  - **Fine-tuned:** Unfreeze the top 30 layers of `ResNet50` (`resnet_base.layers[:-30]` stay frozen) and retrain with a very small learning rate (`1e-5`) so deeper convolutional filters adapt specifically to leaf lesions without overfitting.
- **Why TFLite (`*_resnet50.tflite`)?**
  - The `.keras` fine-tuned models are ~200 MB each (they store training-side graph/optimizer metadata) and require full TensorFlow (>400 MB). Converting to `.tflite` shrinks each model to ~23 MB and lets us run inference with `ai-edge-litert` (~20 MB wheel) instead of TensorFlow.
- **Why Host Models on Hugging Face Instead of Git/Vercel?**
  - GitHub blocks files > 100 MB (our `.keras` models are ~90–210 MB, and 13 `.tflite` files total ~300 MB), and serverless platforms have strict bundle size limits. Hosting `.tflite` files on Hugging Face keeps our Git repo tiny and lets the backend fetch only the model a user actually needs.
- **Why Vercel Serverless & Its Limits:**
  - Deploying frontend + FastAPI in one Vercel project avoids cross-origin issues and keeps hosting free/simple. The trade-offs are:
    1. **Bundle size limit** (traditionally 250 MB / 500 MB for Python functions) -> solved by removing `tensorflow`, `pandas`, and `scikit-learn` at runtime and using `ai-edge-litert` + external Hugging Face models.
    2. **Cold starts** -> solved by lazy-loading models on request instead of at import time, plus caching interpreters in a dict and `.tflite` files in `/tmp/models` across warm invocations.
    3. **~4.5 MB request body limit** -> solved by resizing leaf photos client-side to max `1024px` JPEG before upload.

---

## e) How Crop Recommendation & the Chatbot Work (From Code)

### Crop Recommendation (`backend/services/crop_service.py`)
- Trained on `ml/data/Crop_recommendation.csv`: **2,200 rows**, **22 crops** (100 samples each), 7 features (`N, P, K, temperature, humidity, ph, rainfall`), 80/20 stratified split (1,760 train / 440 test).
- **Why CatBoost:** In `crop_models.ipynb`, Baseline CatBoost reached **99.77%** test accuracy (`99.77%` weighted F1), beating Random Forest (`99.55%`), XGBoost (`99.09%`), LightGBM (`98.86%`), SVM (`98.41%`), Decision Tree (`97.95%`), KNN (`97.95%`), and Logistic Regression (`97.27%`).
- **Runtime inference:** Loads `crop_trees.npz` (`1.95 MB`, exported from `crop_model.pkl`) lazily once, applies exact `StandardScaler` math `(x - mean) / scale` using the saved `mean_` and `scale_` arrays in `backend/config.py`, evaluates the 1,000 depth-6 symmetric trees in ~10 lines of NumPy (`max_prob_diff = 3.1e-6`, `0` mismatches vs `catboost`), and returns `recommended_crop` + `confidence`.

### Agriculture Chatbot (`backend/services/chat_service.py`)
- Uses the `google-genai` SDK with a system prompt (`BASE_SYSTEM_PROMPT`) enforcing **agriculture-only** replies (politely refuses off-topic questions like coding or sports, keeps answers concise at temperature `0.3`).
- **Context Injection:** When a user clicks *"Ask Chatbot"* from a Crop or Disease result card, `App.jsx` saves `predictionContext` (`type`, `plant`/`crop`, `disease`, `confidence`, or soil inputs) and sends it with `POST /api/chat`. `build_system_prompt()` appends that context to Gemini's `system_instruction` so follow-ups like *"How do I treat this?"* know the exact crop and disease.
- **Model Fallback Loop:** Tries `CANDIDATE_MODELS` (`gemini-3.5-flash-lite`, `gemini-flash-lite-latest`, `gemini-3.8-flash`) in order so temporary 503/rate errors fall back gracefully.

---

## f) Challenges Faced & How They Were Solved

1. **Preprocessing Mismatch Causing Wrong Predictions:**
   - *Problem:* Passing raw `[0, 255]` pixels or calling `ResNet50.preprocess_input()` manually in the backend gave wrong predictions.
   - *Root Cause & Fix:* Checking `disease_model.ipynb` (`build_resnet50`) showed that `layers.Rescaling(scale=255.0)` and `layers.Lambda(preprocess_input)` were saved **inside** the model graph, and the training pipeline (`disease_preprocessing.py`) fed images normalized to `[0.0, 1.0]` (`pixel / 255.0`). Keeping `RGB -> 224x224 BILINEAR -> / 255.0` fixed predictions (`Apple Healthy leaf` verified at `98.14%`).
2. **Vercel 500 MB `[LAMBDA_SIZE_EXCEEDED]` (703.70 MB) & TensorFlow Limits:**
   - *Problem:* 33 `.keras` files (~4.0 GB) + TensorFlow (>400 MB) could not fit on Vercel, and even after switching to `ai-edge-litert`, `catboost` pulled in `matplotlib`, `scipy`, `pandas`, `plotly`, and `graphviz`, hitting **703.70 MB** (`> 500 MB` Vercel limit).
   - *Fix:* Hosted the 13 `*_resnet50.tflite` files (~23 MB each) on Hugging Face, switched runtime to `ai-edge-litert`, stored class labels & `StandardScaler` constants in `backend/config.py`, and exported CatBoost's 1,000 depth-6 oblivious trees into a `1.95 MB` NumPy archive (`crop_trees.npz`) evaluated in pure NumPy. That removed `catboost`, `matplotlib`, `scipy`, `pandas`, `plotly`, `graphviz`, and `scikit-learn` completely!
3. **Moving from Render to Vercel Serverless:**
   - *Problem:* Render's 512 MB RAM free tier had slow 45–60s spin-ups and required downloading ~210 MB `.keras` models + single-model eviction. Vercel has a read-only filesystem (except `/tmp`), a ~4.5 MB request payload limit, and a cold-start/timeout budget.
   - *Fix:* Combined frontend + backend into one Vercel project (`vercel.json` + `api/index.py`), added client-side `1024px` JPEG compression, cached downloaded `.tflite` files in `/tmp/models`, cached interpreters in a dict, and set `maxDuration: 60`.

---

## g) 25 Likely Interview Questions & Short Answers

1. **Why did you build separate per-crop disease models instead of one giant 100+ class model?**
   Separating by crop reduces class confusion across unrelated plants and keeps each `.tflite` file small (~23 MB), though I also trained a `plant_wild` multi-species model (89 classes, `57.92%` accuracy—showing why crop-specific models like Apple `96.76%` and Coconut `99.77%` perform much better).
2. **What is Transfer Learning and why did you use ResNet50?**
   Transfer learning reuses weights pretrained on ImageNet instead of training from scratch on small farm datasets. ResNet50 uses residual skip connections so deep layers train cleanly without vanishing gradients.
3. **What is the difference between your baseline and fine-tuned ResNet50 models?**
   Baseline froze the entire ResNet50 backbone (`lr=0.001`) to train only the new head. Fine-tuning unfroze the last 30 layers at `lr=1e-5` so top convolutional filters adapt to leaf symptoms.
4. **Why did fine-tuning slightly improve some crops (Watermelon `99.23% -> 99.90%`, Maize `93.32% -> 94.12%`) while Apple stayed higher at baseline (`97.17% -> 96.76%`)?**
   Small datasets (Apple had 1,148 train images vs. Watermelon's 4,851) can slightly overfit when unfreezing deeper layers, which is why comparing baseline vs. fine-tuned on a held-out test set matters.
5. **Why is `rice` accuracy (`63.90%`) and `plant_wild` (`57.92%`) lower than `coffee` (`99.99%`)?**
   `coffee` has 40,984 training images for 5 classes; `rice` had only 1,600 training images evaluated against a larger 3,355-image test set, and `plant_wild` had 89 fine-grained classes.
6. **What happens when the model isn't sure about a leaf image?**
   `predict_disease()` checks a `0.60` (`60%`) confidence threshold. Below 60%, it returns `is_uncertain = True` and advises taking a clearer photo instead of recommending wrong chemical sprays.
7. **Walk me through your image preprocessing step by step.**
   Decode & verify with Pillow -> convert to `RGB` -> resize to `224x224` (`BILINEAR`) -> `float32` -> divide by `255.0` -> expand batch dim to `(1, 224, 224, 3)`.
8. **Why didn't you call `resnet50.preprocess_input()` in the backend?**
   Because `Rescaling(255.0)` and `preprocess_input` were baked as layers inside the Keras model before TFLite export. Calling it again in the backend would double-preprocess the pixels.
9. **What is TFLite / LiteRT and why use `ai-edge-litert` instead of TensorFlow?**
   TFLite converts Keras SavedModels into a compact flatbuffer format optimized for fast CPU inference. `ai-edge-litert` runs `.tflite` models in ~20 MB instead of installing >400 MB of TensorFlow.
10. **Does TFLite conversion change predictions compared to Keras?**
    This project uses standard float32 TFLite export (not aggressive int8 quantization), so outputs match the Keras float32 model closely. *(Note: `TODO` verify exact Keras vs TFLite delta across all 13 crops if asked.)*
11. **Why did you use CatBoost for crop recommendation?**
    Among 8 algorithms tested on `Crop_recommendation.csv`, CatBoost achieved the highest test accuracy (`99.77%`), beating Random Forest (`99.55%`) and XGBoost (`99.09%`).
12. **Why did baseline CatBoost beat Optuna-tuned CatBoost (`99.77%` vs `99.09%`)?**
    Optuna used 3-fold CV over 30 trials searching constrained ranges; on a clean, well-separated 2,200-row dataset, CatBoost's default hyperparameters already generalized near-optimally.
13. **How do you scale features in `crop_service.py` without `scikit-learn`?**
    `StandardScaler` just computes `(x - mean) / std`. Storing the 7 `mean_` and 7 `scale_` values from `crop_scaler.pkl` in `config.py` gives identical (`0.0` difference) scaling without bundling `scikit-learn` + `scipy` (~168 MB).
14. **Why store `N, P, K, temperature, humidity, ph, rainfall` in a specific order?**
    Tree models expect features in the exact column order used during `fit()`; `crop_service.py` builds the NumPy array in that exact order.
15. **How does your backend avoid loading 13 models at startup?**
    `utils/model_loader.py` loads lazily on the first request for a crop, caches the `.tflite` file in `/tmp/models`, and caches the `Interpreter` in a dict.
16. **Why `/tmp/models` specifically on Vercel?**
    In serverless environments, the deployment directory is read-only at runtime; `/tmp` is the only writable scratch directory that persists across warm invocations of the same container.
17. **What happens if two users request the same uncached crop at the exact same millisecond?**
    `_cache_lock` (`threading.Lock`) serializes the download/load and double-checks `_INTERPRETER_CACHE` inside the lock so the file isn't downloaded twice.
18. **How did you handle Vercel's ~4.5 MB request body limit for leaf images?**
    `DiseaseTab.jsx` uses an HTML5 `<canvas>` to resize photos to max `1024px` JPEG before upload, shrinking multi-megabyte smartphone photos to tens/hundreds of KB.
19. **Why deploy frontend and backend in a single Vercel project?**
    `vercel.json` serves `frontend/dist` and rewrites `/api/*` to `api/index.py`, giving relative `/api/...` calls with zero CORS issues in production.
20. **How does the Gemini chatbot know what crop or disease the user just detected?**
    `App.jsx` stores `predictionContext` when the user clicks *"Ask Chatbot"* on a result card and sends it to `/api/chat`, where `build_system_prompt()` injects it into Gemini's `system_instruction`.
21. **How do you prevent the chatbot from answering off-topic questions?**
    Via strict rules in `BASE_SYSTEM_PROMPT` instructing Gemini to answer only farming/agronomy questions and politely decline off-topic queries, plus a low `temperature=0.3`.
22. **Why does `chat_service.py` loop over `CANDIDATE_MODELS`?**
    If the primary Gemini model hits a temporary 503/capacity spike, it automatically falls back to the next model in the list, while immediately returning on invalid API key errors.
23. **How do you keep API keys safe?**
    Secrets live in `.env` (gitignored) locally and in Vercel Environment Variables in production. Only `.env.example` templates are committed.
24. **Why are `maxDuration: 60` and `run_in_threadpool` used?**
    `maxDuration: 60` gives Vercel enough time on a cold start to download a 23 MB `.tflite` model; `run_in_threadpool` runs synchronous ML/API calls off FastAPI's async event loop so requests don't block.
25. **What would you improve next?**
    1. Add an automated leaf-vs-non-leaf (out-of-distribution) detector so uploading a random object isn't forced into disease classes.
    2. Collect more rice and wild-plant field images (different lighting/angles) to raise `rice` (`63.90%`) and `plant_wild` (`57.92%`) accuracy.
    3. Export `crop_model.pkl` or evaluate smaller tree sizes to shrink the Vercel Python bundle even further and speed up cold starts.
    4. Add unit/integration tests in CI (GitHub Actions) and optional user feedback logging to improve treatment advice.

---

## Verified Training Facts & TODOs

### Facts Verified Directly in This Repo
- **Crop dataset (`crop_recommendation.ipynb`):** 2,200 rows, 22 crops (100 samples each), 80/20 split (1,760 train / 440 test).
- **Crop models (`crop_models.ipynb`):** CatBoost `99.77%` (`100.00%` train, `99.77%` weighted F1), Random Forest `99.55%`, XGBoost `99.09%`, LightGBM `98.86%` (`99.32%` tuned), SVM `98.41%`, KNN `97.95%`, Decision Tree `97.95%`, Logistic Regression `97.27%`.
- **Disease models (`disease_resnet50_summary.csv` & `mango_resnet50_finetuned_metrics.csv`):**
  - `coffee`: `99.99%` fine-tuned (5 classes, 40,984/8,782/8,783)
  - `Watermelon`: `99.23%` baseline / `99.90%` fine-tuned (4 classes, 4,851/1,039/1,040)
  - `Coconut`: `99.77%` (5 classes, 4,058/870/870)
  - `Black Gram Leaf`: `97.03%` / `97.19%` (5 classes, 2,826/606/606)
  - `grapes`: `95.60%` / `96.82%` (4 classes, 1,908/409/409)
  - `apple`: `97.17%` / `96.76%` (5 classes, 1,148/246/247)
  - `orange`: `93.94%` / `94.95%` (4 classes, 842/149/99)
  - `maize`: `93.32%` / `94.12%` (4 classes, 2,931/628/629)
  - `mango`: `87.06%` baseline / `92.94%` fine-tuned overall accuracy (6 classes, 1,190/255/255)
  - `pigonpea`: `81.51%` (4 classes, 681/146/146)
  - `jute`: `84.06%` / `81.16%` (3 classes, 644/138/138)
  - `rice`: `59.82%` / `63.90%` (4 classes, 1,600/492/3,355)
  - `plant wild`: `54.98%` / `57.92%` (89 classes, 13,045/1,768/3,567)

*(Total combined metadata across all 13 datasets: 112,380 images. On Mango, MobileNetV2 scored 82.35% baseline / 83.14% fine-tuned, EfficientNetB0 scored 82.35%, and ResNet50 scored 87.06% baseline / 92.94% fine-tuned.)*

### TODOs to Fill After Deployment
- **Live Vercel URL (deployed & verified):** https://smart-agriculture-assistant-sepia.vercel.app
- **Hugging Face `MODEL_REPO_URL` (uploaded & ready):** `https://huggingface.co/DhruvKatharotiya/smart-agriculture-models/resolve/main/disease`
- `TODO`: Capture UI screenshots (`CropTab`, `DiseaseTab`, `ChatTab`) and link them in `README.md`.
- `TODO`: Record your exact **deployed Vercel Python function size** from the Vercel build logs (`VERCEL_ANALYZE_BUILD_OUTPUT=1`) if needed.
