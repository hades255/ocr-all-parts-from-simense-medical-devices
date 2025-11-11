import re
import numpy as np
from utils.image_utils import crop_image, crop_white_background, show_image
from processes.color_block_detector import ColorBlockDetector


class ProcessRight:
    def __init__(
        self,
        ocr=None,
        header_size=22,
        y_threshold=10,
        base_interval=20,
        child_offset=12,
        unnecessary_prefixes=("e ", "B ", "8 ", "] "),
        selected_color_param=dict(h=0, s_low=0, s_high=0.1, v_low=75.2, v_high=75.4),
    ):
        self.ocr = ocr
        self.header_size = header_size
        self.y_threshold = y_threshold
        self.base_interval = base_interval
        self.child_offset = child_offset
        self.unnecessary_prefixes = unnecessary_prefixes
        self.selected_color_param = selected_color_param
        color_params = {"selected": self.selected_color_param}
        self.detector = ColorBlockDetector(color_params)
        pass

    def process(self, img, right):
        if self.ocr is None or right == 0:
            return None, None

        H, W = img.shape[:2]
        cropped = crop_image(img, (5, H, int(right), W))
        H, W = cropped.shape[:2]

        parent = self.get_parent(cropped)
        cropped = crop_image(cropped, (20, H, 0, W))
        H, W = cropped.shape[:2]

        headers, h, empty = self.get_header(cropped)

        cropped = crop_image(cropped, (0, H, headers[0], headers[2]))
        cropped = crop_white_background(cropped)

        H, W = cropped.shape[:2]
        roi = crop_image(cropped, (h, H, 0, W))
        ocr_res = self.ocr.ocr(roi, cls=True)
        entires = []
        cur = None
        div_point = headers[1] - headers[0]

        if ocr_res and ocr_res[0] and len(ocr_res[0]):
            if empty:
                last_h = -10
                last_text = ""
                for line in ocr_res[0]:
                    box, (text, _) = line
                    text = text.strip()
                    avg_h = np.mean([p[1] for p in box])
                    if avg_h > last_h + 10:
                        if last_text:
                            ref, title = self._get_reference_from_ocr_text(
                                last_text, True
                            )
                            if ref:
                                cur = {"reference": ref, "title": title, "comment": ""}
                                entires.append(cur)
                        last_h = avg_h
                        last_text = text
                    else:
                        last_text += text
                if last_text:
                    ref, title = self._get_reference_from_ocr_text(last_text, True)
                    if ref:
                        cur = {"reference": ref, "title": title, "comment": ""}
                        entires.append(cur)
            else:
                for line in ocr_res[0]:
                    box, (text, _) = line
                    text = text.strip()
                    avg_x = np.mean([p[0] for p in box])
                    start_x = box[0][0]
                    if avg_x < div_point or start_x < div_point / 2:  #   reference
                        if cur:
                            if "title" in cur:
                                if "comment" not in cur:
                                    cur["comment"] = ""
                                entires.append(cur)
                        if text and len(text) == 8 and text.isdigit():  # 88888888
                            cur = {"reference": text}
                        else:
                            match = re.search(r"\((\d{8})\)", text)  #   (88888888)
                            if match:
                                number_part = match.group(1)
                                cur = {"reference": number_part}
                            else:  #   asd88888888asdasdasdsad
                                ref, title = self._get_reference_from_ocr_text(text)
                                if ref and title:
                                    cur = {"reference": ref, "title": title}
                                elif ref:
                                    cur = {"reference": ref}
                                else:
                                    cur = None
                    elif avg_x > div_point:  #   title and comment
                        if cur:
                            if "title" in cur:
                                if "comment" in cur:
                                    cur["comment"] = f"{cur['comment']} \n {text}"
                                else:
                                    cur["comment"] = text
                            else:
                                cur["title"] = text
                if cur:
                    if "title" in cur:
                        if "comment" not in cur:
                            cur["comment"] = ""
                        entires.append(cur)

        return parent, entires

    def _get_reference_from_ocr_text(self, text, before=False):
        ref = None
        title = ""
        if before:
            match = re.search(r"^(.*?)\s*(\d{8})", text)
            if match:
                ref = match.group(2)
                title = match.group(1)
        else:
            match = re.search(r"(\d{8})(.*)", text)
            if match:
                ref = match.group(1)
                title = match.group(2)
        title = title.strip()
        if len(title) == 1 and not title.isalpha():
            title = ""
        if title.endswith("("):
            title = title[:-1]
        if title.startswith(">"):
            title = title[1:]
        return ref, title

    def get_header(self, img):
        results = self.detector.detect(img)
        sb = None
        if results and results["selected"]:
            sb = results["selected"][0]

        x, y, w, h = sb
        # h = 34

        roi = crop_image(img, (y, y + h, x, x + w))
        ocr_res = self.ocr.ocr(roi, cls=True)

        headers = [0, 0, 0]
        if ocr_res and ocr_res[0] and len(ocr_res[0]):
            for line in ocr_res[0]:
                box, (text, _) = line
                text = text.strip()
                if re.search("Product", text):
                    return [0, 0, 400], sb[1] + sb[3], True
                if re.search(r"Part-No|Part", text):
                    if re.search(r"ID", text):
                        headers[0] = int(box[0][0] + 20)
                    else:
                        headers[0] = int(box[0][0])
                    continue
                if re.search(r"Description|Desc", text):
                    headers[1] = int(box[0][0])
                    continue
                if re.search(r"TC|IC|C|NS|W|KG|T", text):
                    headers[2] = int(box[0][0])
                    break
        if headers[2] == 0:
            headers[2] = headers[1] + 400
        return headers, sb[1] + sb[3], all(h == 0 for h in headers)

    def get_parent(self, img):
        parent = None
        _, W = img.shape[:2]
        roi = crop_image(img, (0, 20, 0, W))
        ocr_res = self.ocr.ocr(roi, cls=True)
        if ocr_res and ocr_res[0] and len(ocr_res[0]):
            for line in ocr_res[0]:
                _, (text, _) = line
                text = text.strip()
                if text and len(text) == 8 and text.isdigit():
                    parent = text
        return parent
