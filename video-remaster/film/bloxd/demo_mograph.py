"""Quick look at the compositor: a browser zoom with cursor + highlight, then
hanging polaroids with a headline. Renders stills and a short clip to work/."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
from comp import (K, W, H, Browser, Camera, Cursor, Marker, Polaroid, Scene, Stroke, Text, Wall, spring, swing,
                  drift, add, YELLOW, RED)  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
WORK = os.path.join(ROOT, "work", "bloxd")
OUT = os.path.join(WORK, "demo")
os.makedirs(OUT, exist_ok=True)


def screen_scene():
    br = Browser(os.path.join(WORK, "web", "yt_search_bloxd.png"), w=1500, url="youtube.com/results?search_query=bloxd",
                 x=960, y=K((0, 600), (0.7, 540, "out")), opacity=K((0, 0), (0.25, 1)))
    px = lambda x, y: br.at_page(x, y)  # noqa: E731
    title = px(1224, 228)
    views = px(1222, 282)

    mk = Marker(170 * br.page_scale, 30 * br.page_scale, at=2.35, dur=0.35, parent=br, x=views[0] - 4, y=views[1] - 2)
    ring = Stroke(240 * br.page_scale, 70 * br.page_scale, kind="ellipse", at=2.8, dur=0.45, width=5, parent=br,
                  x=views[0] + 82 * br.page_scale, y=views[1] + 13 * br.page_scale)
    cur = Cursor(clicks=[1.75], size=0.55, parent=br, x=K((0.4, 1300), (1.6, title[0] + 300, "io")), y=K((0.4, 700), (1.6, title[1] + 10, "io")),
                 opacity=K((0.3, 0), (0.5, 1)))
    # camera: wide, then push into the first result
    wx, wy = 960 - 750 + title[0] + 220, 540 - 449 + title[1] + 30
    cam = Camera(zoom=K((0, 1.0), (1.2, 1.0), (2.1, 2.3, "expo_io")), cx=K((1.2, 960), (2.1, wx, "expo_io")),
                 cy=K((1.2, 540), (2.1, wy, "expo_io")))
    cam.shake(2.1, 0.3, 8)
    return Scene(4.0, bg=Wall(), layers=[br, mk, ring, cur], camera=cam, flashes=[(0.0, 0.35, 0.9)], mblur=[(1.3, 2.05, 3)],
                 name="screen")


def polaroid_scene():
    T = os.path.join(WORK, "thumbs")
    specs = [("TFCOY9Ur1JU.jpg", "pay to win?", 430, 0.3, -9, None), ("Yp_Duy5rMTU.jpg", "perma banned", 960, 0.55, 5, (0, 60, 640, 420)),
             ("Yv3InG-RTMM.jpg", "copyright strike", 1490, 0.8, -4, None)]
    layers = []
    for i, (f, cap, x, t0, amp, crop) in enumerate(specs):
        layers.append(Polaroid(os.path.join(T, f), w=440, caption=cap, string=120, photo_crop=crop, x=add(x, drift(4, 0.15, i)),
                               y=spring(t0, -700, 300, freq=1.3, damp=0.35),
                               rot=add(swing(t0 + 0.2, amp, freq=0.7, damp=0.8), drift(0.6, 0.2, 10 + i))))
    head = Text("THE BLOXD.IO SITUATION", px=104, face="anton", at=1.6, y=900, colors={1: YELLOW})
    cam = Camera(zoom=K((0, 1.06), (4.5, 1.0, "out")))
    return Scene(4.5, bg=Wall(kind="cork", tint=(0.22, 0.17, 0.13), seed=4), layers=layers + [head], camera=cam,
                 flashes=[(0.0, 0.3, 0.8)])


if __name__ == "__main__":
    for sc in (screen_scene(), polaroid_scene()):
        for t in (0.5, 2.6, 3.5):
            t0 = time.time()
            sc.still(t, os.path.join(OUT, f"{sc.name}_{t:.1f}.jpg"))
            print(sc.name, t, f"{time.time() - t0:.2f}s/frame")
    if "--clip" in sys.argv:
        for sc in (screen_scene(), polaroid_scene()):
            t0 = time.time()
            sc.render(os.path.join(OUT, f"{sc.name}.mp4"))
            print("rendered", sc.name, f"{time.time() - t0:.1f}s")
