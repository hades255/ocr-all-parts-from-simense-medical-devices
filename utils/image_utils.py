import cv2
import numpy as np


def crop_image(image, roi):
    """Crop an image given ROI coordinates."""
    x1, y1, x2, y2 = roi
    return image[y1:y2, x1:x2]


def crop_white_background(image, threshold=245):
    """Crop out white borders around the object."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    mask = gray < threshold
    coords = cv2.findNonZero(mask.astype(np.uint8))
    if coords is None:
        return image
    x, y, w, h = cv2.boundingRect(coords)
    return image[y : y + h, x : x + w]
