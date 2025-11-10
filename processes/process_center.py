import cv2
import os
import uuid
from utils.image_utils import crop_image, crop_white_background


class ProcessCenter:
    input_image = None

    def __init__(self, output_folder_path="", input_image=""):
        self.output_folder_path = output_folder_path
        if input_image:
            file_name = os.path.basename(input_image)
            self.input_image = file_name
        pass

    def process(self, img, center, right):
        if center == 0 or right == 0:
            return None
        H, _ = img.shape[:2]

        cropped = crop_white_background(
            crop_image(img, (30, H, int(center), int(right - 20))), 200, 20
        )

        file_name = self.input_image or (str(uuid.uuid4()) + ".png")
        file_path = os.path.join(self.output_folder_path, file_name)
        cv2.imwrite(file_path, cropped)
        print(f"🟡 Image saved as {file_name} in {self.output_folder_path}/")

        return file_name
