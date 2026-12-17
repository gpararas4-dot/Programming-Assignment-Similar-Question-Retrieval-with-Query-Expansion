import json


file_path = r".\Συλλογή IR2026\extracted\IR2026\documents.jsonl"

record_count = 0
missing_ids = 0
duplicate_ids = 0
missing_text = 0
seen_ids = set()

with open(file_path, encoding="utf-8") as file:
    for line in file:
        if not line.strip():
            continue

        record = json.loads(line)
        record_count += 1

        record_id = record.get("_id")
        if not record_id:
            missing_ids += 1
        elif record_id in seen_ids:
            duplicate_ids += 1
        else:
            seen_ids.add(record_id)

        if not record.get("text"):
            missing_text += 1

print("Records:", record_count)
print("Missing IDs:", missing_ids)
print("Duplicate IDs:", duplicate_ids)
print("Missing text:", missing_text)
