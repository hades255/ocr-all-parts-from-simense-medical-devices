from file_utils import get_image_files


def main():
    print("📁 Scanning current folder for images...")
    image_files = get_image_files("./")

    if not image_files:
        print("⚠️ No image files found.")
    else:
        print(f"✅ Found {len(image_files)} image(s):\n")
        for f in image_files:
            print(" -", f)

    input("\nPress Enter to close...")


if __name__ == "__main__":
    main()
