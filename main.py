import cv2
import re
from paddleocr import PaddleOCR
from processes.process_left import ProcessLeft
from utils.image_utils import crop_image


ocr = None
ocr = PaddleOCR(use_angle_cls=True, lang="en", use_gpu=True, show_log=False)


def calculate_ROIs(img):
    _, W = img.shape[:2]
    roi_text_img = crop_image(img, (0, 20, 0, W))
    ocr_res = ocr.ocr(roi_text_img, cls=True)
    left = 0
    center = 0
    right = 0

    if ocr_res and ocr_res[0]:
        for line in ocr_res[0]:
            box, (text, _) = line
            if re.search("Table Of Contents", text):
                left = 0
            if re.search("Pictures", text):
                center = min(x[0] for x in box)
            if re.search("Parts List", text):
                right = min(x[0] for x in box)

    return left, center, right


if __name__ == "__main__":
    input_image = (
        "input/SPC_WIN_2025-11-06_14-53-23_023.png"  # Path to your input image
    )
    orig_img = cv2.imread(input_image)

    H, W = orig_img.shape[:2]

    main_img = crop_image(orig_img, (80, H - 55, 0, W))
    H, W = main_img.shape[:2]

    left, center, right = calculate_ROIs(main_img)
    print("left, center, right", left, center, right)

    main_img = crop_image(main_img, (20, H, 0, W))
    H, W = main_img.shape[:2]

    process_left = ProcessLeft(ocr)
    structured_data, selected = process_left.process(main_img, left, center, right)

    print(selected)

    print("=================")

    print(structured_data)
