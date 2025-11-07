import re
import numpy as np
from processes.color_block_detector import ColorBlockDetector
from utils.image_utils import crop_image


class ProcessLeft:
    def __init__(
        self,
        ocr=None,
        header_size=22,
        y_threshold=10,
        base_interval=20,
        child_offset=12,
        unnecessary_prefixes=("e ", "B ", "8 ", "] "),
    ):
        self.ocr = ocr
        self.selected_color_param = dict(
            h=207, s_low=98.0, s_high=100.0, v_low=82.3, v_high=86.3
        )
        color_params = {"selected": self.selected_color_param}
        self.detector = ColorBlockDetector(color_params)
        self.header_size = header_size
        self.y_threshold = y_threshold
        self.base_interval = base_interval
        self.child_offset = child_offset
        self.unnecessary_prefixes = unnecessary_prefixes
        pass

    def process(self, img, left, center, right):
        if self.ocr is None:
            return None, None

        H, W = img.shape[:2]
        left = 0
        right_b = int(min((center or 0), right or 0))

        cropped = crop_image(img, (0, H, left, right_b))

        left_title, left_page, left_reference = self.calculate_left_header(cropped)
        H, W = cropped.shape[:2]
        main_img = crop_image(cropped, (self.header_size, H, 0, W))

        results = self.detector.detect(main_img)
        selected_box = None
        if results and results["selected"]:
            selected_box = results["selected"][0]

        structured_data, selected = self.calculate_left_ocr_main_content(
            main_img, [left_title, left_page, left_reference], selected_box
        )

        return structured_data, selected

    def calculate_left_header(self, img):
        H, W = img.shape[:2]
        header_img = crop_image(img, (0, self.header_size, 0, W))
        ocr_res = self.ocr.ocr(header_img, cls=True)

        left_title = 0
        left_page = 0
        left_reference = 0
        if ocr_res and ocr_res[0]:
            for line in ocr_res[0]:
                box, (text, _) = line
                if re.search("Title", text):
                    left_title = 0
                if re.search("Page", text):
                    left_page = min(x[0] for x in box)
                if re.search("Reference", text):
                    left_reference = min(x[0] for x in box)

        return left_title, left_page, left_reference

    def calculate_left_ocr_main_content(self, img, starts, selected_box):
        ocr_res = self.ocr.ocr(img, cls=True)
        if ocr_res and ocr_res[0] and len(ocr_res[0]):
            data = self.calculate_left_ocr_to_structured_table(
                ocr_res, starts, selected_box
            )
            return data
        return []

    def calculate_left_ocr_to_structured_table(
        self, ocr_result, starts=[0, 410.0, 445.0], selected_box=None
    ):
        lines = []
        current_y = None
        row = {}
        for line in ocr_result[0]:
            box, (text, _) = line
            avg_y = np.mean([p[1] for p in box])
            avg_x = np.mean([p[0] for p in box])

            if current_y is None:
                current_y = avg_y

            header = (
                "title"
                if avg_x < starts[1]
                else "page"
                if avg_x < starts[2]
                else "reference"
            )

            if abs(avg_y - current_y) > self.y_threshold:
                if len(row) == 5:
                    lines.append(row)
                row = {}
                current_y = avg_y
            if header == "title":
                row["start"] = (box[0][0] + box[3][0]) / 2
                row["h"] = avg_y
            row[header] = text
        if row and len(row) == 5:
            lines.append(row)

        data = self.calculate_left_build_hierarchy(lines, selected_box)

        return data

    def calculate_left_build_hierarchy(self, data, selected_box=None):
        if not data:
            return []

        starts = [d["start"] for d in data]
        min_start = min(starts)

        for d in data:
            diff = d["start"] - min_start
            d["level"] = (
                0
                if diff < self.base_interval / 2
                else 1
                if diff < self.base_interval * 3 / 2
                else 2
                if diff < self.base_interval * 5 / 2 + self.child_offset
                else 3
            )

        root = []
        stack = []

        selected_line = None

        for item in data:
            title = self.calculate_left_normalize_text(item["title"])
            selected = False
            if selected_box:
                selected = (
                    item["h"] > selected_box[1]
                    and item["h"] < selected_box[1] + selected_box[3]
                )
            if selected:
                selected_line = {
                    "title": title,
                    "page": item["page"],
                    "reference": item["reference"],
                    "box": selected_box,
                }
            node = {
                "title": title,
                "page": item["page"],
                "reference": item["reference"],
                "start": item["start"] or 0,
                "h": item["h"] or 0,
                "selected": selected,
                "children": [],
            }
            level = item["level"]

            while stack and stack[-1][0] >= level:
                stack.pop()

            if not stack:
                root.append(node)
            else:
                stack[-1][1]["children"].append(node)

            stack.append((level, node))

        return root, selected_line

    def calculate_left_normalize_titles(self, data):
        if isinstance(data, list):
            for item in data:
                self.calculate_left_normalize_titles(item)
        elif isinstance(data, dict):
            if "title" in data:
                data["title"] = self.calculate_left_normalize_text(data["title"])
            if "children" in data and isinstance(data["children"], list):
                self.calculate_left_normalize_titles(data["children"])
        return data

    def calculate_left_normalize_text(self, text: str) -> str:
        if not isinstance(text, str):
            return text

        text = text.strip()
        if text and text.startswith(self.unnecessary_prefixes):
            text = text[2:].strip()

        return text
