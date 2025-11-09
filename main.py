import os
import json
import pandas as pd
from config import JSON_FOLDER_PATH, FOLDER_PATH
from processes.process_main import ProcessMain

INPUT_FOLDER_NAME = "input"


def save_to_csv(records, filename):
    df = pd.DataFrame(records)
    df.to_csv(f"{filename}.csv", index=False)


def save_to_json(records, filename):
    with open(f"{filename}.json", "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=4)


def get_image_files(folder_path, full_path=True):
    if not os.path.isdir(folder_path):
        raise FileNotFoundError(f"Folder not found: {folder_path}")

    img_files = [
        os.path.join(folder_path, f) if full_path else f
        for f in os.listdir(folder_path)
        if f.lower().endswith(".png") or f.lower().endswith(".jpg")
    ]

    return img_files


if __name__ == "__main__":
    os.makedirs(JSON_FOLDER_PATH, exist_ok=True)
    os.makedirs(FOLDER_PATH, exist_ok=True)

    processor = ProcessMain()

    # ==========================

    image_names = get_image_files(INPUT_FOLDER_NAME)
    for image_name in image_names:
        result = processor.run(image_name)
        file_name = os.path.basename(image_name)
        save_to_json(result, f"results/{file_name}")
        save_to_csv(result, f"results/{file_name}")

    # ==========================

    # input_image = "input/SPC_WIN_2025-11-06_14-53-09_010.png"
    # result = processor.run(input_image)
    # file_name = os.path.basename(input_image)
    # save_to_json(result, f"results/{file_name}")
    # save_to_csv(result, f"results/{file_name}")

    # ==========================
