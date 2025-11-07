parent = "10502497"

selected = {"title": "Examination Hardware Control EHC V1", "reference": "10502497"}

file_path = "aaa.png"

entires = [
    {
        "reference": "10502497",
        "title": "Examination Hardware Control EHC V1",
        "comment": "including following service parts:",
    },
    {
        "reference": "10848784",
        "title": "EHC-V1 Set Icon Plates",
        "comment": "complete set of icon plates",
    },
]

structured_data = [
    {
        "title": "Artis one",
        "reference": "10906458",
        "children": [
            {
                "title": "Artis one",
                "reference": "10848600",
                "children": [
                    {
                        "title": "Stand floor V1",
                        "reference": "10835700",
                        "children": [],
                    },
                    {
                        "title": "MEGALIX Cat PIus 125/40/90-125GW",
                        "reference": "10145089",
                        "children": [
                            {
                                "title": "MEGALIX accessories",
                                "reference": "08130382",
                                "children": [],
                            },
                            {
                                "title": "MEGALIX accessories for Artis one",
                                "reference": "10906731",
                                "children": [],
                            },
                        ],
                    },
                    {
                        "title": "Collimator MFD",
                        "reference": "10843101",
                        "children": [],
                    },
                    {"title": "pixium 2630S", "reference": "10502509", "children": []},
                    {
                        "title": "Patient Support V1",
                        "reference": "10835850",
                        "children": [],
                    },
                    {
                        "title": "Ftsw.. Artis table, mono. plug-in",
                        "reference": "07721603",
                        "children": [],
                    },
                    {"title": "SC V1 Cabinet", "reference": "10308800", "children": []},
                    {
                        "title": "Polydoros A100 Plus",
                        "reference": "10563420",
                        "children": [],
                    },
                    {
                        "title": "Lytron cooling system",
                        "reference": "10272462",
                        "children": [],
                    },
                    {
                        "title": "Kluever cooling unit",
                        "reference": "05764555",
                        "children": [],
                    },
                    {
                        "title": "DCS Artis one",
                        "reference": "10848517",
                        "children": [
                            {
                                "title": 'MONITOR COLOR 30" 4MP DSC3012-DC',
                                "reference": "10656039",
                                "children": [],
                            },
                            {
                                "title": "MONITOR COLOR 21.3 MX215 =!=",
                                "reference": "10656044",
                                "children": [],
                            },
                        ],
                    },
                    {"title": "AXIS smart V1", "reference": "10764375", "children": []},
                    {
                        "title": "AXIS Artis one PC",
                        "reference": "10764386",
                        "children": [],
                    },
                    {
                        "title": "AXIS Smart UPS SET",
                        "reference": "10907859",
                        "children": [],
                    },
                    {
                        "title": "panoramic display",
                        "reference": "10992848",
                        "children": [
                            {
                                "title": 'MONITOR COLOR 30" 4MP DSC3012-DC',
                                "reference": "10656039",
                                "children": [],
                            }
                        ],
                    },
                    {
                        "title": "External computer components",
                        "reference": "10906473",
                        "children": [
                            {
                                "title": 'MONITOR COLOR 21.3" MX215 =!=',
                                "reference": "10656044",
                                "children": [],
                            }
                        ],
                    },
                    {
                        "title": "Examination Hardware Control EHC V1",
                        "reference": "10502497",
                        "children": [],
                    },
                    {
                        "title": "Collimator contr.mod.CardV3,RAL9003",
                        "reference": "10848402",
                        "children": [],
                    },
                    {
                        "title": "Stand control panel SCM Artis one",
                        "reference": "10848441",
                        "children": [],
                    },
                    {
                        "title": "Table control module TCM Artis one",
                        "reference": "10848442",
                        "children": [],
                    },
                    {
                        "title": "Emergency STOP module ECM. RAL 9003",
                        "reference": "10848405",
                        "children": [],
                    },
                    {
                        "title": "User interfaces and accessories",
                        "reference": "10906503",
                        "children": [
                            {
                                "title": "Intercom system, comfort edition",
                                "reference": "10502354",
                                "children": [],
                            }
                        ],
                    },
                    {
                        "title": "Service tools Artis one",
                        "reference": "10906474",
                        "children": [
                            {
                                "title": "SPOTMETER fuer SMfit ACT =D=",
                                "reference": "07752848",
                                "children": [],
                            }
                        ],
                    },
                ],
            }
        ],
    }
]

from copy import deepcopy


def get_active_parent(selected, parent):
    """
    Step 1:
    - If selected exists and has reference, use that.
    - Otherwise, use parent.
    """
    if selected and selected.get("reference"):
        return selected["reference"]
    return parent


def flatten_structured_data(data, parent_ref=None):
    """
    Step 2:
    Recursively convert structured_data tree into flat array.
    - Each element has only reference, title, and children (list of references).
    - Remove nested children.
    """
    flat_list = []

    for item in data:
        ref = item.get("reference")
        title = item.get("title")
        children = item.get("children", [])

        # flatten children first
        flat_list.extend(flatten_structured_data(children, ref))

        # append current node
        flat_list.append({
            "reference": ref,
            "title": title,
            "children": [child.get("reference") for child in children] if children else [],
        })

    return flat_list


def add_file_path_to_all(flat_list, file_path, parent_ref):
    """
    Step 3:
    - Add `file` key to all items as array ([]).
    - If reference == parent_ref, attach provided file_path.
    """
    for item in flat_list:
        if item["reference"] == parent_ref:
            item["file"] = [file_path]
        else:
            item["file"] = []
    return flat_list


def merge_entires_and_structured(entires, structured):
    """
    Step 4:
    Merge entires[] and structured[] based on reference.
    - Keep all keys from both.
    - Prefer structured['title'] when titles differ.
    - Merge comments and children.
    - Maintain file arrays.
    """
    structured_map = {x["reference"]: deepcopy(x) for x in structured}
    merged = []

    for e in entires:
        ref = e["reference"]
        struct_item = structured_map.pop(ref, None)

        if struct_item:
            # merge
            merged.append({
                "reference": ref,
                "title": struct_item.get("title", e.get("title")),
                "comment": e.get("comment", ""),
                "file": struct_item.get("file", []),
                "children": struct_item.get("children", []),
            })
        else:
            # entry not in structured
            merged.append({
                "reference": ref,
                "title": e.get("title", ""),
                "comment": e.get("comment", ""),
                "file": [],
                "children": [],
            })

    # add leftover structured items
    for s in structured_map.values():
        merged.append({
            "reference": s["reference"],
            "title": s.get("title", ""),
            "comment": "",
            "file": s.get("file", []),
            "children": s.get("children", []),
        })

    return merged


def process_all(parent, selected, file_path, entires, structured_data):
    # step 1
    parent_ref = get_active_parent(selected, parent)

    # step 2
    flat_structured = flatten_structured_data(structured_data)

    # step 3
    flat_structured = add_file_path_to_all(flat_structured, file_path, parent_ref)

    # step 4
    merged = merge_entires_and_structured(entires, flat_structured)

    # update parent's children value
    parent_item = next((x for x in merged if x["reference"] == parent_ref), None)
    if parent_item:
        parent_item["children"] = [e["reference"] for e in entires if e["reference"] != parent_ref]

    return merged

result = process_all(parent, selected, file_path, entires, structured_data)

from pprint import pprint
pprint(result)