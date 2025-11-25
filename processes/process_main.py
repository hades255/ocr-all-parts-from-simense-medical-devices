import cv2
import re
import datetime
from copy import deepcopy
from paddleocr import PaddleOCR
from processes.process_left import ProcessLeft
from processes.process_right import ProcessRight
from processes.process_center import ProcessCenter
from utils.image_utils import crop_image


class ProcessMain:
    def __init__(self, output_folder_path, use_gpu=True):
        print(f"🟠 Initializating main processor: {datetime.datetime.now()}")
        self.output_folder_path = output_folder_path
        self.ocr = PaddleOCR(
            use_angle_cls=True, lang="en", use_gpu=use_gpu, show_log=False
        )
        pass

    def run(self, input_image):
        try:
            start_time = datetime.datetime.now()
            print("🔵", input_image)
            orig_img = cv2.imread(input_image)

            H, W = orig_img.shape[:2]

            main_img = crop_image(orig_img, (80, H - 80, 10, W - 10))
            H, W = main_img.shape[:2]

            left, center, right = self._calculate_ROIs(main_img)
            # print("left, center, right", left, center, right)

            main_img = crop_image(main_img, (20, H, 0, W))
            H, W = main_img.shape[:2]

            #   ============= start left
            process_left = ProcessLeft(self.ocr)
            structured_data, selected = process_left.process(
                main_img, left, center, right
            )

            # print(selected)
            # print("=================")
            # print(structured_data)
            # print("=================")

            #   ============= start right

            process_right = ProcessRight(self.ocr)
            parent, entires = process_right.process(main_img, right)
            # print(parent)
            # print("=================")
            # print(entires)
            # print("=================")

            #   ============= start center
            process_center = ProcessCenter(
                input_image=input_image, output_folder_path=self.output_folder_path
            )
            file_path = process_center.process(main_img, center, right)

            # result = self._process_all(   #   use children
            #     parent, selected, file_path, entires, structured_data
            # )

            result = self._process_all_with_parent(
                parent, selected, file_path, entires, structured_data
            )

            end_time = datetime.datetime.now()
            # print("end: ", end_time, input_image)
            print(f"🟢 {start_time}~{end_time},  elapsed: {end_time - start_time}")
            return result
        except Exception as e:
            print(f"🔴 {e}")

    def _calculate_ROIs(self, img):
        _, W = img.shape[:2]
        roi_text_img = crop_image(img, (0, 20, 0, W))
        ocr_res = self.ocr.ocr(roi_text_img, cls=True)
        left = 0
        center = 0
        right = 0

        if ocr_res and ocr_res[0]:
            for line in ocr_res[0]:
                box, (text, _) = line
                text = text.strip()
                if re.search("Table Of Contents", text):
                    left = 0
                if re.search("Pictures", text):
                    center = min(x[0] for x in box)
                    if not text.startswith("P"):
                        center = int(center + 50)
                if re.search("Parts List", text):
                    right = min(x[0] for x in box)
                    if not text.startswith("P"):
                        right = int(right + 50)

        return left, center, right

    def _get_active_parent(self, selected, parent):
        if selected and selected.get("reference"):
            return selected["reference"]
        return parent

    def _flatten_structured_data(self, data, parent_ref=None):
        flat_list = []

        for item in data:
            ref = item.get("reference")
            title = item.get("title")
            children = item.get("children", [])

            flat_list.extend(self._flatten_structured_data(children, ref))

            flat_list.append(
                {
                    "reference": ref,
                    "title": title,
                    "children": [child.get("reference") for child in children]
                    if children
                    else [],
                }
            )

        return flat_list

    def _add_file_path_to_all(self, flat_list, file_path, parent_refs):
        for item in flat_list:
            if item["reference"] in parent_refs:
                item["file"] = [file_path]
            else:
                item["file"] = []
        return flat_list

    def _merge_entires_and_structured(self, entires, structured):
        structured_map = {x["reference"]: deepcopy(x) for x in structured}
        merged = []

        for e in entires:
            ref = e["reference"]
            struct_item = structured_map.pop(ref, None)

            if struct_item:
                merged.append(
                    {
                        "reference": ref,
                        "title": struct_item.get("title", e.get("title")),
                        "comment": e.get("comment", ""),
                        "file": struct_item.get("file", []),
                        "children": struct_item.get("children", []),
                    }
                )
            else:
                merged.append(
                    {
                        "reference": ref,
                        "title": e.get("title", ""),
                        "comment": e.get("comment", ""),
                        "file": [],
                        "children": [],
                    }
                )

        for s in structured_map.values():
            merged.append(
                {
                    "reference": s["reference"],
                    "title": s.get("title", ""),
                    "comment": "",
                    "file": s.get("file", []),
                    "children": s.get("children", []),
                }
            )

        return merged

    def _process_all(self, parent, selected, file_path, entires, structured_data):
        parent_ref = self._get_active_parent(selected, parent)

        flat_structured = self._flatten_structured_data(structured_data)

        merged = self._merge_entires_and_structured(entires, flat_structured)

        parent_refs = [item["reference"] for item in entires]
        parent_refs.append(parent_ref)
        parent_refs = list(set(parent_refs))

        merged = self._add_file_path_to_all(merged, file_path, parent_refs)

        parent_item = next((x for x in merged if x["reference"] == parent_ref), None)
        if parent_item:
            parent_item["children"] = [
                e["reference"] for e in entires if e["reference"] != parent_ref
            ]

        return merged

    def _find_parent_reference(self, structured_data, target_ref, parent_ref=None):
        for item in structured_data:
            ref = item.get("reference")
            children = item.get("children", [])

            if ref == target_ref:
                return parent_ref

            result = self._find_parent_reference(children, target_ref, ref)
            if result is not None:
                return result

        return None

    def _process_all_with_parent(
        self, parent, selected, file_path, entires, structured_data
    ):
        parent_ref = self._get_active_parent(selected, parent)

        pparent_ref = self._find_parent_reference(structured_data, parent_ref)

        result = []
        for entire in entires:
            _parent = (
                pparent_ref if entire["reference"] == parent_ref else parent_ref
            ) or parent_ref

            result.append(
                {
                    "part": entire["reference"],
                    "description": entire["title"],
                    "note": entire["comment"],
                    "parent": _parent,
                    "image": file_path,
                }
            )

        return result
