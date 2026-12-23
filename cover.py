"""1200x900 blog cover: backdrop, podium, transparent product PNGs, gradient title."""
import colorsys
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFilter, ImageFont

W, H = 1200, 900
# System fonts, so none is redistributed: Windows, then Linux, then macOS.
FONTS = ('segoeuib.ttf', 'arialbd.ttf', 'DejaVuSans-Bold.ttf', 'Arial Bold.ttf')


def font(size, path=None):
    for name in (path,) if path else FONTS:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    raise OSError(f'no usable font ({path or ", ".join(FONTS)}); set "font" to a .ttf path')


def fit(draw, text, size, width, path):
    """Largest font up to size that fits text in width."""
    while size > 8 and draw.textlength(text, font=font(size, path)) > width:
        size -= 2
    return font(size, path)


def mix(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def soft(canvas, box, color, alpha, blur):
    layer = Image.new('RGBA', canvas.size, color + (0,))
    ImageDraw.Draw(layer).ellipse(box, fill=color + (alpha,))
    canvas.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))


def backdrop(light, deep):
    t = np.linspace(0, 1, H)[:, None, None]
    rows = np.array(light) * (1 - t) + np.array(deep) * t
    return Image.fromarray(np.repeat(rows, W, 1).astype(np.uint8)).convert('RGBA')


def podium(c, light, deep):
    x0, x1, top, ry, depth = 90, 1110, 790, 52, 90
    soft(c, (x0 - 20, top + depth - 40, x1 + 20, top + depth + 60), mix(deep, (0, 0, 0), .45), 120, 22)
    side = mix(light, deep, .75)
    d = ImageDraw.Draw(c)
    d.ellipse((x0, top + depth - ry, x1, top + depth + ry), fill=side)
    d.rectangle((x0, top, x1, top + depth), fill=side)
    d.ellipse((x0, top - ry, x1, top + ry), fill=mix(light, (255, 255, 255), .7), outline=(255, 255, 255), width=3)


def grad_fill(c, mask, ink, boost):
    """Fill the mask with a horizontal gradient: ink -> brighter shade -> ink."""
    box = mask.getbbox()
    if not box:
        return
    h, s, v = colorsys.rgb_to_hsv(*(n / 255 for n in ink))
    bright = np.array(colorsys.hsv_to_rgb((h - .025) % 1, s * .92, min(1, v * boost))) * 255
    t = np.clip((np.arange(W) - box[0]) / (box[2] - box[0]), 0, 1)
    k = (np.sin(t * np.pi) ** 1.3)[:, None]
    row = np.array(ink) * (1 - k) + bright * k
    grad = Image.fromarray(np.repeat(row[None], H, 0).astype(np.uint8)).convert('RGBA')
    c.paste(grad, (0, 0), mask)


def load(base, name):
    """RGBA image cropped to its visible pixels."""
    path = base / name
    if not path.is_file():
        raise FileNotFoundError(f'image not found: {path}')
    im = Image.open(path).convert('RGBA')
    box = im.getchannel('A').getbbox()
    if not box:
        raise ValueError(f'image is fully transparent: {path}')
    return im.crop(box)


def make(spec, base):
    base = Path(base)
    light = ImageColor.getrgb(spec.get('light', '#ffecE8'))[:3]
    deep = ImageColor.getrgb(spec.get('deep', '#ecb0a6'))[:3]
    ink = ImageColor.getrgb(spec.get('ink', '#922a34'))[:3]
    path = spec.get('font')
    products = [load(base, n) for n in spec['products']]
    if not products:
        raise ValueError('"products" is empty')

    c = backdrop(light, deep)
    for box, alpha in (((-120, 560, 200, 880), 110), ((1010, 230, 1270, 490), 90), ((60, 250, 150, 340), 130)):
        soft(c, box, (255, 255, 255), alpha, 40)
    podium(c, light, deep)

    gap = 30
    height = max(p.height for p in products)
    widths = sum(p.width for p in products)
    k = min(505 / height, (960 - gap * (len(products) - 1)) / widths)
    sized = [p.resize((max(1, round(p.width * k)), max(1, round(p.height * k))), Image.LANCZOS) for p in products]
    x = (W - sum(p.width for p in sized) - gap * (len(sized) - 1)) // 2
    for p in sized:
        soft(c, (x - 8, 794, x + p.width + 8, 828), mix(deep, (0, 0, 0), .6), 150, 9)
        c.alpha_composite(p, (x, 812 - p.height))
        x += p.width + gap

    if spec.get('logo'):
        logo = load(base, spec['logo'])
        logo.thumbnail((250, 100))
        c.alpha_composite(logo, (W - logo.width - 34, 28))

    d = ImageDraw.Draw(c)
    mask = Image.new('L', c.size, 0)
    ImageDraw.Draw(mask).text((W / 2, 170), spec['title'], font=fit(d, spec['title'], 66, 1100, path),
                              fill=255, anchor='mm')
    grad_fill(c, mask, ink, 1.75)

    if spec.get('subtitle'):
        f = fit(d, spec['subtitle'], 32, 1040, path)
        width = d.textlength(spec['subtitle'], font=f) + 60
        mask = Image.new('L', c.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle(((W - width) / 2, 233, (W + width) / 2, 291), 29, fill=255)
        grad_fill(c, mask, ink, 1.6)
        d.text((W / 2, 261), spec['subtitle'], font=f, fill='white', anchor='mm')
    return c.convert('RGB')


def main(argv):
    if len(argv) != 1:
        sys.exit('usage: python cover.py covers.json')
    config = Path(argv[0])
    for spec in json.loads(config.read_text(encoding='utf-8-sig')):
        out = config.parent / spec['out']
        out.parent.mkdir(parents=True, exist_ok=True)
        make(spec, config.parent).save(out, quality=92)
        print(out)


if __name__ == '__main__':
    main(sys.argv[1:])
