import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

import cover


def bottle(path):
    im = Image.new('RGBA', (200, 400), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((20, 20, 180, 390), 40, fill=(40, 120, 90, 255))
    im.save(path)


with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    bottle(base / 'a.png')
    spec = {'products': ['a.png', 'a.png'], 'title': 'MỘT TIÊU ĐỀ RẤT DÀI ' * 6,
            'subtitle': 'Phụ đề tiếng Việt ' * 6, 'logo': 'a.png', 'out': 'out/x.jpg'}
    assert cover.make(spec, base).size == (1200, 900)

    (base / 'c.json').write_text(json.dumps([spec]), encoding='utf-8')
    subprocess.run([sys.executable, cover.__file__, str(base / 'c.json')], check=True)
    assert (base / 'out' / 'x.jpg').exists()

    try:
        cover.make({**spec, 'products': ['missing.png']}, base)
        raise AssertionError('missing product accepted')
    except FileNotFoundError as e:
        assert 'missing.png' in str(e)

print('ok')
