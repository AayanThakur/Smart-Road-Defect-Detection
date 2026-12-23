# Project Context

## Overview
AI road defect detection and accountability system for municipalities.

## End-to-End Flow
1. A photo (from a citizen upload or a simulated vehicle camera feed) + GPS coordinates arrives.
2. YOLOv8 model (`best.pt`, classes: `pothole`, `crack`, `manhole`) detects defects.
3. Detected defect is saved to Supabase (Postgres) with its location.
4. System checks whether the location is inside a contractor's Defect Liability Period (DLP).
5. Responsibility is assigned to the contractor (if DLP is active) or the municipality.
6. Concerned authorities, contractor, and the reporting citizen are notified by email.
7. Repair status is tracked: `Reported` → `Assigned` → `In Progress` → `Repaired` → `Verified`.
8. A later photo of the same spot is re-checked by the model to verify the repair.

## Tech Stack
- **Language:** Python
- **Backend:** FastAPI
- **ML / Detection:** Ultralytics YOLO (`best.pt`, classes: `pothole`, `crack`, `manhole`)
- **Database & Storage:** Supabase (Postgres + Storage)
- **Frontend:** Leaflet map frontend

## Development Rules
- Keep code simple and commented for students.
- Use a `.env` file for all secrets.
- Build one layer at a time.
- Do not change layers that have not been asked about.
