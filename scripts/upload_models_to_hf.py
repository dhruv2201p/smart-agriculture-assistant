"""
Upload TFLite Disease Models to Hugging Face Hub
=================================================
Uploads all 13 `*_resnet50.tflite` models (~23 MB each) from
`backend/models/disease/` into a Hugging Face model repository so they
stay outside Git and Vercel's deployment bundle.

Usage (PowerShell):
    $env:HF_TOKEN="hf_your_write_token"
    python scripts/upload_models_to_hf.py

Optional:
    $env:HF_REPO_ID="your-username/smart-agriculture-models"
"""

import glob
import os
import sys

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    from huggingface_hub import HfApi
except ImportError:
    print("[ERROR] huggingface-hub is not installed.")
    print("Install it locally first: pip install huggingface-hub")
    sys.exit(1)

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DISEASE_MODELS_DIR = os.path.join(ROOT_DIR, "backend", "models", "disease")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    # 1. Read Hugging Face token from environment (or use cached local HF login if available)
    hf_token = os.getenv("HF_TOKEN", "").strip() or None
    api = HfApi(token=hf_token)
    try:
        user_info = api.whoami()
        username = user_info["name"]
    except Exception as e:
        print(f"[ERROR] Hugging Face authentication failed: {e}")
        print("Set HF_TOKEN before running this script:")
        print('  PowerShell: $env:HF_TOKEN="hf_..."')
        print('  Bash:       export HF_TOKEN="hf_..."')
        sys.exit(1)

    repo_id = os.getenv("HF_REPO_ID", "").strip() or f"{username}/smart-agriculture-models"
    print(f"[OK] Authenticated as: {username}")
    print(f"[*] Target HF repo  : {repo_id}")

    # 3. Create model repository if it does not exist
    api.create_repo(repo_id=repo_id, repo_type="model", exist_ok=True, private=False)

    # 4. Find all *_resnet50.tflite files + optional crop_gatekeeper.tflite
    tflite_files = sorted(glob.glob(os.path.join(DISEASE_MODELS_DIR, "*_resnet50.tflite")))
    gatekeeper_path = os.path.join(DISEASE_MODELS_DIR, "crop_gatekeeper.tflite")
    if os.path.isfile(gatekeeper_path):
        tflite_files.append(gatekeeper_path)
    if not tflite_files:
        print(f"[ERROR] No *_resnet50.tflite files found in {DISEASE_MODELS_DIR}")
        sys.exit(1)

    print(f"[*] Uploading {len(tflite_files)} TFLite models...\n")
    for idx, file_path in enumerate(tflite_files, 1):
        filename = os.path.basename(file_path)
        size_mb = os.path.getsize(file_path) / (1024 * 1024)
        print(f"[{idx}/{len(tflite_files)}] Uploading {filename} ({size_mb:.1f} MB)...")
        api.upload_file(
            path_or_fileobj=file_path,
            path_in_repo=f"disease/{filename}",
            repo_id=repo_id,
            repo_type="model",
        )

    model_repo_url = f"https://huggingface.co/{repo_id}/resolve/main/disease"
    print("\n" + "=" * 65)
    print("Upload complete!")
    print("Set this environment variable in Vercel (and local .env):")
    print(f"  MODEL_REPO_URL={model_repo_url}")
    print("=" * 65)


if __name__ == "__main__":
    main()
