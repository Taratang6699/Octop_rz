"""Rebuild Rongzhi image assets from the two original images at repository root."""

import base64
import io
from pathlib import Path

import numpy as np
from PIL import Image

repo = Path(__file__).resolve().parents[1]
out = repo


def prepare(source, bottom):
    image = Image.open(source).convert("RGBA")
    image = image.crop((0, 0, image.width, bottom))
    a = np.array(image)
    rgb = a[:, :, :3].astype(float)
    chroma = rgb.max(axis=2) - rgb.min(axis=2)
    alpha = np.minimum(a[:, :, 3], np.clip((chroma - 35) / 35, 0, 1) * 255)
    a[:, :, 3] = alpha.astype("uint8")
    clean = Image.fromarray(a)
    visible = Image.fromarray(((alpha > 100) & (chroma > 45)).astype("uint8") * 255)
    clean = clean.crop(visible.getbbox())
    pad = round(max(clean.size) * 0.025)
    canvas = Image.new("RGBA", (clean.width + 2 * pad, clean.height + 2 * pad))
    canvas.alpha_composite(clean, (pad, pad))
    return canvas


wordmark = prepare(repo / "融智Logo设计.jpeg", 1300)
mark = prepare(repo / "融智Logo设计 (1).jpeg", 1420)


def png(image, target, size):
    copy = image.copy()
    copy.thumbnail(size, Image.Resampling.LANCZOS)
    copy.save(repo / target)
    return copy


for folder in ["dashboard/public", "desktop/src/renderer/src/assets"]:
    for theme in ["dark", "white"]:
        png(wordmark, f"{folder}/logo_horizontal_{theme}.png", (1200, 600))


def tile(size):
    canvas = Image.new("RGBA", (size, size))
    image = mark.copy()
    image.thumbnail((round(size * 0.88), round(size * 0.88)), Image.Resampling.LANCZOS)
    canvas.alpha_composite(image, ((size - image.width) // 2, (size - image.height) // 2))
    return canvas


for name, size in [("apple-touch-icon.png", 180), ("pwa-192.png", 192), ("pwa-512.png", 512)]:
    image = tile(size)
    # Opaque light tile also provides a safe background for maskable PWA icons.
    background = Image.new("RGBA", image.size, "#ffffff")
    background.alpha_composite(image)
    background.convert("RGB").save(repo / "dashboard/public" / name)

icon = tile(1024)
icon.save(repo / "desktop/src/resources/icon.png")
icon.save(
    repo / "desktop/src/resources/icon.ico",
    sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
)
icon.save(
    repo / "desktop/src/resources/icon.icns",
    sizes=[(16, 16), (32, 32), (64, 64), (128, 128), (256, 256), (512, 512), (1024, 1024)],
)


def svg(image):
    b = io.BytesIO()
    image.save(b, format="PNG")
    data = base64.b64encode(b.getvalue()).decode()
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{image.width}" height="{image.height}" viewBox="0 0 {image.width} {image.height}"><title>融智</title><image width="{image.width}" height="{image.height}" href="data:image/png;base64,{data}"/></svg>\n'


for name in ["logo_mark.svg", "favico.svg", "logo_vertical_dark.svg", "logo_vertical_white.svg"]:
    (repo / "dashboard/public" / name).write_text(svg(tile(512)), encoding="utf-8")
(repo / "docs/assets/octop-logo.svg").write_text(svg(tile(512)), encoding="utf-8")
# Export a compact preview of the exact assets used by the app.
preview = Image.new("RGB", (900, 460), "#ffffff")
preview.paste("#181c26", (450, 0, 900, 460))
for x in [0, 450]:
    logo = wordmark.copy()
    logo.thumbnail((360, 190), Image.Resampling.LANCZOS)
    preview.paste(logo, (x + (450 - logo.width) // 2, 35), logo)
    logo = tile(150)
    preview.paste(logo, (x + 150, 265), logo)
out.mkdir(parents=True, exist_ok=True)
preview.save(out / "融智品牌预览.png")
print("Wordmark:", wordmark.size, "Icon:", mark.size)
print("Updated image assets only; restore titles and source references using the branding guide.")
