import cv2
import numpy as np
import matplotlib.pyplot as plt
from paddleocr import PaddleOCR
import os
from tqdm import tqdm
from PIL import Image


def show_image(title, img, cmap="gray", export=False, show=False, ocr_res=None):
    if ocr_res and len(ocr_res) and ocr_res[0] is not None:
        for line in ocr_res[0]:
            box, (text, conf) = line
            box = np.array(box).astype(int)

            cv2.polylines(img, [box], isClosed=True, color=(0, 255, 0), thickness=1)

            x, y = int(box[0][0]), int(box[0][1]) - 5
            cv2.putText(
                img,
                f"{text}-{conf:.3f}",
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


if __name__ == "__main__":
    use_gpu = True
    ocr = None
    ocr = PaddleOCR(use_angle_cls=True, lang="en", use_gpu=use_gpu, show_log=False)

    frames_dir = "images"
    fname = "SPC_WIN_2025-10-09_16-01-03_036.png"

    path = os.path.join(frames_dir, fname)
    img_cv = cv2.imread(path)

    ocr_res = ocr.ocr(img_cv, cls=True)

    show_image(f"output/{fname}", img_cv, ocr_res=ocr_res, show=True, export=True)
