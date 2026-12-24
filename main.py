"""
main.py - Entry point for the Road Defect Detection & Accountability FastAPI backend.

Run locally with:
    uvicorn main:app --reload --host 127.0.0.1 --port 8000

Then open:
    http://127.0.0.1:8000/health
    http://127.0.0.1:8000/docs
"""

from contextlib import asynccontextmanager
import io
import logging
import os
from pathlib import Path
from typing import Optional
import uuid

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, ImageOps, UnidentifiedImageError

# Load environment variables from a .env file (if one exists)
load_dotenv()

logger = logging.getLogger("uvicorn.error")

# Paths and limits
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = Path(os.getenv("MODEL_PATH", "models/best.pt"))
if not MODEL_PATH.is_absolute():
    MODEL_PATH = BASE_DIR / MODEL_PATH

ANNOTATED_DIR = BASE_DIR / "annotated"
ANNOTATED_DIR.mkdir(exist_ok=True)

# TODO: Temporarily lowered from 0.25 to 0.15 for testing with model_v1.
# Raise back to 0.25+ once a stronger retrained best.pt is placed in models/.
CONFIDENCE_THRESHOLD = 0.15
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB upload limit
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
GPS_IFD_TAG = 0x8825  # Standard EXIF tag ID for GPS metadata


def load_yolo_model():
    """Load the trained YOLOv8 model from disk once at startup."""
    if not MODEL_PATH.is_file():
        logger.warning(
            "YOLO model not found at '%s'. /health will work, but POST /detect "
            "will return 503 until best.pt is placed there and the server restarts.",
            MODEL_PATH,
        )
        return None

    try:
        from ultralytics import YOLO
    except ImportError:
        logger.warning(
            "Package 'ultralytics' is not installed. Run: pip install -r requirements.txt"
        )
        return None

    logger.info("Loading YOLOv8 model from '%s'...", MODEL_PATH)
    model = YOLO(str(MODEL_PATH))
    logger.info("YOLOv8 model loaded successfully. Classes: %s", model.names)
    return model


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run startup logic once before accepting requests."""
    app.state.model = load_yolo_model()
    yield
    # Nothing to clean up on shutdown yet


# Create the FastAPI application instance
app = FastAPI(
    title="Road Defect Detection & Accountability API",
    description="Backend API for detecting road defects, tracking DLP responsibility, and verifying repairs.",
    version="0.2.0",
    lifespan=lifespan,
)

# Configure CORS so the Leaflet frontend can call this API during development.
# TODO(security): Replace "*" with the specific frontend origin(s) from .env
# (e.g., ALLOWED_ORIGINS) before deploying to production.
# Note: Keep allow_credentials=False whenever allow_origins=["*"].
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


def _dms_to_decimal(dms, ref: str) -> float:
    """Convert EXIF GPS degrees/minutes/seconds to a signed decimal degree."""
    degrees = float(dms[0])
    minutes = float(dms[1])
    seconds = float(dms[2])
    decimal = degrees + (minutes / 60.0) + (seconds / 3600.0)
    if ref in ("S", "W"):
        decimal = -decimal
    return round(decimal, 6)


def extract_gps_from_exif(image: Image.Image) -> tuple[Optional[float], Optional[float]]:
    """
    Extract (lat, lng) from a geotagged image's EXIF metadata.
    Returns (None, None) if the image has no valid GPS tags.
    """
    try:
        exif = image.getexif()
        if not exif:
            return None, None

        gps_ifd = exif.get_ifd(GPS_IFD_TAG)
        if not gps_ifd:
            return None, None

        # GPS tag IDs: 1=LatRef, 2=Lat, 3=LngRef, 4=Lng
        lat_ref = gps_ifd.get(1)
        lat_dms = gps_ifd.get(2)
        lng_ref = gps_ifd.get(3)
        lng_dms = gps_ifd.get(4)

        if not (lat_ref and lat_dms and lng_ref and lng_dms):
            return None, None
        if len(lat_dms) != 3 or len(lng_dms) != 3:
            return None, None

        if isinstance(lat_ref, bytes):
            lat_ref = lat_ref.decode("ascii", errors="ignore")
        if isinstance(lng_ref, bytes):
            lng_ref = lng_ref.decode("ascii", errors="ignore")

        lat_ref = str(lat_ref).strip().upper()
        lng_ref = str(lng_ref).strip().upper()

        if lat_ref not in ("N", "S") or lng_ref not in ("E", "W"):
            return None, None

        lat = _dms_to_decimal(lat_dms, lat_ref)
        lng = _dms_to_decimal(lng_dms, lng_ref)

        if not (-90.0 <= lat <= 90.0 and -180.0 <= lng <= 180.0):
            return None, None

        return lat, lng
    except Exception as exc:
        logger.warning("Failed to parse EXIF GPS data: %s", exc)
        return None, None


@app.get("/health")
def health_check():
    """Simple endpoint to verify that the API server is running."""
    return {"status": "ok"}


@app.post("/detect")
async def detect_defects(
    image: UploadFile = File(..., description="Geotagged road photo (JPG, PNG, or WEBP)."),
    lat: Optional[float] = Form(default=None, description="Optional manual latitude override."),
    lng: Optional[float] = Form(default=None, description="Optional manual longitude override."),
):
    """
    Detect road defects in an uploaded photo using YOLOv8.

    - Reads GPS coordinates automatically from the image's EXIF tags.
    - If lat/lng form fields are provided manually, they override EXIF GPS.
    - Draws bounding boxes on the image and saves it under annotated/.
    """
    # TODO(security): Add authentication, rate limiting, and malware scanning
    # before exposing this upload endpoint publicly.
    model = app.state.model
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Model is not loaded. Ensure models/best.pt exists and ultralytics is installed, then restart the server.",
        )

    # Validate manual lat/lng if provided
    if (lat is None) != (lng is None):
        raise HTTPException(
            status_code=400,
            detail="Provide both lat and lng together, or leave both empty to read GPS from the image.",
        )
    if lat is not None and not (-90.0 <= lat <= 90.0):
        raise HTTPException(status_code=400, detail="lat must be between -90 and 90.")
    if lng is not None and not (-180.0 <= lng <= 180.0):
        raise HTTPException(status_code=400, detail="lng must be between -180 and 180.")

    # Validate file extension (allow-list)
    filename = image.filename or ""
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Upload a .jpg, .jpeg, .png, or .webp image.",
        )

    # Read upload with a hard size limit to protect memory
    contents = await image.read(MAX_UPLOAD_BYTES + 1)
    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Image is too large. Maximum size is 10 MB.")

    # Inspect actual image bytes (don't trust extension or Content-Type alone)
    try:
        pil_image = Image.open(io.BytesIO(contents))
        if pil_image.format not in ALLOWED_FORMATS:
            raise HTTPException(
                status_code=400,
                detail="Invalid image content. Allowed formats: JPEG, PNG, WEBP.",
            )
        pil_image.load()
    except HTTPException:
        raise
    except (UnidentifiedImageError, OSError):
        raise HTTPException(status_code=400, detail="Could not read uploaded file as a valid image.")

    # Get GPS coordinates: use manual form fields if given, otherwise read EXIF GPS
    if lat is not None and lng is not None:
        final_lat, final_lng = round(lat, 6), round(lng, 6)
        gps_source = "form"
    else:
        final_lat, final_lng = extract_gps_from_exif(pil_image)
        gps_source = "exif" if final_lat is not None else "none"

    # Fix orientation using EXIF rotation tag, then convert to RGB for YOLO
    rgb_image = ImageOps.exif_transpose(pil_image).convert("RGB")

    # Run YOLOv8 inference using CONFIDENCE_THRESHOLD (currently 0.15 for model_v1 testing)
    results = model.predict(source=rgb_image, conf=CONFIDENCE_THRESHOLD, verbose=False)
    result = results[0]

    detections = []
    for box in result.boxes:
        class_id = int(box.cls[0].item())
        confidence = round(float(box.conf[0].item()), 4)
        coords = [round(float(v), 2) for v in box.xyxy[0].tolist()]  # [x1, y1, x2, y2]
        detections.append(
            {
                "type": model.names[class_id],
                "confidence": confidence,
                "box": coords,
            }
        )

    # Save annotated image using a random UUID filename (never trust user filename)
    annotated_filename = f"{uuid.uuid4().hex}.jpg"
    annotated_path = (ANNOTATED_DIR / annotated_filename).resolve()
    if annotated_path.parent != ANNOTATED_DIR.resolve():
        raise HTTPException(status_code=500, detail="Failed to determine output path.")

    # result.plot() returns a BGR numpy array; convert BGR -> RGB before saving with Pillow
    annotated_bgr = result.plot()
    annotated_rgb = annotated_bgr[:, :, ::-1]
    Image.fromarray(annotated_rgb).save(annotated_path, format="JPEG", quality=90)

    return {
        "detections": detections,
        "lat": final_lat,
        "lng": final_lng,
        "gps_source": gps_source,
        "annotated_image_path": f"annotated/{annotated_filename}",
    }
