import cv2
import numpy as np


def crop_image(image, roi):
    y1, y2, x1, x2 = roi
    return image[y1:y2, x1:x2]


def crop_white_background(img, threshold=245):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    mask = gray < threshold

    coords = np.argwhere(mask)

    if coords.size == 0:
        return img

    y0, x0 = coords.min(axis=0)
    y1, x1 = coords.max(axis=0) + 1

    cropped = img[y0:y1, x0:x1]

    return cropped
