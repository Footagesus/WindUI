"""Typography layers for the remaster, rendered with Pillow at 2560x1440.
Each function returns a float32 RGBA image (straight alpha, 0..1) that the
renderer composites per frame with its own opacity curve.

Design rules
- Bone white (#E8E2D6) on near-black; one plain, human sans-serif (Inter) for
  everything: no decorative serifs, no monospace, no "brand" look.
- No motion graphics tricks: text appears and leaves by opacity only, slowly.
- Generous tracking on capitals, nothing bold, nothing glowing.
"""
from __future__ import annotations

import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda n: os.path.join(HERE, "fonts", n)  # noqa: E731
BONE = (232, 226, 214)
ASH = (168, 162, 152)
W, H = 2560, 1440


def _font(name, size):
    return ImageFont.truetype(F(name), size)


def _tracked(draw, xy, text, font, fill, tracking=0.0, anchor_center=True):
    """Draw text with letter spacing (tracking in em). Returns width."""
    widths = [draw.textlength(c, font=font) for c in text]
    em = font.size
    total = sum(widths) + tracking * em * (len(text) - 1)
    x, y = xy
    if anchor_center:
        x -= total / 2
    for c, wdt in zip(text, widths):
        draw.text((x, y), c, font=font, fill=fill, anchor="ls")
        x += wdt + tracking * em
    return total


def _to_rgba(img):
    return np.asarray(img, np.float32) / 255.0


def chapter_card(numeral: str, title: str, w=W, h=H, lowercase=True):
    """Chapter card. Lowercase by default: Visual Venture sets its captions in
    lowercase (verified, research/03 A3), which reads quiet and diary-like."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cy = h // 2
    k = numeral.lower() if lowercase else numeral.upper()
    t = title.lower() if lowercase else title.upper()
    # kicker in words ("part two"): spaced roman numerals read like a pause icon
    _tracked(d, (w / 2, cy - 70), k, _font("Inter-Regular.ttf", 32), ASH + (255,), tracking=0.10)
    d.line([(w / 2 - 70, cy - 28), (w / 2 + 70, cy - 28)], fill=ASH + (200,), width=2)
    if lowercase:   # draw the whole string so the font's own kerning is kept
        d.text((w / 2, cy + 58), t, font=_font("Inter-Medium.ttf", 84), fill=BONE + (255,), anchor="ms")
    else:
        _tracked(d, (w / 2, cy + 58), t, _font("Inter-Medium.ttf", 80), BONE + (255,), tracking=0.14)
    return _to_rgba(im)


def context_card(lines, w=W, h=H):
    """Calm, specific, short. Documentary context belongs inside the video."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = _font("Inter-Regular.ttf", 46)
    lh = 72
    y0 = h / 2 - (len(lines) - 1) * lh / 2 + 16
    for i, ln in enumerate(lines):
        d.text((w / 2, y0 + i * lh), ln, font=f, fill=BONE + (255,), anchor="ms")
    return _to_rgba(im)


def specimen_label(latin: str, record: str, w=W, h=H, x=150, y=None):
    """Field-record label, bottom-left: italic binomial + a mono line of record.
    Only facts that are verified for the footage go in `record`."""
    y = h - 170 if y is None else y
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(x, y - 58), (x + 64, y - 58)], fill=ASH + (210,), width=2)
    d.text((x, y), latin, font=_font("Inter-Italic.ttf", 44), fill=BONE + (255,), anchor="ls")
    _tracked(d, (x, y + 52), record.upper(), _font("Inter-Regular.ttf", 25), (208, 202, 191, 255), tracking=0.12,
             anchor_center=False)
    layer = _to_rgba(im)
    # scrim: a wide, heavily feathered darkening behind the text (never a box)
    import cv2
    m = np.zeros((h // 4, w // 4), np.float32)
    cv2.ellipse(m, (int((x + 330) / 4), int((y + 10) / 4)), (int(560 / 4), int(150 / 4)), 0, 0, 360, 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), 22)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR) * 0.55
    a_text = layer[..., 3]
    a = a_text + m * (1 - a_text)
    rgb = np.where(a[..., None] > 1e-6, layer[..., :3] * (a_text / np.maximum(a, 1e-6))[..., None], 0)
    return np.concatenate([rgb, a[..., None]], -1).astype(np.float32)


def caption(text: str, w=W, h=H, y=None, size=None):
    """Words heard in the footage (hidden-camera voices), set like Visual Venture's
    captions: lowercase, plain Inter, bottom centre, no box. A wide, heavily feathered
    darkening sits behind the line so it reads on any frame without looking like a bar.
    Sized for 2560x1440 and scaled with the frame."""
    k = h / 1440.0
    size = int(round((size or 46) * k))
    y = int(round(h - 150 * k)) if y is None else y
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = _font("Inter-Regular.ttf", size)
    t = text.lower()
    d.text((w / 2, y), t, font=f, fill=BONE + (255,), anchor="ms")
    tw = d.textlength(t, font=f)
    layer = _to_rgba(im)
    import cv2
    m = np.zeros((h // 4, w // 4), np.float32)
    cv2.ellipse(m, (int(w / 8), int((y - size * 0.35) / 4)), (int((tw / 2 + 120 * k) / 4), int(70 * k / 4)),
                0, 0, 360, 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), 16 * k)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR) * 0.42
    a_text = layer[..., 3]
    a = a_text + m * (1 - a_text)
    rgb = np.where(a[..., None] > 1e-6, layer[..., :3] * (a_text / np.maximum(a, 1e-6))[..., None], 0)
    return np.concatenate([rgb, a[..., None]], -1).astype(np.float32)


def end_card(line1: str, line2: str = "", w=W, h=H):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2), line1, font=_font("Inter-Regular.ttf", 62), fill=BONE + (255,), anchor="ms")
    if line2:
        _tracked(d, (w / 2, h / 2 + 90), line2.upper(), _font("Inter-Light.ttf", 26), ASH + (255,), tracking=0.3)
    return _to_rgba(im)


def composite(frame, layer, opacity):
    """frame: float RGB (h,w,3); layer: float RGBA straight alpha."""
    if opacity <= 0:
        return frame
    a = layer[..., 3:4] * opacity
    return frame * (1 - a) + layer[..., :3] * a


def opacity_curve(t, t_in, t_out, fade_in=1.2, fade_out=1.0):
    """Sine-eased fade in/out; 0 outside [t_in, t_out]."""
    import math
    if t < t_in or t > t_out:
        return 0.0
    a = min(1.0, (t - t_in) / fade_in) if fade_in > 0 else 1.0
    b = min(1.0, (t_out - t) / fade_out) if fade_out > 0 else 1.0
    e = lambda x: 0.5 - 0.5 * math.cos(math.pi * x)  # noqa: E731
    return e(a) * e(b)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, HERE)
    import look as L
    out = os.path.join(HERE, "..", "process")
    bg = np.full((H, W, 3), 0.045, np.float32)
    g = L.GrainBank(W, H, n=1)
    vig = L.vignette_mask(W, H, 0.35)[..., None]
    samples = {
        "07_card_chapter.jpg": chapter_card("Part two", "The Line"),
        "08_card_context.jpg": context_card(["This film shows real footage of animals in distress.",
                                             "It is shown to witness what happens, not to shock."]),
        "09_card_specimen.jpg": specimen_label("Gallus gallus domesticus", "Domestic chicken  ·  day one"),
    }
    for name, layer in samples.items():
        fr = g.apply(bg.copy(), strength=0.035) * vig
        fr = composite(fr, layer, 1.0)
        Image.fromarray((np.clip(fr, 0, 1) * 255).astype(np.uint8)).resize((1280, 720), Image.LANCZOS).save(
            os.path.join(out, name), quality=92)
        print(name)
