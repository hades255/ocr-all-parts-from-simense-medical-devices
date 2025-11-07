import cv2
import numpy as np
from pathlib import Path


class ColorBlockDetector:
    def __init__(
        self,
        color_params,
        h_pad_deg=6,
        close_kernel=(9, 3),
        close_iters=1,
        min_area_frac=0.001,
        extent_min=0.35,
    ):
        self.color_params = color_params
        self.h_pad_deg = h_pad_deg
        self.close_kernel = close_kernel
        self.close_iters = close_iters
        self.min_area_frac = min_area_frac
        self.extent_min = extent_min

    @staticmethod
    def deg_to_cv_h(deg: float) -> int:
        return int(round((deg % 360) / 2.0))

    @staticmethod
    def pct_to_cv(p: float) -> int:
        return int(round(np.clip(p, 0, 100) * 255 / 100.0))

    def hsv_band(self, h_deg, s_low, s_high, v_low, v_high):
        h = self.deg_to_cv_h(h_deg)
        hp = self.deg_to_cv_h(self.h_pad_deg)
        hl, hh = max(0, h - hp), min(179, h + hp)
        sl, sh = self.pct_to_cv(s_low), self.pct_to_cv(s_high)
        vl, vh = self.pct_to_cv(v_low), self.pct_to_cv(v_high)
        return np.array([hl, sl, vl], np.uint8), np.array([hh, sh, vh], np.uint8)

    def build_color_masks(self, hsv):
        masks = {}
        for color, p in self.color_params.items():
            lo, hi = self.hsv_band(
                p["h"], p["s_low"], p["s_high"], p["v_low"], p["v_high"]
            )
            masks[color] = cv2.inRange(hsv, lo, hi)
        return masks

    def resolve_overlaps(self, raw_masks):
        first_mask = next(iter(raw_masks.values()))
        shape = first_mask.shape
        dtype = first_mask.dtype

        dilated = {
            c: cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=1)
            for c, m in raw_masks.items()
        }

        out = {}
        for c, m in raw_masks.items():
            others = np.zeros(shape, dtype=dtype)
            for k, mk in dilated.items():
                if k == c:
                    continue
                others = cv2.bitwise_or(others, mk)

            out[c] = cv2.bitwise_and(m, cv2.bitwise_not(others))
        return out

    def postprocess_mask(self, mask):
        return cv2.morphologyEx(
            mask,
            cv2.MORPH_CLOSE,
            np.ones(self.close_kernel, np.uint8),
            iterations=self.close_iters,
        )

    def components_from_mask(self, mask):
        H, W = mask.shape[:2]
        min_area = max(1, int(self.min_area_frac * H * W))
        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(
            mask, connectivity=8
        )
        boxes = []
        for label in range(1, num_labels):
            x, y, w, h, area = stats[label]
            if area < min_area:
                continue
            region = (labels[y : y + h, x : x + w] == label).astype(np.uint8)
            extent = float(region.sum()) / float(w * h)
            if extent < self.extent_min:
                continue
            boxes.append([int(x), int(y), int(w), int(h)])
        return boxes

    def detect(self, image):
        """{"xxx": [x,y,w,h]}"""
        if isinstance(image, (str, Path)):
            img = cv2.imread(str(image))
            if img is None:
                raise FileNotFoundError(f"Cannot read image: {image}")
        else:
            img = image

        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

        raw_masks = self.build_color_masks(hsv)
        masks = self.resolve_overlaps(raw_masks)
        masks = {c: self.postprocess_mask(m) for c, m in masks.items()}

        results = {c: self.components_from_mask(m) for c, m in masks.items()}
        return results


if __name__ == "__main__":
    COLOR_PARAMS = {
        "selected": dict(h=207, s_low=98.0, s_high=100.0, v_low=82.3, v_high=86.3),
    }

    detector = ColorBlockDetector(COLOR_PARAMS)
    results = detector.detect("input/SPC_WIN_2025-11-06_14-53-23_023.png")
    print(results)
