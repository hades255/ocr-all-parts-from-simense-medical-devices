import cv2
import os
import uuid
from utils.image_utils import crop_image, crop_white_background
from config import FOLDER_PATH


class ProcessCenter:
    input_image = None

    def __init__(self, input_image=""):
        if input_image:
            file_name = os.path.basename(input_image)
            self.input_image = file_name
        pass

    def process(self, img, center, right):
        if center is None or right is None:
            return None
        H, _ = img.shape[:2]

        cropped = crop_white_background(
            crop_image(img, (30, H, int(center), int(right - 20))), 200, 20
        )

        file_name = self.input_image or (str(uuid.uuid4()) + ".png")
        file_path = os.path.join(FOLDER_PATH, file_name)
        cv2.imwrite(file_path, cropped)
        print(f"🟡 Image saved as {file_name} in {FOLDER_PATH}/")

        return file_name
