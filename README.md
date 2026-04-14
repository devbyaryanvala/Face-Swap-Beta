# 🎭 FaceSwap Beta — Real-Time AI Face Swap Cam

A real-time, GPU-accelerated face-swapping application that routes a live video feed through a virtual camera (OBS Virtual Camera). Swap your face with any target in real time — usable in Discord, Zoom, Google Meet, and more.

Built with **InsightFace**, **ONNX Runtime (CUDA)**, and **pyvirtualcam**.

---

## ✨ Features

- 🔄 **Live face swapping** at real-time FPS using InsightFace + ONNX Runtime
- ⚡ **Adaptive performance modes** — Lite / Balanced / High / Ultra
- 🎥 **Virtual Camera output** — works with OBS Virtual Cam (Discord, Zoom, Meet, etc.)
- 🖼️ **Plaster mode** — lightweight face-overlay alternative (no full AI swap)
- 📺 **Passthrough mode** — route raw webcam to virtual cam for testing

---

## 🖥️ Requirements

- Python **3.10+**
- **NVIDIA GPU** with CUDA support (recommended for real-time performance)
- [OBS Studio](https://obsproject.com/) with **Virtual Camera** enabled

---

## ⚙️ Setup

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/FaceSwap-Beta.git
cd FaceSwap-Beta
```

### 2. Create and activate virtual environment
```bash
python -m venv venv
venv\Scripts\activate   # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Download the AI Model ⬇️

The `inswapper_128.onnx` model (~530 MB) is **not included** in the repo due to size limits.

Download it manually and place it at:
```
assets/inswapper_128.onnx
```

> Download link: [inswapper_128.onnx on Hugging Face](https://huggingface.co/Devia/G/blob/main/inswapper_128.onnx)

### 5. Add your target face image

Place your target face image in the `assets/` folder and update the path in `main.py`:
```python
pipeline = AdaptiveFaceSwapPipeline(
    swap_model_path="assets/inswapper_128.onnx",
    target_img_path="assets/your_face.jpg",   # ← change this
    providers=['CUDAExecutionProvider', 'CPUExecutionProvider']
)
```

---

## 🚀 Running the App

### Full AI Face Swap (main mode)
```bash
python main.py
```

### Lightweight Face Overlay (Plaster mode)
```bash
python plaster.py
```

### Raw Camera Passthrough (virtual cam test)
```bash
python passthrough.py
```

---

## 📁 Project Structure

```
Face Swap Cam/
├── main.py               # 🚀 Main entry point (full AI face swap)
├── passthrough.py        # 📹 Raw cam → virtual cam (no AI)
├── plaster.py            # 🎭 Lightweight face-overlay mode
├── requirements.txt      # 📦 Python dependencies
│
├── core/
│   ├── camera.py         # Webcam capture thread
│   ├── ml_pipeline.py    # InsightFace + ONNX swap logic
│   ├── virtual_cam.py    # Virtual camera output (pyvirtualcam)
│   └── hardware.py       # Adaptive performance mode system
│
├── assets/
│   ├── inswapper_128.onnx   # AI swap model (download separately)
│   └── *.jpg / *.png        # Target face images
│
└── ui/
    └── tray.py           # System tray icon (optional)
```

---

## 🎛️ Performance Modes

| Mode | Resolution | Det Size | Use Case |
|------|-----------|----------|----------|
| `Lite` | 320×240 | 320 | Low-end / max FPS |
| `Balanced` | 480×270 | 320 | Good balance |
| `High` | 720×480 | 640 | Recommended (GPU) |
| `Ultra` | 1280×720 | 640 | Best quality |

Change the mode in `main.py`:
```python
perf.mode = "High"  # Lite / Balanced / High / Ultra
```

---

## 📦 Dependencies

Key packages (see `requirements.txt` for full list):

| Package | Purpose |
|---------|---------|
| `insightface` | Face detection & embedding |
| `onnxruntime-gpu` | GPU-accelerated model inference |
| `opencv-python` | Video capture & frame processing |
| `pyvirtualcam` | Virtual camera output |
| `numpy` | Array operations |

---

## ⚠️ Notes

- The **ONNX model file** (`inswapper_128.onnx`) must be downloaded separately — it is excluded from the repo via `.gitignore` due to its 530 MB size.
- The `venv/` directory is excluded — always recreate it locally with `pip install -r requirements.txt`.
- For best FPS, ensure your NVIDIA GPU drivers are up to date and CUDA-enabled `onnxruntime-gpu` is installed.

---

## 📄 License

MIT License — feel free to fork, modify, and build on this project.
