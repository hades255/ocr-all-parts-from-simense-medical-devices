import cv2
import numpy as np
import matplotlib.pyplot as plt


def crop_image(image, roi):
    y1, y2, x1, x2 = roi
    return image[y1:y2, x1:x2]


def crop_white_background(img, threshold=245, padding=0):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    H, W = img.shape[:2]

    mask = gray < threshold

    coords = np.argwhere(mask)

    if coords.size == 0:
        return img

    y0, x0 = coords.min(axis=0)
    y1, x1 = coords.max(axis=0) + 1
    y0 = int(y0 - padding if y0 - padding > 0 else 0)
    y1 = int(y1 + padding if y1 + padding < H else H)
    x0 = int(x0 - padding if x0 - padding > 0 else 0)
    x1 = int(x1 + padding if x1 + padding < W else W)

    cropped = img[y0:y1, x0:x1]

    return cropped


def show_image(title, img, cmap="gray", export=False, show=False, ocr_res=None):
    if ocr_res and len(ocr_res) and ocr_res[0] is not None:
        for line in ocr_res[0]:
            box, (text, _) = line
            box = np.array(box).astype(int)

            cv2.polylines(img, [box], isClosed=True, color=(0, 255, 0), thickness=1)

            x, y = int(box[0][0]) + 2, int(box[0][1]) + 8
            cv2.putText(
                img,
                f"{text}",
                (x, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 0, 0),
                1,
                cv2.LINE_AA,
            )

    if export and title:
        cv2.imwrite(title, img)
    if show:
        plt.figure(figsize=(8, 6))
        plt.title(title)
        plt.imshow(img, cmap=cmap)
        plt.axis("off")
        plt.show()


def keep_dark_regions(img, threshold=200):
    img = np.asarray(img, dtype=np.uint8)

    gray = (0.299 * img[..., 0] + 0.587 * img[..., 1] + 0.114 * img[..., 2]).astype(
        np.uint8
    )

    mask = gray < threshold

    result = np.ones_like(img) * 255

    result[mask] = np.stack([gray[mask]] * 3, axis=-1)
    return result
