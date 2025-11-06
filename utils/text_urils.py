def structuring_text(raw_text, mode="left"):
    """
    Convert raw OCR text into structured format depending on region type.
    mode: "left" | "right" | "center"
    """
    structured = {}

    if mode == "left":
        # Parse hierarchical title-page-reference structure
        lines = [line.strip() for line in raw_text.split("\n") if line.strip()]
        structured["entries"] = []
        for line in lines:
            parts = [p.strip() for p in line.split("|")]
            if len(parts) == 3:
                structured["entries"].append(
                    {
                        "Title": parts[0],
                        "Page": parts[1],
                        "Reference": parts[2],
                    }
                )

    elif mode == "right":
        # Parse part listing table
        lines = [line.strip() for line in raw_text.split("\n") if line.strip()]
        structured["parts"] = []
        for line in lines[1:]:  # skip header
            parts = [p.strip() for p in line.split("|")]
            if len(parts) >= 6:
                structured["parts"].append(
                    {
                        "ID": parts[0],
                        "Part-No": parts[2],
                        "Description": parts[3],
                        "TC": parts[4],
                        "Wgt": parts[5],
                        "Type": parts[6] if len(parts) > 6 else "",
                    }
                )

    elif mode == "center":
        # Usually this will be an image cropped from white background
        structured["image_path"] = "cropped_center.jpg"

    return structured
