# 🪄 Invisibility Cloak

A real-time "invisibility cloak" effect built with Python and OpenCV, inspired by Harry Potter's cloak. Hold up a colored cloth in front of your webcam and watch it disappear, replaced by the background behind you.

---

## ✨ Demo

| Mode | Description |
|------|-------------|
| 🟥 Red cloth | Classic red cloak that vanishes |
| ⬜ White cloth | White fabric becomes transparent |
| 🟩 Green cloth | Chroma-key style green screen |
| 🟦 Blue cloth | Blue cloth disappears |
| 👻 Ghost mode | Semi-transparent / hologram effect |

---

## 🧠 How It Works

The trick is a computer vision technique called **background subtraction combined with HSV color masking**. Here's the step-by-step breakdown:

### Step 1 : Capture the Background
When the script starts, it records ~60 frames of the scene **without you in it**. These frames are blended together using a weighted average to produce a clean, stable background image.

```
Background = weighted average of 60 frames (no person in frame)
```

### Step 2 : Detect the Cloak Color
Each live frame is converted from the default BGR color space to **HSV (Hue, Saturation, Value)**. HSV is much better for color detection because it separates color (hue) from brightness (value), making it robust to lighting changes.

A pixel mask is created by selecting all pixels that fall within the HSV range of the chosen cloak color:

```
mask = all pixels where color == cloak color
```

### Step 3 : Clean Up the Mask
Raw color detection is noisy. Two morphological operations are applied:
- **Opening** (erosion → dilation): removes small false-positive specks
- **Dilation**: slightly expands the detected region to avoid gaps at the edges

### Step 4 : Feather the Edges *(v2 only)*
A **Gaussian blur** is applied to the mask to create a smooth gradient at the edges. This makes the cloak blend naturally into the scene instead of having a hard, jagged cutout.

### Step 5 : Composite the Final Frame
The magic happens here. For every pixel:
- If it belongs to the **cloak** → use the pixel from the **background** image
- If it does **not** belong to the cloak → use the pixel from the **live camera** feed

```
final = (background × cloak_mask) + (live_frame × inverse_mask)
```

The result is that wherever the cloak is, you see through it to the background, making it look invisible.

---

## 🚀 Getting Started

### Prerequisites

Make sure you have Python 3.8+ installed, then install the required libraries:

```bash
pip install opencv-python numpy
```

### Run the Script

```bash
python invisibility_cloak.py
```

### Usage Steps

1. **Run the script** and wait for the camera to warm up (~2 seconds)
2. **Step out of the frame** completely, the script captures 60 frames of the background
3. When you see `✅ Background captured`, **step back into the frame**
4. **Hold up your cloak** (cloth matching the chosen color) in front of the camera
5. Watch it disappear 🪄

---

## ⚙️ Configuration

All settings are at the top of the script in the `CONFIG` block, no need to dig into the code:

```python
# CONFIG :
CLOAK_COLOR = "white"   # Color of your cloak cloth
SHOW_MASK   = False     # Show the detection mask (debug)
BLUR_EDGES  = True      # Smooth cloak edges
GHOST_MODE  = False     # Semi-transparent mode
GHOST_ALPHA = 0.4       # Ghost transparency (0.0–1.0)
```

### 🎨 Changing the Cloak Color

Simply change `CLOAK_COLOR` to one of the supported values:

| Value | Cloth to use |
|-------|-------------|
| `"red"` | Red fabric or red paper |
| `"white"` | White cloth, paper, or foam board |
| `"green"` | Green cloth (classic chroma key) |
| `"blue"` | Blue fabric |

```python
CLOAK_COLOR = "green"   # ← change this line
```

> **Tip:** White is the trickiest color because it's sensitive to lighting. Use a bright, evenly lit environment and avoid wearing white clothes yourself.

---

## ⌨️ Keyboard Shortcuts

While the window is open, you can control the effect in real time:

| Key | Action |
|-----|--------|
| `G` | Toggle **Ghost Mode** (semi-transparent cloak) |
| `M` | Toggle **Mask View** (see what the script detects) |
| `S` | **Save a screenshot** to the current folder |
| `ESC` | Quit the program |

---

## 🔧 Tuning the Color Detection

If the cloak isn't being detected well, you can adjust the HSV color ranges in the `get_cloak_mask()` function. Each color is defined as a **lower** and **upper** bound in HSV space:

```python
# Example: tuning white detection
mask = cv2.inRange(hsv_frame,
    np.array([0,   0,  200]),   # lower: any hue, low saturation, high brightness
    np.array([180, 40, 255])    # upper
)
```

**HSV Quick Reference:**

| Channel | Range | Meaning |
|---------|-------|---------|
| H (Hue) | 0–180 | The actual color |
| S (Saturation) | 0–255 | Color intensity (0 = grey/white) |
| V (Value) | 0–255 | Brightness (0 = black) |

Press `M` to toggle the mask view white areas in the mask mean "detected as cloak". This makes it easy to tune the thresholds until the mask cleanly covers your cloth.

---

## 🌟 Features : 

- **Multi-color support** : red, white, green, blue
- **Feathered edges** : Gaussian blur on the mask for natural blending
- **Ghost / hologram mode** : semi-transparent cloak effect
- **Stable background** : rolling weighted average instead of a single frame
- **Live HUD** : shows FPS, active mode, and keyboard shortcuts
- **Screenshot** : save any frame with one keypress
- **Mask debug view** : visualize what the detector sees
---

## 🛠️ Built With

- [Python 3](https://www.python.org/)
- [OpenCV](https://opencv.org/) : camera capture, color conversion, morphological operations, compositing
- [NumPy](https://numpy.org/) : fast array math for frame blending

---

## 🙋 Author

Made with curiosity and a bit of magic. ✨  
Feel free to fork, star ⭐, and share your own cloak experiments
