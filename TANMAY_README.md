# Tanmay's Work Log

Simple summary of the work Tanmay is doing on the **Smart Road Defect Detection & Accountability System** backend, updated after each change so teammates can quickly see what's done.

---

## Current Status
Working on branch **`tanmay-dev`**. The FastAPI backend now has **`GET /health`** and **`POST /detect`** (YOLOv8 defect detection + automatic EXIF GPS reading + annotated image saving).

---

## What's Done

### 1. Project Context
- Added `PROJECT_CONTEXT.md` documenting the full system flow, tech stack (`FastAPI`, `YOLOv8`, `Supabase`, `Leaflet`), and team coding rules (simple commented code, `.env` for secrets, build one layer at a time).

### 2. FastAPI Backend Scaffold
Created the initial backend structure:
- `main.py` — sets up FastAPI, loads `.env`, enables CORS (all origins allowed for development; to be restricted later), and adds `GET /health` returning `{"status": "ok"}`.
- `db.py` — placeholder for Supabase (Postgres + Storage) database logic.
- `dlp.py` — placeholder for Defect Liability Period (DLP) checks (contractor vs municipality responsibility).
- `notify.py` — placeholder for email notifications (authorities, contractor, citizen).
- `models/` — folder where the trained YOLOv8 model (`best.pt`) goes.
- `requirements.txt` — Python dependencies.
- `.env.example` — template showing the environment variables needed later (no real secrets included).

### 3. Git Setup & Branching
- Initialized Git and connected `origin` to `https://github.com/AayanThakur/Smart-Road-Defect-Detection.git`.
- Pulled `origin/main` (bringing in `README.md`) without overwriting any local files.
- Created and switched to branch **`tanmay-dev`** for ongoing backend development.
- Added `.gitignore` to keep `.env`, `__pycache__/`, `annotated/`, and local model weights/archives out of Git, then pushed backend work to `origin/tanmay-dev` (leaving `main` untouched).

### 4. Defect Detection Endpoint (`POST /detect`)
Updated `main.py` and `requirements.txt`:
- Loads `models/best.pt` **once at server startup** using FastAPI `lifespan`.
- `POST /detect` accepts an uploaded image (`.jpg`, `.jpeg`, `.png`, `.webp`, max 10 MB) and optional `lat`/`lng` form fields.
- Automatically reads **GPS coordinates (`lat`, `lng`) from the photo's EXIF tags** (so geotagged photos don't need manual coordinates). Manual `lat`/`lng` can still be passed as an override if needed.
- Runs YOLOv8 with `conf=0.25`.
- Saves the photo with bounding boxes drawn into `annotated/` using a unique UUID filename.
- Returns JSON with `detections` (`type`, `confidence`, `box`), `lat`, `lng`, `gps_source` (`"exif"`, `"form"`, or `"none"`), and `annotated_image_path`.
- Added validation for image type/content, upload size, and coordinate ranges.

---

## How to Run Locally
```powershell
pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```
Make sure your YOLOv8 weights file is at `models/best.pt`, then open:
- `http://127.0.0.1:8000/health` → `{"status": "ok"}`
- `http://127.0.0.1:8000/docs` → upload a road photo to `POST /detect`

---

## Next Steps (Not Built Yet)
- Connect Supabase (Postgres + Storage) in `db.py`.
- Add DLP responsibility check logic in `dlp.py`.
- Add email notifications in `notify.py`.
- Add repair status tracking and re-check verification endpoints.
