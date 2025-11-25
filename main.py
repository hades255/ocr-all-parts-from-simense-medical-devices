import os
import sys
import traceback


# -------------------------------
# Runtime environment helpers
# -------------------------------
def get_base_dir():
    """Return the directory to use as the base for relative paths.
    When frozen by PyInstaller, use the executable's directory.
    """
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def detect_gpu_with_paddle():
    """Best-effort GPU detection using paddle if available. Never installs at runtime.
    Returns True only when CUDA is compiled and at least one device is visible.
    """
    try:
        import paddle  # type: ignore

        if not hasattr(paddle, "device"):
            return False
        if not paddle.device.is_compiled_with_cuda():
            return False
        try:
            return paddle.device.cuda.device_count() > 0
        except Exception:
            return False
    except Exception:
        return False


# -------------------------------
# Imports relying on project code
# -------------------------------
from processes.process_main import ProcessMain
from utils.file_utils import get_image_files, save_to_json, save_to_csv


# -------------------------------
# Main process
# -------------------------------
def main():
    print("🚀 Starting OCR app...")

    base_dir = get_base_dir()
    os.chdir(base_dir)

    # Folders relative to the executable/script directory
    INPUT_FOLDER_NAME = "."
    OUTPUT_FOLDER_NAME = os.path.join(base_dir, "output")
    os.makedirs(OUTPUT_FOLDER_NAME, exist_ok=True)

    # Device selection (GPU if available, else CPU)
    use_gpu = detect_gpu_with_paddle()
    print(f"🖥️ Using {'GPU' if use_gpu else 'CPU'} mode")

    # Create processor
    processor = ProcessMain(OUTPUT_FOLDER_NAME, use_gpu)

    # Read all images
    image_names = get_image_files(INPUT_FOLDER_NAME)
    if not image_names:
        print("⚠️ No images found in the folder.")
        input("Press Enter to exit...")
        return

    for image_name in image_names:
        try:
            print(f"📄 Processing: {image_name}")
            result = processor.run(image_name)
            base = os.path.basename(image_name)
            json_path = os.path.join(OUTPUT_FOLDER_NAME, base + ".json")
            csv_path = os.path.join(OUTPUT_FOLDER_NAME, base + ".csv")
            save_to_json(result, json_path)
            save_to_csv(result, csv_path)
        except Exception:
            print(f"❌ Failed on {image_name}")
            traceback.print_exc()

    print("\n✅ All done! Results saved to:", os.path.abspath(OUTPUT_FOLDER_NAME))
    input("Press Enter to close...")


if __name__ == "__main__":
    # For PyInstaller multiprocessing safety on Windows
    if sys.platform.startswith("win"):
        import multiprocessing

        multiprocessing.freeze_support()
    main()
