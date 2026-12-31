import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

INPUT_IMAGE = "IMG_3847.jpeg"
OUTPUT_IMAGE = "polnareff_eu_te_amo.png"

TEXT = "eu te amo"
CELL_W = 36          # Menor = mais detalhes do rosto e dos óculos
CELL_H = 12          # Altura de cada linha
BG_COLOR = (10, 8, 6)
SCALE_OUTPUT = 2


def load_font(size):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def main():
    if not os.path.exists(INPUT_IMAGE):
        raise FileNotFoundError(f"Imagem '{INPUT_IMAGE}' não encontrada na raiz do repositório.")

    img = Image.open(INPUT_IMAGE).convert("RGB")
    orig_w, orig_h = img.size

    cols = max(1, orig_w // CELL_W)
    rows = max(1, orig_h // CELL_H)

    small = img.resize((cols, rows), Image.Resampling.BOX)
    colors = np.asarray(small, dtype=np.uint8)

    out_w = cols * CELL_W * SCALE_OUTPUT
    out_h = rows * CELL_H * SCALE_OUTPUT

    canvas = Image.new("RGB", (out_w, out_h), BG_COLOR)
    draw = ImageDraw.Draw(canvas)
    font = load_font(max(8, int(CELL_H * 0.9 * SCALE_OUTPUT)))

    for r in range(rows):
        y = r * CELL_H * SCALE_OUTPUT
        for c in range(cols):
            rgb = tuple(int(v) for v in colors[r, c])
            if sum(rgb) < 28:
                continue
            x = c * CELL_W * SCALE_OUTPUT
            draw.text((x, y), TEXT, fill=rgb, font=font)

    canvas.save(OUTPUT_IMAGE, quality=95)
    print(f"Gerado: {OUTPUT_IMAGE} ({out_w}x{out_h})")


if __name__ == "__main__":
    main()
