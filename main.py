import os
import json
from config import JSON_FOLDER_PATH, FOLDER_PATH
from processes.process_main import ProcessMain


if __name__ == "__main__":
    os.makedirs(JSON_FOLDER_PATH, exist_ok=True)
    os.makedirs(FOLDER_PATH, exist_ok=True)

    input_image = (
        # "input/SPC_WIN_2025-10-09_15-57-47_009.png"
        "input/SPC_WIN_2025-11-06_14-53-23_023.png"
    )
    processor = ProcessMain()

    result = processor.run(input_image)
    # print(result)

    file_name = os.path.basename(input_image)
    with open(f"results/{file_name}.json", "w") as f:
        json.dump(result, f)
