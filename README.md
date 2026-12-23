# podium-cover

Make a 1200x900 blog cover from transparent product PNGs: backdrop, podium, contact shadows, gradient title, subtitle and optional logo.

![sample](examples/output/sample.jpg)

## Use

```
pip install -r requirements.txt
python cover.py examples/covers.json
```

The config file is a list of covers. Paths are relative to the config file.

| Key | Required | Meaning |
|-----|----------|---------|
| `products` | yes | PNG files with transparent background, left to right |
| `title` | yes | Shrinks to fit |
| `out` | yes | Output image, e.g. `output/cover.jpg` |
| `subtitle` | no | Text in a coloured pill |
| `logo` | no | Image placed top right |
| `light`, `deep`, `ink` | no | Backdrop top, backdrop bottom, text colour |
| `font` | no | Path to a `.ttf`; default is a bold system font |

Test: `python test_cover.py`

License: MIT
