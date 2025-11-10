import os
import json
import pandas as pd
from config import INPUT_FOLDER_NAME, OUTPUT_FOLDER_NAME
from processes.process_main import ProcessMain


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
    os.makedirs(OUTPUT_FOLDER_NAME, exist_ok=True)

    source_folder_name = "SPC_WIN_2025-11-07_08-29-56_082"
    output_folder_path = f"{OUTPUT_FOLDER_NAME}/{source_folder_name}"
    output_folder_path = OUTPUT_FOLDER_NAME

    processor = ProcessMain(output_folder_path)

    # ==========================

    # os.makedirs(output_folder_path, exist_ok=True)
    # image_names = get_image_files(f"{INPUT_FOLDER_NAME}/{source_folder_name}")
    # for image_name in image_names:
    #     result = processor.run(image_name)
    #     file_name = os.path.basename(image_name)
    #     save_to_json(result, f"{output_folder_path}/{file_name}")
    #     save_to_csv(result, f"{output_folder_path}/{file_name}")

    # ==========================

    input_image = "input/SPC_WIN_2025-11-07_08-26-03_021.png"
    result = processor.run(input_image)
    file_name = os.path.basename(input_image)
    save_to_json(result, f"{output_folder_path}/{file_name}")
    save_to_csv(result, f"{output_folder_path}/{file_name}")

    # ==========================
