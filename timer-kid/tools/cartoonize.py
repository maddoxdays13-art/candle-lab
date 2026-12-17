"""Turn a rendered 3D-style background into a flat, inked cartoon look.
usage: python3 -I cartoonize.py in.png out.png [strength]"""
import sys, cv2, numpy as np
src, dst = sys.argv[1], sys.argv[2]
line_strength = float(sys.argv[3]) if len(sys.argv) > 3 else 0.85
img = cv2.imread(src)
img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
# 1) flatten color regions (painterly), keep big shapes
flat = cv2.pyrMeanShiftFiltering(img, sp=8, sr=16, maxLevel=2)
for _ in range(3):
    flat = cv2.bilateralFilter(flat, 11, 30, 11)
# 2) cel-shade: quantize brightness in HSV, boost saturation a touch
hsv = cv2.cvtColor(flat, cv2.COLOR_BGR2HSV).astype(np.float32)
levels = 14
hsv[..., 2] = np.round(hsv[..., 2] / 255.0 * levels) / levels * 255.0
hsv[..., 1] = np.clip(hsv[..., 1] * 1.18, 0, 255)
flat = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)
# 3) ink lines from edges of the smoothed image
gray = cv2.cvtColor(cv2.GaussianBlur(img, (0, 0), 1.6), cv2.COLOR_BGR2GRAY)
edges = cv2.adaptiveThreshold(cv2.medianBlur(gray, 5), 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 13, 6)
edges = cv2.morphologyEx(255 - edges, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))   # drop speckle
edges = cv2.dilate(edges, np.ones((3, 3), np.uint8))
edges = cv2.GaussianBlur(edges, (0, 0), 0.8).astype(np.float32) / 255.0
ink = np.array([28, 20, 24], np.float32)  # warm near-black
out = flat.astype(np.float32) * (1 - edges[..., None] * line_strength) + ink * (edges[..., None] * line_strength)
cv2.imwrite(dst, np.clip(out, 0, 255).astype(np.uint8))
print('wrote', dst, out.shape)
