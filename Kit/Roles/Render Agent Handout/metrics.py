"""What look.py can see. Add a metric here and every stored example is measured again by itself.

METRICS: name -> (tolerance, what the number means, what to turn when a render misses it)
The tolerance is the smallest difference a viewer would notice; ranges are never narrower than it.
"""
import numpy as np
from PIL import Image, ImageFilter

LONG_SIDE = 640

METRICS = {
    "black":        (.02,  "luma of the darkest 5 %",                          "black level, fog, fill light"),
    "mid":          (.03,  "median luma",                                      "exposure, ambient light"),
    "bright":       (.05,  "luma of the brightest 5 %",                        "key strength, emissive strength"),
    "contrast":     (.05,  "bright minus black",                               "key-to-fill ratio"),
    "shadow_share": (.06,  "share of the picture darker than .18",             "fill light, shadow size, vignette"),
    "white_share":  (.01,  "share of the picture brighter than .90",           "emissive cap, bloom, highlight shoulder"),
    "chroma":       (.012, "mean colour strength (OkLab)",                     "saturation, light colour"),
    "shadow_green_red":   (.010, "shadow tint: minus green, plus red",         "ambient colour"),
    "shadow_blue_yellow": (.012, "shadow tint: minus blue, plus yellow",       "ambient colour"),
    "light_green_red":    (.012, "highlight tint: minus green, plus red",      "key and emissive colour"),
    "light_blue_yellow":  (.015, "highlight tint: minus blue, plus yellow",    "key and emissive colour"),
    "warm_share":   (.04,  "share of clearly red, orange or yellow pixels",    "lamps, fire, warm spill"),
    "cool_share":   (.06,  "share of clearly cyan, blue or violet pixels",     "moonlight, sky, cool fill"),
    "pink_share":   (.04,  "share of clearly pink or magenta pixels",          "rose spells and their spill"),
    "flat_share":   (.06,  "share of smooth areas without texture or shading", "band softness, texture strength"),
    "edge_share":   (.02,  "share of hard edges",                              "band hardness, outlines, detail"),
    "dark_lines":   (.010, "share of thin dark lines",                         "outline width and strength"),
    "glow":         (.03,  "light around bright things, against the rest",     "bloom size and strength"),
    "vignette":     (.08,  "how much darker corners are than the middle",      "vignette, framing light"),
}


def _oklab(rgb):
    lin = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    m1 = np.array([[.4122214708, .5363325363, .0514459929],
                   [.2119034982, .6806995451, .1073969566],
                   [.0883024619, .2817188376, .6299787005]])
    m2 = np.array([[.2104542553, .7936177850, -.0040720468],
                   [1.9779984951, -2.4285922050, .4505937099],
                   [.0259040371, .7827717662, -.8086757660]])
    return np.cbrt(lin @ m1.T) @ m2.T


def shrink(image):
    image = image.convert("RGB")
    scale = LONG_SIDE / max(image.size)
    return image.resize([max(8, round(s * scale)) for s in image.size], Image.LANCZOS)


def measure(image):
    """Every number describes the whole picture, so compare only pictures of the same kind of scene."""
    image = shrink(image)
    rgb = np.asarray(image, dtype=np.float64) / 255
    luma = rgb @ np.array([.2126, .7152, .0722])
    lab = _oklab(rgb)
    a, b = lab[..., 1], lab[..., 2]
    chroma = np.hypot(a, b)
    hue = np.degrees(np.arctan2(b, a)) % 360
    coloured = chroma > .05

    p5, p25, p50, p75, p95 = np.percentile(luma, [5, 25, 50, 75, 95])
    dark, light = luma <= p25, luma >= p95

    gray = Image.fromarray((luma * 255).astype(np.uint8))
    gy, gx = np.gradient(luma)
    slope = np.hypot(gx, gy)
    closed = gray.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    lines = np.asarray(closed, dtype=np.float64) / 255 - luma

    def blurred(mask, radius):
        soft = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius))
        return np.asarray(soft, dtype=np.float64) / 255

    glow = 0.0
    bright = luma > max(.75, p95)
    if bright.mean() > .0005:
        ring = np.where(luma > .6, 0, blurred(bright, .02 * min(luma.shape)))
        rest = (ring < .01) & ~bright
        if ring.sum() > 1 and rest.any():
            glow = float((ring * luma).sum() / ring.sum() - luma[rest].mean())

    h, w = luma.shape
    yy, xx = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]
    radius = np.hypot(xx, yy)
    corners, middle = luma[radius > 1.1].mean(), luma[radius < .6].mean()

    return {k: round(float(v), 4) for k, v in {
        "black": p5, "mid": p50, "bright": p95, "contrast": p95 - p5,
        "shadow_share": (luma < .18).mean(), "white_share": (luma > .90).mean(),
        "chroma": chroma.mean(),
        "shadow_green_red": a[dark].mean(), "shadow_blue_yellow": b[dark].mean(),
        "light_green_red": a[light].mean(), "light_blue_yellow": b[light].mean(),
        "warm_share": (coloured & (hue >= 15) & (hue < 115)).mean(),
        "cool_share": (coloured & (hue >= 180) & (hue < 315)).mean(),
        "pink_share": (coloured & ((hue >= 315) | (hue < 15))).mean(),
        "flat_share": (slope < .006).mean(), "edge_share": (slope > .10).mean(),
        "dark_lines": (lines > .12).mean(),
        "glow": glow, "vignette": 1 - corners / max(middle, .01),
    }.items()}


def palette(image, count=6):
    """The main colours, largest first: [(share, (r, g, b)), ...]"""
    small = shrink(image).quantize(count, method=Image.Quantize.MEDIANCUT)
    colours = small.getpalette()
    total = small.width * small.height
    return [(n / total, tuple(colours[i * 3:i * 3 + 3]))
            for n, i in sorted(small.getcolors(), reverse=True)]
