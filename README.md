# Digit AI — Handwritten Digit Recognition Using Neural Network

An end-to-end machine learning web application that recognizes handwritten digits (`0`–`9`) from a drawing canvas or uploaded image using a **TensorFlow/Keras Feedforward Neural Network** trained on the **MNIST** dataset, served via **FastAPI**, and visualized in a minimalist **React + Tailwind CSS** interface.

---

## Table of Contents

1. [Objectives](#objectives)
2. [Features](#features)
3. [Technology Stack](#technology-stack)
4. [Project & ML Architecture](#project--ml-architecture)
5. [Dataset & Preprocessing](#dataset--preprocessing)
6. [Folder Structure](#folder-structure)
7. [Windows Installation & Setup](#windows-installation--setup)
8. [Training the Model](#training-the-model)
9. [Running the Application](#running-the-application)
10. [API Endpoints](#api-endpoints)
11. [Running Tests](#running-tests)
12. [Troubleshooting](#troubleshooting)
13. [Future Scope](#future-scope)

---

## Objectives

- Build a real, non-simulated machine learning web application for handwritten digit classification (`0`–`9`).
- Keep image preprocessing consistent across training, canvas drawings, and uploaded images.
- Provide clear model evaluation metrics (accuracy, loss, confusion matrix, per-class accuracy, and training curves).
- Offer a clean, distraction-free UI suitable for academic demonstration and viva.

---

## Features

- **Interactive Drawing Canvas:** Draw digits with mouse or touch on a dark `#111827` canvas with white strokes, plus **Undo** and **Clear** controls.
- **Image Upload:** Upload `.png`, `.jpg`, or `.jpeg` images (up to 5 MB) with drag-and-drop and live preview.
- **Real-Time Neural Network Prediction:** Displays the predicted digit, confidence percentage bar, and a `0`–`9` probability distribution chart.
- **Model Information & Evaluation:** Shows dataset specs, neural network layers, real training/validation/test accuracy and loss, per-digit accuracy, training curves, and confusion matrix.
- **Backend Health Indicator:** Live status badge showing whether the FastAPI server and trained Keras model are ready.

---

## Technology Stack

### Frontend
- **React 18** + **Vite**
- **Tailwind CSS**
- **Recharts** (probability bar chart)
- **Lucide React** (minimal icons)
- **Axios** (REST API communication)

### Backend & Machine Learning
- **Python 3.12**
- **FastAPI** + **Uvicorn**
- **TensorFlow / Keras**
- **NumPy**, **Pandas**, **Scikit-learn**, **Matplotlib**, **Pillow**

---

## Project & ML Architecture

### System Flow
```text
React Frontend (localhost:5173)
   │  POST /api/predict (Base64 canvas or uploaded image)
   ▼
FastAPI Backend (localhost:8000)
   │  Image Preprocessing (Grayscale → Crop → 20×20 Resize → 28×28 Center → Normalize)
   ▼
Trained Keras Neural Network (digit_model.keras)
   │  Softmax probabilities for digits 0–9
   ▼
JSON Response → Predicted Digit + Confidence + Probability Chart
```

### Neural Network Architecture
1. **Input / Flatten Layer:** `28 × 28` grayscale image → `784` features.
2. **Dense Hidden Layer 1:** `128` neurons, **ReLU** activation.
3. **Dense Hidden Layer 2:** `64` neurons, **ReLU** activation.
4. **Output Layer:** `10` neurons, **Softmax** activation.

- **Optimizer:** Adam
- **Loss Function:** Categorical Cross-Entropy
- **Metric:** Accuracy
- **Early Stopping:** Monitors `val_loss` with `patience=5` and `restore_best_weights=True`
- **Reproducibility:** Random seed `42`

---

## Dataset & Preprocessing

- **Dataset:** MNIST (`60,000` training images + `10,000` test images, `28 × 28` grayscale).
- **Split:** Official `60,000` training set split into **80% training (`48,000`)** and **20% validation (`12,000`)**; official `10,000` test set used for final evaluation.
- **Training Preprocessing:** Normalize pixels from `[0, 255]` to `[0.0, 1.0]` and one-hot encode labels (`0`–`9` → 10-element vectors).
- **Prediction Preprocessing (`backend/app/services/preprocessing.py`):**
  1. Validate input and reject blank canvases or corrupt files.
  2. Convert to grayscale; auto-invert light backgrounds (e.g., white paper photos) so digits are light on dark background like MNIST.
  3. Find the digit bounding box and crop excess margins.
  4. Resize proportionally to fit within `20 × 20` without stretching.
  5. Center on a `28 × 28` black canvas and normalize to `[0.0, 1.0]`.

---

## Folder Structure

```text
numsy/
├── backend/
│   ├── app/
│   │   ├── ml/
│   │   │   ├── __init__.py
│   │   │   ├── evaluate.py
│   │   │   ├── model_architecture.py
│   │   │   └── train.py
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── health.py
│   │   │   ├── metrics.py
│   │   │   └── prediction.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── model_service.py
│   │   │   ├── prediction_service.py
│   │   │   └── preprocessing.py
│   │   ├── utils/
│   │   │   ├── __init__.py
│   │   │   ├── image_processing.py
│   │   │   ├── logging_config.py
│   │   │   └── model_architecture.py
│   │   ├── __init__.py
│   │   ├── config.py
│   │   └── main.py
│   ├── models/                # Saved digit_model.keras after training
│   ├── results/               # metrics.json, confusion_matrix.png, training_history.png
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_api.py
│   │   └── test_ml.py
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── utils/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   └── vite.config.js
├── .gitignore
└── README.md
```

---

## Windows Installation & Setup

### Prerequisites
- **Python 3.10 – 3.12**
- **Node.js 18+** and **npm**

### 1. Backend Setup (PowerShell)
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Frontend Setup (PowerShell)
```powershell
cd frontend
npm install
```

---

## Training the Model

Run the training script once before starting the backend (or whenever you want to retrain). From the `backend` folder with the virtual environment activated:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python -m app.ml.train
```

This will:
- Download MNIST (if not already cached).
- Train the feedforward neural network with early stopping.
- Save the trained model to `backend/models/digit_model.keras`.
- Save evaluation metrics to `backend/results/metrics.json`.
- Save plots to `backend/results/training_history.png` and `backend/results/confusion_matrix.png`.

---

## One-Click Windows Startup

You can launch the entire application (backend + frontend + browser) with a single click using `start.bat` in the project root:

1. **Start Digit AI:** Double-click `start.bat` in the root folder.
   - It verifies that the backend virtual environment and frontend dependencies exist.
   - It opens two separate terminal windows: **Digit AI - Backend** (`http://127.0.0.1:8000`) and **Digit AI - Frontend** (`http://localhost:5173`).
   - It waits for both servers to start and automatically opens `http://localhost:5173` in your default browser.
   - If either port (`8000` or `5173`) is already running, it safely skips launching a duplicate instance.
2. **Use the Application:** Draw a digit on the canvas or upload an image, then click **Recognize Digit**.
3. **Stop Digit AI:** Double-click `stop.bat` in the root folder (or close the **Digit AI - Backend** and **Digit AI - Frontend** terminal windows). `stop.bat` only stops processes belonging to Digit AI.

---

## Running the Application (Manual)

Open **two PowerShell terminals**:

### Terminal 1 — Start FastAPI Backend
```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
Backend URL: `http://localhost:8000`  
Interactive API Docs (Swagger): `http://localhost:8000/docs`

### Terminal 2 — Start React Frontend
```powershell
cd frontend
npm run dev
```
Frontend URL: `http://localhost:5173`

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Basic API status message |
| `GET` | `/api/health` | Backend health and model readiness status |
| `POST` | `/api/predict` | Predict digit from JSON `{"image": "<base64>"}` or multipart `file` |
| `GET` | `/api/model-info` | Model architecture, layer details, and training status |
| `GET` | `/api/metrics` | Saved evaluation metrics and plot URLs |
| `GET` | `/api/history` | Recent predictions from the current backend session |

---

## Running Tests

From the `backend` directory with the virtual environment activated:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
pytest -v
```

To verify the frontend production build:
```powershell
cd frontend
npm run build
```

---

## Troubleshooting

- **PowerShell blocks `Activate.ps1`:** Run `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` in PowerShell, or invoke `.\venv\Scripts\python.exe` directly.
- **"Model Not Trained" in the UI:** Run `python -m app.ml.train` from `backend/` first, then restart Uvicorn.
- **CORS or "Backend Offline":** Ensure Uvicorn is running on port `8000` and Vite is running on port `5173`.
- **Poor prediction on uploaded photo:** Ensure the image contains a single clear digit without heavy background clutter.

---

## Future Scope

- Upgrade to a Convolutional Neural Network (CNN) for even higher accuracy on rotated or noisy real-world photos.
- Support multi-digit segmentation (e.g., reading full postal codes or phone numbers).
- Persist prediction history in a lightweight SQLite database.
