import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

INPUT_IMAGE = "IMG_3847.jpeg"
OUTPUT_GIF = "polnareff_eu_te_amo.gif"

TEXT = "eu te amo "
CELL_H = 8                  # Menor = mais detalhe no rosto e nos óculos
BG_COLOR = (10, 8, 6)
SCALE_OUTPUT = 2
FRAMES = 16
DURATION_MS = 95
BRIGHTNESS_BOOST = 1.25
SATURATION_BOOST = 1.20
MIN_LUMA = 22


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
    img = ImageEnhance.Brightness(img).enhance(BRIGHTNESS_BOOST)
    img = ImageEnhance.Color(img).enhance(SATURATION_BOOST)

    orig_w, orig_h = img.size
    font_size = max(8, int(CELL_H * 0.92 * SCALE_OUTPUT))
    font = load_font(font_size)

    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    bbox = probe.textbbox((0, 0), TEXT, font=font)
    step_x = max(12, int(bbox[2] - bbox[0]))
    step_y = max(8, int(CELL_H * SCALE_OUTPUT))

    cols = max(1, (orig_w * SCALE_OUTPUT) // step_x)
    rows = max(1, (orig_h * SCALE_OUTPUT) // step_y)

    out_w = cols * step_x
    out_h = rows * step_y

    # Amostra a imagem mantendo a proporção exata da grelha
    sampled = img.resize((cols, rows), Image.Resampling.BOX)
    colors = np.asarray(sampled, dtype=np.float32)
    luma = 0.299 * colors[:, :, 0] + 0.587 * colors[:, :, 1] + 0.114 * colors[:, :, 2]

    frames = []
    for f in range(FRAMES):
        t = f / FRAMES
        phase = t * 2.0 * np.pi

        # Revelação suave nos primeiros 25% do loop
        reveal = min(1.0, (f + 1) / max(1, int(FRAMES * 0.25)))
        # Deslocamento de fase sem arrastar o canvas inteiro
        phase_shift = int(round(t * cols))

        canvas = Image.new("RGB", (out_w, out_h), BG_COLOR)
        draw = ImageDraw.Draw(canvas)

        for r in range(rows):
            y = r * step_y
            row_norm = r / max(1, rows - 1)
            wave = 0.80 + 0.20 * np.sin(phase + r * 0.30)

            for c in range(cols):
                if luma[r, c] < MIN_LUMA:
                    continue

                threshold = (row_norm * 0.70) + ((c / max(1, cols - 1)) * 0.30)
                if reveal < threshold:
                    continue

                src_c = (c + phase_shift) % cols
                rgb = colors[r, src_c]
                pulse = wave * (0.88 + 0.12 * np.cos(phase - c * 0.22))
                tinted = tuple(int(np.clip(v * pulse, 0, 255)) for v in rgb)
                x = c * step_x
                draw.text((x, y), TEXT.rstrip(), fill=tinted, font=font)

        # Paleta fixa no primeiro frame reduz o "borrão" entre frames do GIF
        if f == 0:
            pal_img = canvas.convert("P", palette=Image.Palette.ADAPTIVE, colors=256)
            palette = pal_img.getpalette()
            frames.append(pal_img)
        else:
            q_img = Image.new("P", (out_w, out_h))
            q_img.putpalette(palette)
            frames.append(canvas.quantize(palette=q_img, dither=Image.Dither.FLOYDSTEINBERG))

    frames[0].save(
        OUTPUT_GIF,
        save_all=True,
        append_images=frames[1:],
        duration=DURATION_MS,
        loop=0,
        optimize=True,
    )
    print(f"GIF gerado: {OUTPUT_GIF} ({out_w}x{out_h}, {FRAMES} frames)")


if __name__ == "__main__":
    main()
