# ✋ Hand Tracking Draw

A real-time, gesture-based drawing application built with Python, OpenCV, and NumPy. Draw on screen using just a blue object — no mouse needed. 

---

## What it does

The app opens your webcam and lets you draw on a virtual canvas by moving your hand/finger in front of the camera. It uses LERP-based smoothing to make strokes feel natural and fluid, and a minimum movement threshold to prevent unwanted jitter when your hand is still.

---

## Features

- Real-time webcam blue object tracking
- Smooth drawing using linear interpolation (LERP)
- Configurable brush size and colour
- Dead-zone threshold to prevent jitter
- Flipped (mirror) view so movement feels natural
- Clean black canvas that overlays the live feed

---

## Project structure

```
HandTrackingProject/
├── draw.py       # Main application — webcam loop, canvas, drawing logic
└── cv2.py        # Helper utilities — tracking, colour, input processing
```

---

## Requirements

- Python 3.8+
- OpenCV
- NumPy

Install dependencies:

```bash
pip install opencv-python numpy
```

---

## How to run

```bash
cd HandTrackingProject
python draw.py
```

Make sure your webcam is connected before running. If no camera is detected the app will print an error and exit cleanly.

---

## How it works

### 1. Webcam setup
```python
cap = cv2.VideoCapture(0)      # Open default webcam
frame = cv2.flip(frame, 1)     # Mirror so left/right feel natural
h, w = frame.shape[:2]         # Get actual frame dimensions
```

### 2. Canvas
```python
canvas = np.zeros((h, w, 3), dtype=np.uint8)  # Black drawing surface
```
A blank NumPy array the same size as the camera frame acts as the drawing layer. It's overlaid on the live video each frame.

### 3. LERP smoothing
```python
smooth_x, smooth_y = None, None
smooth_factor = 0.2
```
Raw hand position is noisy. Instead of drawing directly to wherever the hand is detected, the position is interpolated toward the target each frame using:

```
smooth_x = smooth_x + smooth_factor * (target_x - smooth_x)
smooth_y = smooth_y + smooth_factor * (target_y - smooth_y)
```

A lower `smooth_factor` (closer to 0) = more smoothing, slower tracking.  
A higher `smooth_factor` (closer to 1) = less smoothing, more responsive.

### 4. Dead zone
```python
min_move_distance = 3
```
If the detected hand position moves less than 3 pixels from the previous frame, no stroke is drawn. This prevents tiny muscle tremors from creating unwanted dots and scribbles.

### 5. Drawing settings
```python
draw_color = (0, 255, 0)   # Green (BGR format)
brush_size = 5              # Stroke width in pixels
```

---

## Configuration

You can tweak these variables at the top of `draw.py` to change behaviour:

| Variable | Default | Effect |
|---|---|---|
| `draw_color` | `(0, 255, 0)` | Brush colour in BGR |
| `brush_size` | `5` | Stroke thickness (pixels) |
| `smooth_factor` | `0.2` | LERP smoothing (0 = max smooth, 1 = raw) |
| `min_move_distance` | `3` | Jitter threshold (pixels) |

---

## Controls

> *(Add your actual keybinds here once implemented)*

| Key | Action |
|---|---|
| `q` | Quit |
| `c` | Clear canvas |
| `+` / `-` | Increase / decrease brush size |

---

## Known limitations

- Works best with good, consistent lighting
- Currently tracks a single hand only
- Colour picker and eraser not yet implemented

---

## Built with

- [OpenCV](https://opencv.org/) — webcam capture and drawing
- [NumPy](https://numpy.org/) — canvas array management

---
