import os, sys
import urllib.request
import numpy as np
import cv2
import matplotlib.pyplot as plt

data_dir = "data"
os.makedirs(data_dir, exist_ok=True)

url = "https://upload.wikimedia.org/wikipedia/commons/5/54/Underexposed_cat.jpg"
img_path = os.path.join(data_dir, "remote_image.jpg")

force_download = True

if force_download or not os.path.exists(img_path):
    print("downloading image...")

    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as response:
        data = response.read()

    print("downloaded bytes:", len(data))

    with open(img_path, "wb") as f:
        f.write(data)

img = cv2.imread(img_path)
if img is None:
    print("no file:", img_path)
    sys.exit(1)

rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

def assess_quality(gray_img):
    mean = float(np.mean(gray_img))
    std = float(np.std(gray_img))

    print("mean brightness:", round(mean, 2))
    print("contrast (std):", round(std, 2))
    print("thresholds: under<75, over>185, low_contrast<std<40")

    is_under = mean < 75
    is_over = mean > 185    
    is_lowc = std < 40

    if is_under and is_lowc:
        return "underexposed + low contrast"
    if is_over and is_lowc:
        return "overexposed + low contrast"
    if is_under:
        return "underexposed"
    if is_over:
        return "overexposed"
    if is_lowc:
        return "low contrast"
    return "good quality"

def improve_quality_color(bgr_img):
    lab = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l2 = clahe.apply(l)
    lab2 = cv2.merge((l2, a, b))
    out = cv2.cvtColor(lab2, cv2.COLOR_LAB2BGR)
    return out

quality = assess_quality(gray)
print("image quality:", quality)

improved_rgb = None
improved_bgr = None

if quality != "good quality":
    improved_bgr = improve_quality_color(img)
    improved_rgb = cv2.cvtColor(improved_bgr, cv2.COLOR_BGR2RGB)

fig, ax = plt.subplots(2, 2, figsize=(10, 7))

ax[0, 0].hist(gray.ravel(), bins=256, range=(0, 256))
ax[0, 0].set_title("Intensity histogram")

colors = ("r", "g", "b")
for i, c in enumerate(colors):
    ax[0, 1].hist(rgb[:, :, i].ravel(), bins=256, range=(0, 256), color=c, alpha=0.6)
ax[0, 1].set_title("RGB channels")

ax[1, 0].imshow(rgb)
ax[1, 0].axis("off")
ax[1, 0].set_title("Original")

ax[1, 1].axis("off")
if improved_rgb is not None:
    ax[1, 1].imshow(improved_rgb)
    ax[1, 1].set_title("Improved")
else:
    ax[1, 1].text(0.5, 0.5, "Improved (n/a)", ha="center", va="center")
    ax[1, 1].set_title("Improved")

plt.tight_layout()
plt.show()

if improved_bgr is not None:
    out_path = os.path.join(data_dir, "image_improved.png")
    ok = cv2.imwrite(out_path, improved_bgr)
    print("saved image:" if ok else "image save failed:", out_path)

