import json
import random

with open("config.json", "r", encoding="utf-8") as file:
    data = json.load(file)

ranint = random.randint(100000000000, 999999999999)
data["rvc_key"] = f"rvc_{ranint}"

with open("config.json", "w", encoding="utf-8") as file:
    json.dump(data, file, indent=4, ensure_ascii=False)

print("New rvc key :", data["rvc_key"])