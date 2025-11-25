import os
import json


def get_image_files(folder):
    try:
        exts = (".jpg", ".jpeg", ".png", ".bmp", ".tiff")
        return [
            os.path.join(folder, f)
            for f in os.listdir(folder)
            if f.lower().endswith(exts)
        ]
    except Exception:
        print("error here")


def save_to_json(data, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# def save_to_csv(data, path):
#     df = pd.DataFrame(data)
#     df.to_csv(path, index=False, encoding="utf-8-sig")
