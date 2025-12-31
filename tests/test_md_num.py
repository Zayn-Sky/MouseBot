import re
file="tests/tmp/1.md"
with open(file, encoding='utf-8') as f:
    text = f.read()
    found = {int(m.group(1)) for m in re.finditer(r'^#####\s+(\d+)\.', text, re.M)}
    missing = sorted(set(range(1, 1422)) - found)
    print(f"发现 {len(missing)} 个缺失的序号:\n{missing}")