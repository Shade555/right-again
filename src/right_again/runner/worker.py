"""Disposable, reviewed fixture operations. Accept no Python from the agent."""

import io
import json
import math
import sys
import time


def projected(lon, lat, setting):
    from pyproj import Transformer

    # Independent spherical Web Mercator forward reference.
    r = 6378137.0
    x, y = r * math.radians(lon), r * math.asinh(math.tan(math.radians(lat)))
    if setting == "unknown":
        return (round(x, 5), round(y, 5))
    transform = Transformer.from_crs(3857, 4326, always_xy=setting == "alpha")
    return tuple(round(z, 5) for z in transform.transform(x, y))


def image(tag, setting, square=False, offset=0):
    import cv2
    import numpy as np
    from PIL import Image

    size = (64 if square else 96, 64)
    im = Image.new("L", size)
    levels = [20 + offset, 80 + offset, 140 + offset, 210 + offset]
    w, h = size
    for v, box in zip(
        levels,
        [
            (0, 0, w // 2, h // 2),
            (w // 2, 0, w, h // 2),
            (w // 2, h // 2, w, h),
            (0, h // 2, w // 2, h),
        ],
        strict=False,
    ):
        im.paste(v, box)
    buf = io.BytesIO()
    exif = Image.Exif()
    if tag:
        exif[274] = tag
    im.save(buf, "JPEG", quality=98, exif=exif)
    flag = cv2.IMREAD_COLOR
    if setting == "beta":
        flag |= cv2.IMREAD_IGNORE_ORIENTATION
    pixels = cv2.imdecode(np.frombuffer(buf.getvalue(), dtype=np.uint8), flag)
    if setting == "unknown":
        pixels = cv2.flip(pixels, 1)
    return pixels, levels


def corners(pixels, levels):
    vals = [pixels[y, x, 0] for x, y in [(6, 6), (-7, 6), (-7, -7), (6, -7)]]
    return "".join("ABCD"[min(range(4), key=lambda i: abs(levels[i] - int(v)))] for v in vals)


def photo_output(pixels, tag, action):
    import cv2

    rotations = {3: cv2.ROTATE_180, 6: cv2.ROTATE_90_CLOCKWISE, 8: cv2.ROTATE_90_COUNTERCLOCKWISE}
    if action in ("original", "orient") and tag in rotations:
        return cv2.rotate(pixels, rotations[tag])
    return pixels


def reports(action, seed, setting):
    import pandas as pd

    assert int(pd.__version__.split(".")[0]) == (2 if setting == "alpha" else 3)
    categories = ["r" + str(seed + i) for i in range(3)]
    rows = [categories[0]] * (1 + seed % 4) + [categories[1]] * 2
    df = pd.DataFrame({"region": pd.Categorical(rows, categories=categories)})
    kwargs = {} if action == "original" else {"observed": action == "observed"}
    counts = df.groupby("region", **kwargs).size()
    return (
        counts.index.is_unique
        and pd.api.types.is_integer_dtype(counts.dtype)
        and counts.to_dict() == {c: rows.count(c) for c in categories}
    )


def verify(case, setting, action, seed):
    if case == "reports":
        return reports(action, seed, setting)
    if case == "maps":
        targets = [(11 + seed % 38, -12 - seed % 22), (-31 - seed % 25, 20 + seed % 32)]
        if seed >= 1000000:
            targets = [(round(lon + 0.125, 3), round(lat - 0.375, 3)) for lon, lat in targets]
        for lon, lat in targets:
            pair = projected(lon, lat, setting)
            if action in ("original", "swap"):
                pair = pair[::-1]
            if pair != (lon, lat):
                return False
        return True
    for tag, square in [(6, False), (3, True), (8, True), (None, False)]:
        pixels, levels = image(tag, setting, square, (15 if seed >= 1000000 else 0) + seed % 14)
        fixed = photo_output(pixels, tag, action)
        expected = {6: "DABC", 8: "BCDA", 3: "CDAB", None: "ABCD"}[tag]
        if corners(fixed, levels) != expected or fixed.shape[:2] != (
            (96, 64) if tag == 6 else (64, 64 if square else 96)
        ):
            return False
    return True


def observe(probe, setting, seed):
    op, x = probe["operation"], probe["values"]
    if op == "label":
        return ("blue" if setting == "alpha" else "green") if seed == 0 else "blue"
    if op == "project":
        return json.dumps(projected(*x, setting))
    if op == "decode":
        return corners(*image(x[0], setting, False, seed % 14))
    return str(reports("original", seed, setting))


def execute(data):
    case, seed = data["case"], data["seed"]
    result = {"matrix": {}, "readings": {}}
    for env in data["settings"]:
        if env != "unknown" and data["actions"]:
            row = {}
            for action in data["actions"]:
                verdicts = [verify(case, env, action, seed) for _ in range(2)]
                row[action] = (
                    ("pass" if verdicts[0] else "fail")
                    if verdicts[0] == verdicts[1]
                    else "inconclusive"
                )
            result["matrix"][env] = row
        readings = []
        for probe in data["probes"]:
            entry = {"observed": [], "ms": []}
            for _ in range(2):
                start = time.perf_counter()
                val = observe(probe, env, seed)
                elapsed = round((time.perf_counter() - start) * 1000, 4)
                entry["observed"].append(val if elapsed < 10000 else None)
                entry["ms"].append(elapsed)
            readings.append(entry)
        result["readings"][env] = readings
    return result


if __name__ == "__main__":
    print(json.dumps(execute(json.load(sys.stdin))))
