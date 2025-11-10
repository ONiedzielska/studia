import os, sys
import numpy as np
import cv2
import matplotlib.pyplot as plt
from matplotlib.widgets import Button

data_dir = "data"
src = os.path.join(data_dir, "image.png")
img = cv2.imread(src)
if img is None:
    print("no file:", src)
    sys.exit(1)

rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

fig, ax = plt.subplots(figsize=(5,5))
plt.subplots_adjust(bottom=0.2)
ax.axis("off")
ax.set_title("Original")
img_plot = ax.imshow(rgb)

is_proc = False
processed = None

def make_processed():
    scale = cv2.resize(img, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(scale, cv2.COLOR_BGR2GRAY)
    rotate = cv2.rotate(gray, cv2.ROTATE_90_CLOCKWISE)
    return rotate

def show_original():
    global is_proc
    img_plot.set_data(rgb)
    img_plot.set_cmap(None)
    ax.set_title("Original")
    fig.canvas.draw_idle()
    is_proc = False

def show_processed():
    global is_proc, processed
    if processed is None:
        processed = make_processed()
    img_plot.set_data(processed)
    img_plot.set_cmap("gray")
    img_plot.set_clim(0, 255)
    ax.set_title("Processed")
    fig.canvas.draw_idle()
    is_proc = True

def on_key(e):
    if e.key in ("left", "right"):
        if is_proc:
            show_original()
        else:
            show_processed()
    if e.key == "escape":
        plt.close(fig)

ax_o = plt.axes([0.12, 0.06, 0.33, 0.1])
ax_p = plt.axes([0.55, 0.06, 0.33, 0.1])
b1 = Button(ax_o, "Original")
b2 = Button(ax_p, "Processed")
b1.on_clicked(lambda _: show_original())
b2.on_clicked(lambda _: show_processed())
cid = fig.canvas.mpl_connect("key_press_event", on_key)

show_original()
plt.show()

rot2 = make_processed()

out_csv_100 = os.path.join(data_dir, "matrix_100x100.csv")
out_csv_full = os.path.join(data_dir, "matrix_full.csv")
out_png = os.path.join(data_dir, "image_processed.png")

mat100 = cv2.resize(rot2, (100, 100), interpolation=cv2.INTER_AREA)
print("100x100 shape:", mat100.shape)
np.savetxt(out_csv_100, mat100.astype(np.int32), fmt="%d", delimiter=",")
print("saved 100x100 csv:", out_csv_100)

print("full shape:", rot2.shape)
np.savetxt(out_csv_full, rot2.astype(np.int32), fmt="%d", delimiter=",")
print("saved full csv:", out_csv_full)

ok = cv2.imwrite(out_png, rot2)
print("saved image:" if ok else "image save failed:", out_png)
