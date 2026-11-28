# OmniTrace — Multi-Vendor DVR/NVR Digital Forensic Analysis Platform

> **Academic Major Project** — An integrated platform for the acquisition, parsing, recovery, integrity verification, timeline analysis, chain-of-custody management and forensic reporting of digital video recordings from multi-vendor DVR/NVR devices.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Problem Statement](#problem-statement)
- [Project Objectives](#project-objectives)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
  - [Frontend — React Dashboard](#frontend--react-dashboard)
  - [Backend — Node.js / Express API](#backend--nodejs--express-api)
  - [Python Forensic Engine](#python-forensic-engine)
  - [MongoDB Database](#mongodb-database)
- [Project Folder Structure](#project-folder-structure)
- [Installation](#installation)
  - [Prerequisites](#prerequisites)
  - [1. Python Forensic Engine](#1-python-forensic-engine)
  - [2. Node.js API](#2-nodejs-api)
  - [3. React Frontend](#3-react-frontend)
- [Environment Variables](#environment-variables)
- [Running the Project](#running-the-project)
- [API Overview](#api-overview)
  - [Authentication Endpoints](#authentication-endpoints)
  - [Case Management Endpoints](#case-management-endpoints)
  - [Engine Endpoints (internal)](#engine-endpoints-internal)
- [Forensic Pipeline — Step by Step](#forensic-pipeline--step-by-step)
- [Supported DVR/NVR Vendors](#supported-dvrnvr-vendors)
- [Chain of Custody](#chain-of-custody)
- [Running Tests](#running-tests)
- [Future Scope](#future-scope)
- [Known Limitations](#known-limitations)
- [Team Contributions](#team-contributions)

---

## Project Overview

OmniTrace is a full-stack digital forensic analysis platform that automates the examination of raw disk images acquired from DVR (Digital Video Recorder) and NVR (Network Video Recorder) devices. It identifies the device vendor, parses proprietary on-disk formats, recovers deleted or overwritten video clips, verifies evidence integrity at every step, builds a normalised timeline of events, and produces a court-ready PDF report with a tamper-evident chain-of-custody log.

The platform consists of three independently deployable components that communicate over HTTP:

- **React frontend** — investigator-facing web dashboard
- **Node.js / Express API** — authentication, case management, and file routing layer
- **Python forensic engine** — the core forensic processing pipeline (Flask)

---

## Problem Statement

CCTV footage from DVR/NVR systems is a primary source of evidence in criminal investigations. However, forensic examiners face several challenges:

1. **Proprietary formats** — Each vendor (Dahua, Hikvision, CP Plus, etc.) uses a different on-disk container format, requiring vendor-specific parsing knowledge.
2. **Deleted footage** — DVRs overwrite old footage in circular buffers; recovering deleted clips requires byte-level carving.
3. **Evidence integrity** — Without cryptographic hashing at acquisition time, it is impossible to prove in court that footage has not been altered.
4. **Clock inaccuracies** — DVR clocks lack timezone information and are frequently misconfigured, making timeline reconstruction unreliable without drift correction.
5. **Chain of custody** — Manual paper-based logs are error-prone and can be challenged in court.
6. **No unified tooling** — Existing tools are either vendor-specific or require expensive commercial licences.

OmniTrace addresses all of these challenges in a single open platform.

---

## Project Objectives

- Automatically identify DVR/NVR device vendor, model and firmware from a raw disk image
- Parse Dahua DHAV and Hikvision proprietary on-disk formats
- Recover deleted video clips through vendor-agnostic H.264/H.265 carving
- Hash every recovered clip (MD5 + SHA-256) so its integrity can be independently verified
- Export evidentiary clip copies (`.dav`) whose SHA-256 matches the recorded clip hash
- Normalise clip timestamps to UTC accounting for timezone offsets and clock drift
- Identify recording gaps and cross-camera correlated motion incidents
- Maintain a hash-chained, append-only chain-of-custody log per case
- Generate a court-ready PDF report covering all of the above
- Provide a web dashboard for examiners to manage cases, upload images and download reports

---

## Key Features

| Feature | Description |
|---|---|
| **Multi-vendor OEM detection** | Identifies Dahua, Hikvision, CP Plus, Uniview, TP-Link, Matrix, Honeywell and Godrej devices from byte signatures and model-number patterns; every hit is returned with its byte offset as auditable evidence |
| **Dahua DHAV parser** | Implements the published DHAV frame layout (FFmpeg `dhav.c` + Rzayeva et al. 2025) including bit-packed timestamps, footer validation and per-channel segment grouping |
| **Hikvision carver** | Signature-based H.264 NAL carving for Hikvision images where the proprietary file table is not yet fully parsed |
| **Generic H.264/H.265 carver** | Vendor-agnostic recovery for any other DVR that stores elementary streams on disk |
| **Acquisition module** | Read-only imaging with MD5 + SHA-256 computed during copy, bad sector logging, re-verification after copy, and an `.acquisition.json` sidecar record |
| **Per-clip cryptographic hashing** | MD5 + SHA-256 over the exact bytes of each recovered clip; the exported `.dav` file has the same SHA-256 as the recorded hash |
| **Timeline analysis** | UTC conversion (`dvr_tz`), clock-drift correction (`clock_offset_seconds`), per-channel gap detection, concurrent recording windows, cross-camera correlated motion incidents |
| **ML video analytics** | Motion detection (OpenCV MOG2), face detection (Haar cascade), optional object detection (YOLOv8 ONNX via OpenCV DNN), motion thumbnail export |
| **Hash-chained custody log** | Append-only `.custody.jsonl` per case; every pipeline step is logged; `verify()` pinpoints any edits or deletions |
| **PDF + JSON reports** | 8-section PDF covering integrity hashes, device identification, clip inventory, drawn timeline chart, analytics thumbnails, custody table and limitations; full machine-readable JSON |
| **JWT authentication** | Examiner registration and login with bcrypt password hashing and 12-hour JWT tokens |
| **Dual storage backends** | In-memory store for zero-setup development; MongoDB via Mongoose for production |
| **CLI interface** | Full pipeline accessible without the web stack (`cli.py analyze / acquire / identify / custody / analytics`) |

---

## Technology Stack

### Frontend
| Technology | Version | Purpose |
|---|---|---|
| React | 18.3 | UI component framework |
| React Router DOM | 6.26 | Client-side routing |
| Vite | 5.4 | Build tool and dev server |
| Vitest | 2.0 | Component testing |

### Backend (API)
| Technology | Version | Purpose |
|---|---|---|
| Node.js | ≥ 20 | JavaScript runtime |
| Express | 4.19 | HTTP framework |
| Mongoose | 8.5 | MongoDB ODM |
| JSON Web Token | 9.0 | Stateless authentication |
| bcryptjs | 2.4 | Password hashing |
| Multer | 1.4 | Multipart file uploads |
| dotenv | 16.4 | Environment variable loading |

### Python Forensic Engine
| Technology | Version | Purpose |
|---|---|---|
| Python | 3.10 | Runtime |
| Flask | 3.0 | HTTP wrapper for the engine |
| fpdf2 | 2.8 | PDF report generation |
| OpenCV (headless) | 4.10 | Motion detection, face detection, video analytics |
| pytest | 8.3 | Test framework |
| NumPy | — | Numerical operations (OpenCV dependency) |
| FFmpeg | external | MP4 remux of exported clips (optional) |

### Database
| Technology | Purpose |
|---|---|
| MongoDB | Persistent case storage in production |
| In-memory store | Zero-dependency store for development and testing |

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Investigator Browser                         │
│                     React + Vite (port 5173)                        │
│   Login / Register → Case List → New Case → Case Detail → Report    │
└───────────────────────────┬─────────────────────────────────────────┘
                            │  HTTP  /api/*   (proxied by Vite)
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│               Node.js / Express API  (port 4000)                    │
│                                                                     │
│  POST /api/auth/register   POST /api/auth/login                     │
│  POST /api/acquire         GET  /api/cases                          │
│  GET  /api/case/:id        GET  /api/case/:id/clip/:clipId/:fmt      │
│  GET  /api/report/:id                                               │
│                                                                     │
│  ┌──────────────┐    ┌──────────────┐    ┌────────────────────┐    │
│  │  JWT Auth    │    │  Multer      │    │  engineClient.js   │    │
│  │  Middleware  │    │  File Upload │    │  HTTP→ Flask       │    │
│  └──────────────┘    └──────────────┘    └────────────────────┘    │
│                                                                     │
│  ┌────────────────────────────────────┐                            │
│  │  Store (memory.js / mongo.js)      │◄── MongoDB (optional)     │
│  └────────────────────────────────────┘                            │
└───────────────────────────┬─────────────────────────────────────────┘
                            │  HTTP  multipart/form-data
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│               Python Forensic Engine — Flask (port 5000)            │
│                                                                     │
│  POST /process     GET /report/<file>    GET/POST /custody/:id      │
│  GET  /capabilities                      GET /health                │
│                                                                     │
│  pipeline.py  ──► 1. hash_whole_image()                            │
│                   2. identify_device()      identify.py            │
│                   3. detect_oem()           detector.py            │
│                   4. parser.parse()         parsers/               │
│                      ├─ dahua.py (DHAV)                            │
│                      ├─ hikvision.py (NAL carving)                 │
│                      └─ generic.py (H.264/H.265 carving)           │
│                   5. recover_additional_clips()  recovery.py       │
│                   6. hash_clips()           hasher.py              │
│                   7. export_clip_dav()      export.py              │
│                   8. analyze_video()        analytics.py           │
│                   9. build_timeline()       timeline.py            │
│                   10. integrity re-check    hasher.py              │
│                   11. write_pdf_report()    report.py              │
│                       custody.append()     custody.py             │
└─────────────────────────────────────────────────────────────────────┘
```

### Frontend — React Dashboard

The frontend is a React 18 single-page application built with Vite. It proxies all `/api` calls to the Express API so there is no CORS configuration needed during development.

**Pages:**
- `Login.jsx` — Examiner authentication (register / login)
- `CaseList.jsx` — All cases for the logged-in examiner with status polling
- `NewCase.jsx` — Upload a disk image, select OEM hint, supply DVR timezone
- `CaseDetail.jsx` — Full case view with clip inventory, hashes, PDF report download

**Reusable components (`src/components/`):**
- `StatusBadge` — Colour-coded case status (Processing / Report Ready / Failed)
- `UploadProgressBar` — XHR upload progress for large image files
- `OemDropdown` — Vendor selection with validation
- `CaseCard` — Summary card for the case list
- `HashDisplay` — Truncated hash with one-click copy
- `ClipTable` — Clip inventory with `.dav` / `.mp4` download buttons and hash-match indicator
- `CaseFilterBar` — Filter cases by status or vendor
- `validateTz` — Client-side timezone format validator

All API calls are centralised in `src/api.js`. Pages never call `fetch()` directly.

### Backend — Node.js / Express API

The API layer handles authentication, file routing and persistent storage. It never executes any forensic logic itself — all processing is delegated to the Python engine over HTTP.

**Key design decisions:**
- File uploads are streamed to a temp directory via Multer and deleted after the engine has processed them
- `/api/acquire` returns HTTP 202 immediately after the engine job is queued; the frontend polls `/api/case/:id` until `status` changes from `Processing`
- The engine's OEM detection overwrites the user's selection (the user hint is advisory)
- Two store implementations share a common interface (`store/index.js`): `memory.js` for development and `mongo.js` for production

**Authentication:**
- `POST /api/auth/register` — creates an examiner account (bcrypt, 10 rounds)
- `POST /api/auth/login` — returns a 12-hour JWT
- `requireAuth` middleware validates the `Authorization: Bearer <token>` header on all protected routes

### Python Forensic Engine

The engine is a 11-step pipeline (`pipeline.py`) wrapped in a thin Flask HTTP layer (`app.py`). The Node API is the only caller; the React frontend never talks to the engine directly.

**Parser plugin system (`parsers/`):**
Each parser implements `BaseParser` from `parsers/base.py`. Adding a new vendor requires only creating a new file and registering it in `detector.build_default_registry()` — no other code changes.

| Parser | File | Basis |
|---|---|---|
| Dahua | `parsers/dahua.py` | Published DHAV layout: FFmpeg `dhav.c` + Rzayeva et al., *Information* 2025, 16(11):983 |
| Hikvision | `parsers/hikvision.py` | `HIKVISION@HANGZHOU` signature + H.264 NAL carving (full table parsing not yet implemented) |
| Generic | `parsers/generic.py` | Vendor-agnostic H.264/H.265 start-code carving |

**Key engine modules:**

| Module | Purpose |
|---|---|
| `acquire.py` | Read-only disk imaging with MD5+SHA-256, bad-sector logging, `.acquisition.json` sidecar |
| `identify.py` | Vendor/model/firmware identification from byte signatures and model-number patterns |
| `detector.py` | OEM routing — matches the image to the correct parser plugin |
| `scan.py` | Streaming 16 MB chunk scanner (confirmed: 600 MB image at ~115 MB peak memory) |
| `recovery.py` | Vendor-agnostic H.264/H.265 carving for regions not covered by structured parsing |
| `hasher.py` | MD5 + SHA-256 over each clip's exact byte extents; whole-image hash for integrity |
| `export.py` | Writes `.dav` clip files (SHA-256 equals recorded hash) + `.mp4` via FFmpeg remux |
| `analytics.py` | Motion (MOG2), faces (Haar), objects (YOLOv8 ONNX), motion thumbnail export |
| `timeline.py` | UTC normalisation, clock-drift correction, gap detection, cross-camera correlation |
| `custody.py` | Hash-chained append-only `.custody.jsonl` log per case |
| `report.py` | JSON report + 8-section PDF (integrity, device, clips, timeline chart, analytics, custody) |
| `evaluate.py` | Accuracy harness: recovery rate, temporal accuracy, false-positive rate against ground truth |
| `cli.py` | Full pipeline from the command line |

### MongoDB Database

In production, cases are stored in MongoDB via Mongoose. In development, an in-memory store is used by default (zero external dependencies).

**Case document schema:**
```
{
  _id:            ObjectId,
  userId:         String,       // examiner who created the case
  filename:       String,       // original uploaded filename
  oem:            String,       // detected vendor (engine-authoritative)
  oemConfidence:  String,       // "strong" | "weak" | "inferred_from_format"
  status:         String,       // "Processing" | "Report Ready" | "Failed"
  hashMD5:        String,       // whole-image MD5
  hashSHA256:     String,       // whole-image SHA-256
  engineCaseId:   String,       // UUID assigned by the engine
  clips:          Array,        // recovered clips with per-clip hashes
  reportJsonUrl:  String,       // engine-relative URL to the JSON report
  reportPdfUrl:   String,       // engine-relative URL to the PDF report
  error:          String,       // set when status = "Failed"
  createdAt:      Date
}
```

---

## Project Folder Structure

```
majorProject/
├── .gitignore                          # Excludes node_modules, venv, .env, reports, evidence files
├── README.md                           # This file
│
├── omnitrace-web/                      # React frontend
│   └── omnitrace-web/
│       ├── package.json                # React 18, React Router, Vite, Vitest
│       ├── vite.config.js              # Dev server + /api proxy to port 4000
│       ├── index.html
│       └── src/
│           ├── App.jsx                 # Root component, routing, auth state
│           ├── api.js                  # All fetch() calls centralised here
│           ├── main.jsx
│           ├── styles.css
│           ├── components/             # Reusable UI components (StatusBadge, ClipTable, etc.)
│           └── pages/                  # Login, CaseList, NewCase, CaseDetail
│
├── omnitrace-api/                      # Node.js / Express API
│   └── omnitrace-api/
│       ├── package.json                # Express, Mongoose, JWT, bcryptjs, Multer
│       ├── .env.example                # Environment variable template
│       └── src/
│           ├── server.js               # Entry point
│           ├── app.js                  # Express app factory
│           ├── config.js               # Reads PORT, JWT_SECRET, MONGO_URI, ENGINE_MODE
│           ├── engineClient.js         # HTTP calls to the Python engine
│           ├── middleware/auth.js      # JWT requireAuth middleware
│           ├── routes/auth.js          # /api/auth/register, /api/auth/login
│           ├── routes/cases.js         # /api/acquire, /api/cases, /api/case/:id, etc.
│           └── store/
│               ├── index.js            # Store interface (selects memory or mongo)
│               ├── memory.js           # In-memory store (development)
│               └── mongo.js            # MongoDB store (production)
│
└── omnitrace-engine/                   # Python forensic engine
    └── omnitrace-engine/
        ├── requirements.txt            # Flask, fpdf2, opencv-python-headless, pytest
        ├── app.py                      # Flask HTTP wrapper (the only entry point for Node)
        ├── cli.py                      # Command-line interface
        ├── pipeline.py                 # 11-step forensic pipeline
        ├── identify.py                 # Device vendor/model/firmware identification
        ├── detector.py                 # OEM routing to parser plugins
        ├── scan.py                     # Streaming chunk scanner
        ├── acquire.py                  # Forensic disk imaging module
        ├── recovery.py                 # Vendor-agnostic H.264/H.265 carving
        ├── hasher.py                   # Per-clip and whole-image cryptographic hashing
        ├── export.py                   # .dav clip export + FFmpeg MP4 remux
        ├── analytics.py                # Motion / face / object analytics
        ├── timeline.py                 # UTC normalisation, gap detection, correlation
        ├── custody.py                  # Hash-chained chain-of-custody log
        ├── report.py                   # JSON + PDF report generation
        ├── models.py                   # Shared dataclasses (ClipEntry, ClipStatus, etc.)
        ├── evaluate.py                 # Accuracy evaluation harness
        ├── parsers/
        │   ├── base.py                 # BaseParser interface
        │   ├── dahua.py                # Dahua DHAV parser
        │   ├── hikvision.py            # Hikvision signature + NAL carver
        │   └── generic.py              # Generic H.264/H.265 carver
        ├── tests/                      # pytest test suite (84 tests)
        └── tools/
            ├── make_demo_image.py      # Generates a synthetic demo disk image
            ├── convert_truth.py        # Converts ground-truth CSV to JSON
            └── ground_truth_template.csv
```

---

## Installation

### Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.10 |
| Node.js | ≥ 20 |
| npm | ≥ 10 |
| MongoDB | ≥ 7 (optional — only needed for production persistent storage) |
| FFmpeg | any recent (optional — only needed for `.mp4` export of recovered clips) |

---

### 1. Python Forensic Engine

```bash
cd omnitrace-engine/omnitrace-engine

# Create a virtual environment (Python 3.10 required)
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Linux / macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

**Optional — YOLOv8 object detection:**
```bash
pip install onnxruntime
# Then set OMNITRACE_YOLO_ONNX=/path/to/yolov8n.onnx
```

**Optional — E01 disk image input:**
```bash
pip install libewf-python
```

---

### 2. Node.js API

```bash
cd omnitrace-api/omnitrace-api
npm install
cp .env.example .env
# Edit .env as needed (see Environment Variables section)
```

---

### 3. React Frontend

```bash
cd omnitrace-web/omnitrace-web
npm install
```

---

## Environment Variables

All environment variables for the API are set in `omnitrace-api/omnitrace-api/.env`.
Copy `.env.example` to `.env` and edit as required. **Never commit `.env`.**

```env
# API server port
PORT=4000

# JWT signing secret — change this to a long random string in production
JWT_SECRET=change-me

# Leave empty to use the in-memory store (data resets on restart)
# Set to a MongoDB connection string to use persistent storage
MONGO_URI=

# Engine mode:
#   mock  — returns a canned response; no Python needed (good for frontend development)
#   real  — calls the Flask engine over HTTP (requires the engine to be running)
ENGINE_MODE=mock

# URL of the Python Flask engine (only used when ENGINE_MODE=real)
ENGINE_URL=http://localhost:5000
```

**Python engine environment variables** (all optional):

| Variable | Default | Purpose |
|---|---|---|
| `OMNITRACE_DATA_DIR` | system temp dir | Where reports and exported clips are stored |
| `OMNITRACE_MAX_UPLOAD_GB` | `2` | Maximum upload size accepted by the engine |
| `OMNITRACE_EXPORT_MAX_GB` | `2` | Skip clip export if total clip bytes exceed this |
| `OMNITRACE_FFMPEG` | (auto) | Path to FFmpeg binary |
| `OMNITRACE_YOLO_ONNX` | (unset) | Path to YOLOv8 `.onnx` model for object detection |
| `FLASK_DEBUG` | `0` | Set to `1` to enable Flask debug mode |

---

## Running the Project

Open three separate terminals.

**Terminal 1 — Python Engine:**
```bash
cd omnitrace-engine/omnitrace-engine
venv\Scripts\python app.py          # Windows
# source venv/bin/activate && python app.py   # Linux/macOS
# Listening on http://localhost:5000
```

**Terminal 2 — Node.js API:**
```bash
cd omnitrace-api/omnitrace-api
node src\server.js
# Listening on http://localhost:4000
```

**Terminal 3 — React Frontend:**
```bash
cd omnitrace-web/omnitrace-web
npm run dev
# Open http://localhost:5173
```

> **Day-1 quick start (no Python, no MongoDB):**
> Leave `ENGINE_MODE=mock` and `MONGO_URI=` empty in `.env`.
> Only Terminal 2 (API) and Terminal 3 (frontend) are needed.

**CLI — run the engine without the web stack:**
```bash
cd omnitrace-engine/omnitrace-engine

# Generate a synthetic demo disk image
venv\Scripts\python tools\make_demo_image.py

# Analyse it
venv\Scripts\python cli.py analyze sample_data/demo_cpplus.img \
    --out reports --tz +05:30 --analytics --examiner "SI Sharma" \
    --case-ref FIR-123/2026

# Forensic acquisition (behind a write-blocker)
venv\Scripts\python cli.py acquire --source \\.\PhysicalDrive2 --out case.img --examiner "SI Sharma"

# View chain of custody
venv\Scripts\python cli.py custody reports/<case_id>.custody.jsonl
```

---

## API Overview

### Authentication Endpoints

| Method | Path | Body | Response |
|---|---|---|---|
| `POST` | `/api/auth/register` | `{name, email, password}` | `{token, user}` — 201 |
| `POST` | `/api/auth/login` | `{email, password}` | `{token, user}` — 200 |

All endpoints below require `Authorization: Bearer <token>`.

### Case Management Endpoints

| Method | Path | Body / Params | Response |
|---|---|---|---|
| `POST` | `/api/acquire` | Multipart: `image` (file), `oem` (optional), `dvr_tz` (optional, e.g. `+05:30`) | 202 — new case with `status: "Processing"`. Poll the GET below until status changes. |
| `GET` | `/api/cases` | — | Array of all cases for the authenticated examiner, newest first |
| `GET` | `/api/case/:id` | — | Single case document |
| `GET` | `/api/case/:id/clip/:clipId/:fmt` | `fmt` = `dav` or `mp4` | Recovered clip as file download. `.dav` SHA-256 equals the recorded clip hash. |
| `GET` | `/api/report/:id` | `?format=json` (optional) | PDF report stream (or full JSON report) |

**Case status lifecycle:** `Processing` → `Report Ready` or `Failed`

### Engine Endpoints (internal)

These are called by the Node API only. Direct access from the browser is not intended.

| Method | Path | Returns |
|---|---|---|
| `POST` | `/process` | `{case_id, oem, oem_confidence, clip_count, report_json_url, report_pdf_url, custody_url, device, integrity_ok}` |
| `GET` | `/report/<case_id>.json` | Full JSON report |
| `GET` | `/report/<case_id>.pdf` | PDF report |
| `GET` | `/report/<case_id>/<file>` | Exported clip (`.dav`, `.es`, `.mp4`) or analytics thumbnail |
| `GET` | `/custody/<case_id>` | Custody entries + hash-chain verification |
| `POST` | `/custody/<case_id>` | Append a custody event `{actor, action, details?}` |
| `GET` | `/capabilities` | Supported parsers, vendors identified, analytics availability |
| `GET` | `/health` | `{status: "ok", engine_version}` |

---

## Forensic Pipeline — Step by Step

The `pipeline.py` `process_image()` function runs these 11 steps in sequence. Every step appends a signed entry to the case's chain-of-custody log.

| Step | Module | What happens |
|---|---|---|
| 1. Integrity hash | `hasher.py` | MD5 + SHA-256 of the entire raw image; checked against `.acquisition.json` if present |
| 2. Device identification | `identify.py` | Vendor / model / firmware from byte signatures and model-number patterns in the first 64 MB |
| 3. OEM routing | `detector.py` | Selects the correct parser plugin; examiner can override with `force_oem` |
| 4. Structured parsing | `parsers/` | Vendor-specific clip extraction with timestamps, channel numbers, codec |
| 5. Recovery / carving | `recovery.py` | H.264/H.265 carving over regions not covered by the structured parser |
| 6. Per-clip hashing | `hasher.py` | MD5 + SHA-256 over each clip's exact byte extents |
| 7. Clip export | `export.py` | `.dav` evidentiary copies + `.mp4` convenience copies via FFmpeg |
| 8. Analytics | `analytics.py` | Motion, faces, objects on each exported clip; motion thumbnail images |
| 9. Timeline | `timeline.py` | UTC conversion, clock-drift correction, gap detection, cross-camera correlation |
| 10. Integrity re-check | `hasher.py` | Re-hash the image to confirm it was unchanged by processing |
| 11. Report | `report.py` | 8-section PDF + full JSON; both their SHA-256 values recorded in the custody log |

---

## Supported DVR/NVR Vendors

| Vendor | Detection | Parsing | Recovery | Notes |
|---|---|---|---|---|
| Dahua | DHFS4.1 FS signature + DHAV frame magics | Full DHAV parser (FFmpeg layout) | Segment-grouped clips; H.264/H.265 carving for uncovered regions | Not yet validated on physical hardware |
| Hikvision | `HIKVISION@HANGZHOU` signature | Signature-based NAL carving | H.264 start-code carving | Full file-table parsing is planned for a future version |
| CP Plus | Model-number patterns (`CP-UVR-*`) | Generic H.264/H.265 carver | H.264/H.265 start-code carving | CP Plus units are often Dahua-platform; DHAV parser also applies |
| Uniview | Model-number patterns (`NVR301-*`) | Generic carver | H.264/H.265 carving | |
| TP-Link | Model-number patterns (`VIGI NVR*`) | Generic carver | H.264/H.265 carving | |
| Matrix / Honeywell / Godrej | Brand strings | Generic carver | H.264/H.265 carving | Brand-only detection is labelled "weak" |

---

## Chain of Custody

Each case gets a `.custody.jsonl` file (JSON Lines). Every entry records:
- `seq` — sequence number
- `timestamp_utc` — UTC ISO-8601
- `actor` — who performed the action (examiner name or `omnitrace-engine/0.3.0`)
- `action` — what was done (e.g. `evidence_received`, `clips_hashed`, `report_generated`)
- `details` — action-specific metadata (hashes, counts, paths)
- `prev_hash` — SHA-256 of the previous entry
- `entry_hash` — SHA-256 of this entry (covers all fields except itself)

The `verify()` function detects any edits, deletions or reorderings. The final `head_hash` is printed in the PDF report and can be recorded in the case diary to allow later independent verification.

---

## Running Tests

**Python engine (84 tests; no hardware required):**
```bash
cd omnitrace-engine/omnitrace-engine
venv\Scripts\python -m pytest tests/ -v
```
77 tests pass unconditionally. 7 FFmpeg cross-check tests skip unless `ffmpeg` and `ffprobe` are on `PATH`.

**Node.js API (6 tests):**
```bash
cd omnitrace-api/omnitrace-api
node --test
```

**React components:**
```bash
cd omnitrace-web/omnitrace-web
npm test
```

---

## Future Scope

- **Full Hikvision parser** — Implement the proprietary file table layout (Han & Jeong 2015) once a real image is available for validation
- **CP Plus native parser** — Dedicated CPFS parser (Month 2 target)
- **Background job queue** — Replace the in-process background job in the API with a proper queue (Redis + Bull) to survive server restarts mid-job
- **Real DVR hardware validation** — All parsers have been validated against synthetic images only; validation against physical DVR disks is the next critical step
- **YOLOv8 object detection** — Model file integration and testing
- **Refresh tokens** — Replace the prototype 12-hour JWT with a proper refresh-token flow
- **Mobile-responsive layout** — The React dashboard has not had a mobile layout pass
- **Multi-tenancy** — Role-based access control for supervisors and junior examiners
- **Cloud deployment** — Docker Compose configuration for the full stack

---

## Known Limitations

- **No physical hardware tested** — All forensic validation has been done against synthetic images generated by `tools/make_demo_image.py`. Results on a real DVR disk may differ.
- **Dahua clip granularity** — Clips are reported as segments; frames from multiple channels interleave on disk. Segment grouping thresholds need tuning on real data.
- **Hikvision partial support** — Only H.264 NAL carving; the proprietary file table is not parsed, so timestamps are not recovered for Hikvision images.
- **Memory usage for large images** — Clip byte extents are held in memory as Python lists. This is manageable for images up to several hundred GB but has not been profiled beyond that.
- **Synchronous engine processing** — `/process` blocks until the pipeline completes. Adequate for test images; a background queue is needed before production use with multi-GB images.
- **Authentication is prototype-grade** — Single role, no refresh tokens, JWT secret defaults to `change-me` unless overridden.
- **PDF clip thumbnails** — Thumbnails appear only when analytics are enabled and OpenCV is installed.

---

## Team Contributions

| Team Member | Component | Responsibilities |
|---|---|---|
| **Harsh K. Verma** | Python Forensic Engine | Core pipeline (`pipeline.py`), Dahua DHAV parser, device identification, OEM detection, acquisition module, timeline analysis, chain of custody, PDF/JSON reporting, CLI, test suite |
| **Khushbu Varathe** | Node.js API + React Pages | Express API (`src/routes/`, `src/store/`, `src/engineClient.js`), authentication, case management endpoints, React pages (`Login`, `CaseList`, `NewCase`, `CaseDetail`), `src/api.js`, app routing |
| **Thakre** | React Components | `StatusBadge`, `UploadProgressBar`, `OemDropdown`, `CaseCard`, `HashDisplay`, `ClipTable`, `CaseFilterBar`, `validateTz`, component tests |

---

## References

- FFmpeg `libavformat/dhav.c`: https://github.com/FFmpeg/FFmpeg/blob/master/libavformat/dhav.c
- Rzayeva et al., *Information* 2025, 16(11):983 — "Analysis of Dahua DVR File System": https://doi.org/10.3390/info16110983
- Han, Jeong, Lee, "Analysis of the HIKVISION DVR File System", ICDF2C 2015 (Springer — library access required)

---

*Engine version: 0.3.0 | Platform version: 0.1.0*
