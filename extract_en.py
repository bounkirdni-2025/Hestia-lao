import os
import re
import json

base_dir = os.path.join("apps", "web", "src", "editor")
en_dict = {}

# Regex ຈັບຄູ່ key: 'value' ຫຼື 'key': "value"
kv_pattern = re.compile(r"""(?:['"]?([\w.-]+)['"]?)\s*:\s*(['"`])((?:\\.|(?!\2)[^\\])*)\2""")

def extract_from_content(content):
    count = 0
    # 1. ຊອກຫາກ້ອນ EN_* = { ... }
    for match in re.finditer(r"(?:export\s+const\s+EN_\w+|EN_TABELAS)\s*=\s*\{([\s\S]*?)\};", content):
        block = match.group(1)
        for k, _, v in kv_pattern.findall(block):
            if k not in en_dict:
                en_dict[k] = v.encode('utf-8').decode('unicode_escape')
                count += 1

    # 2. ຊອກຫາກ້ອນ en: { ... } ໃນ i18n.ts
    en_main_match = re.search(r"\ben:\s*\{([\s\S]*?)\n\s*\},?\s*(?://|es:)", content)
    if en_main_match:
        block = en_main_match.group(1)
        for k, _, v in kv_pattern.findall(block):
            if k not in en_dict:
                en_dict[k] = v.encode('utf-8').decode('unicode_escape')
                count += 1
    return count

# ວົນລູບອ່ານທຸກໄຟລ໌ໃນ i18n
for root, _, files in os.walk(base_dir):
    for f in files:
        if f.endswith(".ts") or f.endswith(".tsx"):
            file_path = os.path.join(root, f)
            with open(file_path, "r", encoding="utf-8", errors="ignore") as fp:
                extract_from_content(fp.read())

# ບັນທຶກອອກມາເປັນໄຟລ໌ en_all.json
out_file = "en_all.json"
with open(out_file, "w", encoding="utf-8") as fp:
    json.dump(en_dict, fp, ensure_ascii=False, indent=2)

print(f"ດູດຄຳສັບພາສາອັງກິດສຳເລັດແລ້ວ: ທັງໝົດ {len(en_dict)} ຄຳສັບ!")
print(f"ບັນທຶກໄວ້ໃນໄຟລ໌: {out_file}")