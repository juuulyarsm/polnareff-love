import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

INPUT_IMAGE = "IMG_3847.jpeg"
OUTPUT_GIF = "polnareff_eu_te_amo.gif"

TEXT = "eu te amo"
CELL_W = 36
CELL_H = 12
BG_COLOR = (10, 8, 6)
SCALE_OUTPUT = 2
FRAMES = 24
DURATION_MS = 85


def load_font(size):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def main():
    if not os.path.exists(INPUT_IMAGE):
        raise FileNotFoundError(f"Imagem '{INPUT_IMAGE}' não encontrada.")

    img = Image.open(INPUT_IMAGE).convert("RGB")
    orig_w, orig_h = img.size

    cols = max(1, orig_w // CELL_W)
    rows = max(1, orig_h // CELL_H)

    small = img.resize((cols, rows), Image.Resampling.BOX)
    colors = np.asarray(small, dtype=np.float32)

    out_w = cols * CELL_W * SCALE_OUTPUT
    out_h = rows * CELL_H * SCALE_OUTPUT
    font = load_font(max(8, int(CELL_H * 0.9 * SCALE_OUTPUT)))
    step_x = CELL_W * SCALE_OUTPUT
    step_y = CELL_H * SCALE_OUTPUT

    frames = []
    for f in range(FRAMES):
        t = f / FRAMES
        phase = t * 2.0 * np.pi

        # Revelação gradual nos primeiros 30% do loop
        reveal = min(1.0, t / 0.30) if t > 0 else 0.15
        # Rolagem horizontal suave (em frações de coluna para manter o loop fechado)
        scroll_cols = int(round(np.sin(phase) * 1.5))
        # Zoom subtil (1.00 -> 1.06 -> 1.00)
        zoom = 1.0 + 0.06 * (0.5 - 0.5 * np.cos(phase))

        canvas = Image.new("RGB", (out_w, out_h), BG_COLOR)
        draw = ImageDraw.Draw(canvas)

        for r in range(rows):
            y = r * step_y
            row_norm = r / max(1, rows - 1)
            wave = 0.70 + 0.30 * np.sin(phase + r * 0.28)

            for c in range(cols):
                rgb = colors[r, c]
                if rgb.sum() < 28:
                    continue

                # Revela por varredura diagonal/vertical no início
                threshold = (row_norm * 0.75) + ((c / max(1, cols - 1)) * 0.25)
                if reveal < threshold:
                    continue

                pulse = wave * (0.82 + 0.18 * np.cos(phase - c * 0.20))
                tinted = tuple(int(np.clip(v * pulse, 0, 255)) for v in rgb)
                x = (c + scroll_cols) * step_x
                draw.text((x, y), TEXT, fill=tinted, font=font)

        if zoom > 1.001:
            zw = int(out_w * zoom)
            zh = int(out_h * zoom)
            zoomed = canvas.resize((zw, zh), Image.Resampling.BILINEAR)
            left = (zw - out_w) // 2
            top = (zh - out_h) // 2
            canvas = zoomed.crop((left, top, left + out_w, top + out_h))

        frames.append(canvas.convert("P", palette=Image.Palette.ADAPTIVE, colors=256))

    frames[0].save(
        OUTPUT_GIF,
        save_all=True,
        append_images=frames[1:],
        duration=DURATION_MS,
        loop=0,
        optimize=False,
    )
    print(f"GIF gerado: {OUTPUT_GIF} ({FRAMES} frames)")


if __name__ == "__main__":
    main()
