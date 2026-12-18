# Smart Agriculture Assistant

An end-to-end AI decision-support web application for farmers and agronomists. It combines tabular machine learning for crop recommendation, fine-tuned ResNet50 TFLite models for plant leaf disease detection, and a farming-focused Google Gemini chatbot—deployed together as a single Vercel project.

- **Live Demo:** https://smart-agriculture-assistant-sepia.vercel.app
- **GitHub Repository:** https://github.com/dhruv2201p/smart-agriculture-assistant
- **Model Weights (Hugging Face):** https://huggingface.co/DhruvKatharotiya/smart-agriculture-models
- **Screenshots:** `TODO: add screenshots (Crop Tab, Disease Diagnosis, Chatbot) in docs/screenshots/`

---

## Features

| Module | What It Does | Model / Tech |
|---|---|---|
| **Crop Recommendation** | Takes 7 soil & weather inputs (`N`, `P`, `K`, `temperature`, `humidity`, `pH`, `rainfall`) and recommends the best crop out of 22 classes | Trained CatBoost trees (`crop_trees.npz`, 1.95 MB) evaluated in NumPy + `StandardScaler` constants |
| **Leaf Disease Diagnosis** | Classifies leaf photos across 13 crops with top-3 predictions, 60% uncertainty check, and organic/chemical/preventive advice | ResNet50 transfer-learning `.tflite` models via `ai-edge-litert` |
| **Agriculture Chatbot** | Answers farming-only questions and automatically receives the user's latest crop or disease prediction as context | Google Gemini (`google-genai` SDK) |
| **Client-Side Compression** | Resizes leaf photos to max `1024px` JPEG in the browser before upload so requests stay well under Vercel's `4.5 MB` payload limit | HTML5 Canvas API |

---

## Architecture

```mermaid
flowchart LR
    U[User Browser / Mobile] -->|"Static React SPA"| FE[Frontend: React + Vite]
    U -->|"Resize leaf photo <= 1024px JPEG"| FE
    FE -->|"Relative /api/* requests"| V["Vercel Serverless (api/index.py -> FastAPI)"]
    V -->|"/api/crop/predict"| C[CatBoost Crop Model]
    V -->|"/api/disease/predict"| D[Disease Service + ai-edge-litert]
    D -->|"1st request per crop: download .tflite"| HF[(Hugging Face Model Repo)]
    D -->|"Cache in /tmp/models + dict"| D
    V -->|"/api/chat"| G[Google Gemini API]
```

---

## Tech Stack

- **Frontend:** React 18, Vite 6, Lucide Icons, Vanilla CSS
- **Backend:** FastAPI, Uvicorn, Pydantic, NumPy, Pillow
- **ML Inference:** `ai-edge-litert` (LiteRT for `.tflite` ResNet50 models), NumPy (pure-NumPy CatBoost oblivious-tree inference)
- **LLM Chatbot:** Google GenAI SDK (`google-genai`)
- **Hosting:** Vercel (Frontend + Python Serverless API in one project), Hugging Face Hub (external `.tflite` model storage)

---

## Project Structure

```text
Smart_Agriculture_Assistant/
├── api/
│   └── index.py                  # Vercel Python entrypoint exporting FastAPI `app`
├── backend/
│   ├── config.py                 # Single config file: crops, labels, scaler constants, env vars
│   ├── main.py                   # FastAPI setup, CORS middleware, router registration
│   ├── routes/
│   │   ├── health.py             # GET /api/health, GET /api/disease/health
│   │   ├── crop.py               # POST /api/crop/predict
│   │   ├── disease.py            # GET /api/disease/crops, POST /api/disease/predict
│   │   └── chat.py               # POST /api/chat
│   ├── services/
│   │   ├── crop_service.py       # CatBoost inference + Z-score scaling
│   │   ├── disease_service.py    # 224x224 RGB /255.0 preprocessing + top-3 + confidence check
│   │   ├── chat_service.py       # Gemini prompt builder & fallback model loop
│   │   └── treatments.py         # Organic, chemical, and prevention advice lookup
│   ├── utils/
│   │   └── model_loader.py       # Lazy .tflite download to /tmp/models + interpreter dict cache
│   ├── models/
│   │   ├── crop_trees.npz        # Exported CatBoost oblivious trees (1.95 MB)
│   │   └── disease/.gitkeep      # Local .keras/.tflite files live here locally (gitignored)
│   ├── requirements.txt          # Lean runtime dependencies
│   └── test_api_local.py         # Local FastAPI endpoint test suite
├── frontend/
│   ├── src/
│   │   ├── api.js                # API client using relative `/api` paths
│   │   ├── App.jsx               # Tab navigation and prediction context state
│   │   └── components/           # CropTab, DiseaseTab, ChatTab, ResultCard, Header, BottomNav
│   ├── vite.config.js            # Proxies `/api` to `http://127.0.0.1:8000` in local dev
│   └── package.json
├── scripts/
│   └── upload_models_to_hf.py    # Uploads all 13 *_resnet50.tflite files to Hugging Face
├── docs/
│   └── INTERVIEW_GUIDE.md        # Interview preparation & architecture notes
├── ml/                           # Local training notebooks, preprocessing scripts, datasets (gitignored)
├── vercel.json                   # Builds frontend/dist and rewrites /api/* -> api/index.py
├── requirements.txt              # Root Python dependencies for Vercel
└── app.py                        # Single-command local dev launcher
```

---

## Environment Variables

Copy `.env.example` to `.env` (or `backend/.env`) for local runs, and configure these in **Vercel Project Settings -> Environment Variables**:

| Variable | Required | Purpose | Example |
|---|---|---|---|
| `GEMINI_API_KEY` | Yes (for chat) | Google AI Studio API key | `your_gemini_api_key_here` |
| `MODEL_REPO_URL` | Yes (on Vercel) | Base URL of `*_resnet50.tflite` files on Hugging Face | `https://huggingface.co/DhruvKatharotiya/smart-agriculture-models/resolve/main/disease` |
| `CORS_ORIGINS` | Optional | Comma-separated allowed origins (defaults to `*`) | `https://your-app.vercel.app` |
| `DISEASE_CONFIDENCE_THRESHOLD` | Optional | Threshold below which diagnosis is marked uncertain | `0.60` |
| `MAX_IMAGE_SIZE_BYTES` | Optional | Max upload bytes accepted by backend | `4500000` |
| `VITE_API_URL` | Optional | Leave empty for single-project relative `/api` | *(empty)* |
| `HF_TOKEN` | Local script only | Hugging Face write token used by `scripts/upload_models_to_hf.py` | `hf_...` |

---

## Run Locally

### 1. Backend
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r backend/requirements.txt
cp backend/.env.example backend/.env   # Add your GEMINI_API_KEY
uvicorn backend.main:app --reload --port 8000
```

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```
Open `http://127.0.0.1:5173`. Vite automatically forwards `/api/*` calls to `http://127.0.0.1:8000`.

### Single-Command Option
```bash
python app.py
```

---

## Deploy to Vercel (Single Project)

1. **Upload `.tflite` models to Hugging Face** (outside Git/Vercel):
   ```bash
   pip install huggingface-hub
   # PowerShell: $env:HF_TOKEN="hf_your_token"
   python scripts/upload_models_to_hf.py
   ```
   Copy the printed `MODEL_REPO_URL`.
2. **Push the clean repo to GitHub** (`git ls-files` contains no `.keras`, `.tflite`, or dataset files).
3. **Import into Vercel**:
   - Leave Root Directory as `.` (project root).
   - `vercel.json` builds `frontend/dist` and routes `/api/*` to `api/index.py` (`maxDuration: 60`).
   - Add `GEMINI_API_KEY` and `MODEL_REPO_URL` in Vercel Environment Variables.
4. **Deploy**:
   ```bash
   vercel --prod
   ```
