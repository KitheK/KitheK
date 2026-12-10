"""The illuminated L from Mulier, Lettres et Enseignes p.01, lifted off the paper as an alpha mask."""
import numpy as np, cv2
from PIL import Image
SRC = '/workspace/libretto-font/references/mulier-lettres-et-enseignes/mulier-p01.jpg'
def make(out, ink=(0, 0, 0), tint=(16, 61, 255), tint_a=0.16, scale=3):
    im = Image.open(SRC).convert('L').crop((140, 140, 360, 470))
    im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    paper = np.percentile(a, 90)
    alpha = np.clip((paper - 12 - a) / (paper - 60), 0, 1) ** 0.8
    m = (alpha > 0.2).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    sil = np.zeros_like(m); cv2.drawContours(sil, [c for c in cnts if cv2.contourArea(c) > 400], -1, 255, -1)
    sil = cv2.GaussianBlur(sil, (5, 5), 0).astype(np.float32) / 255
    h, w = a.shape; rgba = np.zeros((h, w, 4), np.float32)
    ta = sil * tint_a
    A = alpha + ta * (1 - alpha)
    for i in range(3):
        rgba[..., i] = (ink[i] * alpha + tint[i] * ta * (1 - alpha)) / np.maximum(A, 1e-6)
    rgba[..., 3] = A * 255
    Image.fromarray(rgba.clip(0, 255).astype(np.uint8)).save(out, optimize=True)
    return w, h
if __name__ == '__main__':
    print(make('/workspace/gh-v2-work/L-test.png'))
