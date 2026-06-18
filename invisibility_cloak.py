import cv2
import numpy as np
import time

# CONFIG 
CLOAK_COLOR = "white"   # Change to "red" to use red cloth
SHOW_MASK   = False     # Press 'M' to toggle mask view
BLUR_EDGES  = True      # Smooth cloak edges for a cleaner effect
GHOST_MODE  = False     # Press 'G' to toggle semi-transparent ghost mode
GHOST_ALPHA = 0.4       # Transparency level in ghost mode (0.0 = invisible, 1.0 = solid)
# 


def get_cloak_mask(hsv_frame, color):
    """Return a binary mask for the chosen cloak color."""

    if color == "red":
        # Red wraps around hue 0/180 in HSV
        m1 = cv2.inRange(hsv_frame, np.array([0,  120, 70]), np.array([10,  255, 255]))
        m2 = cv2.inRange(hsv_frame, np.array([170,120, 70]), np.array([180, 255, 255]))
        mask = cv2.add(m1, m2)

    elif color == "white":
        # White = high value, low saturation
        mask = cv2.inRange(hsv_frame, np.array([0, 0, 200]), np.array([180, 40, 255]))

    elif color == "green":
        mask = cv2.inRange(hsv_frame, np.array([35, 80, 40]), np.array([85, 255, 255]))

    elif color == "blue":
        mask = cv2.inRange(hsv_frame, np.array([100, 80, 40]), np.array([140, 255, 255]))

    else:
        raise ValueError(f"Unknown cloak color: {color}")

    return mask


def refine_mask(mask):
    """Remove noise and fill holes in the mask."""
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN,  kernel, iterations=2)
    mask = cv2.morphologyEx(mask, cv2.MORPH_DILATE, kernel, iterations=1)
    return mask


def smooth_mask_edges(mask, blur_radius=21):
    """Feather the mask edges so the cloak blends naturally."""
    blurred = cv2.GaussianBlur(mask, (blur_radius, blur_radius), 0)
    return blurred


def draw_hud(frame, cloak_color, ghost_mode, show_mask, fps):
    """Overlay a minimal HUD with controls and live info."""
    h, w = frame.shape[:2]
    overlay = frame.copy()

    # Semi-transparent banner
    cv2.rectangle(overlay, (0, h - 90), (w, h), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.45, frame, 0.55, 0, frame)

    y = h - 65
    font  = cv2.FONT_HERSHEY_SIMPLEX
    small = 0.52
    color = (200, 200, 200)

    cv2.putText(frame, f"Cloak: {cloak_color.upper()}  |  FPS: {fps:.0f}",
                (12, y), font, small, (100, 230, 100), 1, cv2.LINE_AA)
    y += 22
    cv2.putText(frame, f"Ghost: {'ON' if ghost_mode else 'OFF'}  |  Mask: {'ON' if show_mask else 'OFF'}",
                (12, y), font, small, color, 1, cv2.LINE_AA)
    y += 22
    cv2.putText(frame, "[M] mask  [G] ghost  [S] screenshot  [ESC] quit",
                (12, y), font, small, color, 1, cv2.LINE_AA)

    return frame


# INIT
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(cv2.CAP_PROP_FRAME_WIDTH,  1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

print("⏳  Warming up camera …")
time.sleep(2)

# Capture background (rolling average over 60 frames)
print("📸  Capturing background — please step out of frame …")
bg_accumulator = None

for i in range(60):
    ret, frame = cap.read()
    if not ret:
        continue
    frame = np.flip(frame, axis=1).astype(np.float32)
    bg_accumulator = frame if bg_accumulator is None else cv2.accumulateWeighted(frame, bg_accumulator, 0.1)

background = bg_accumulator.astype(np.uint8)
print("✅  Background captured — you can step back in!\n")
print("Controls: [M] toggle mask | [G] ghost mode | [S] screenshot | [ESC] quit\n")

# State 
show_mask   = SHOW_MASK
ghost_mode  = GHOST_MODE
screenshot_n = 0
prev_time   = time.time()

# MAIN LOOP 
while cap.isOpened():
    ret, img = cap.read()
    if not ret:
        break

    img = np.flip(img, axis=1)

    # FPS counter 
    now  = time.time()
    fps  = 1.0 / max(now - prev_time, 1e-6)
    prev_time = now

    # Color masking
    hsv  = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = get_cloak_mask(hsv, CLOAK_COLOR)
    mask = refine_mask(mask)

    # Edge smoothing
    if BLUR_EDGES:
        mask_display = smooth_mask_edges(mask)          # feathered (3-channel float)
        alpha = mask_display.astype(np.float32) / 255.0
        alpha_3 = cv2.merge([alpha, alpha, alpha])
        bg_layer  = background.astype(np.float32)
        img_layer = img.astype(np.float32)
        blended   = (bg_layer * alpha_3 + img_layer * (1.0 - alpha_3)).astype(np.uint8)
    else:
        mask_inv = cv2.bitwise_not(mask)
        res1     = cv2.bitwise_and(background, background, mask=mask)
        res2     = cv2.bitwise_and(img, img, mask=mask_inv)
        blended  = cv2.add(res1, res2)

    #  Ghost mode 
    if ghost_mode:
        final_output = cv2.addWeighted(blended, 1 - GHOST_ALPHA, img, GHOST_ALPHA, 0)
    else:
        final_output = blended

    #  HUD 
    final_output = draw_hud(final_output, CLOAK_COLOR, ghost_mode, show_mask, fps)

    #  Optional mask debug view 
    if show_mask:
        mask_rgb = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
        final_output = np.hstack([final_output, mask_rgb])

    cv2.imshow("🪄 Invisibility Cloak v2", final_output)

    #  Key handling 
    key = cv2.waitKey(1) & 0xFF
    if key == 27:          # ESC → quit
        break
    elif key == ord('m'):  # M → toggle mask view
        show_mask = not show_mask
        print(f"Mask view: {'ON' if show_mask else 'OFF'}")
    elif key == ord('g'):  # G → toggle ghost mode
        ghost_mode = not ghost_mode
        print(f"Ghost mode: {'ON' if ghost_mode else 'OFF'}")
    elif key == ord('s'):  # S → screenshot
        fname = f"cloak_screenshot_{screenshot_n:03d}.png"
        cv2.imwrite(fname, final_output)
        screenshot_n += 1
        print(f"📷  Screenshot saved: {fname}")

cap.release()
cv2.destroyAllWindows()
