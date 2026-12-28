import subprocess
import re
import csv
from collections import defaultdict


ataki = []
with open("wyniki_atakow.csv", mode="r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        ataki.append(row)

logs_raw = subprocess.check_output(
    ["docker", "logs", "waf"], stderr=subprocess.STDOUT
).decode("utf-8")

json_tx_to_type = {}

for line in logs_raw.split("\n"):
    if '"transaction"' not in line or '"X-Simulated-Attack"' not in line:
        continue
    tx_match = re.search(r'"transaction_id":"([^"]+)"', line)
    atk_match = re.search(r'"X-Simulated-Attack":"([^"]+)"', line)
    if tx_match and atk_match:
        json_tx_to_type[tx_match.group(1)] = atk_match.group(1)

alert_lines = [
    line for line in logs_raw.split("\n")
    if "ModSecurity: Warning." in line and "[id" in line
]

waf_alerts = {}
for line in alert_lines:
    rule_match = re.search(r'\[id "(.*?)"\]', line)
    id_match = re.search(r'\[unique_id "(.*?)"\]', line)
    if not rule_match or not id_match:
        continue
    tx_id = id_match.group(1)
    if tx_id not in waf_alerts:
        waf_alerts[tx_id] = {
            "rule_id": rule_match.group(1),
            "attack_type": json_tx_to_type.get(tx_id, "UNKNOWN"),
        }


alerts_by_type = defaultdict(int)
for tx_id, info in waf_alerts.items():
    alerts_by_type[info["attack_type"]] += 1

kategorie = defaultdict(lambda: {"wyslane": 0, "wykryte": 0, "fp": 0})

for atak in ataki:
    typ = atak["Type"]
    kategorie[typ]["wyslane"] += 1

for typ, dane in kategorie.items():
    if typ == "SAFE":
        dane["fp"] = alerts_by_type.get("SAFE", 0)
    else:
        dane["wykryte"] = min(dane["wyslane"], alerts_by_type.get(typ, 0))

print("\n=== SZCZEGÓŁOWE ZESTAWIENIE ATAKÓW ===")
print(f"{'Typ ataku':<20} | {'Wysłano':<10} | {'Wykryto':<10} | {'Status':<20}")
print("-" * 70)

for typ, dane in sorted(kategorie.items()):
    if typ == "SAFE":
        continue
    if dane["wyslane"] > 0:
        if dane["wykryte"] == dane["wyslane"]:
            status = "W 100% wykryty"
        elif dane["wykryte"] == 0:
            status = "Całkowicie przeoczony"
        else:
            status = "Częściowo wykryty"
        print(f"{typ:<20} | {dane['wyslane']:<10} | {dane['wykryte']:<10} | {status:<20}")

wyslane_ataki = sum(1 for a in ataki if a["IsAttack"] == "TRUE")
wyslany_ruch_legalny = sum(1 for a in ataki if a["IsAttack"] == "FALSE")

wykryte_ataki = sum(d["wykryte"] for t, d in kategorie.items() if t != "SAFE")
falszywe_alarmy = kategorie["SAFE"]["fp"]

fn = wyslane_ataki - wykryte_ataki
tn = wyslany_ruch_legalny - falszywe_alarmy

print("\n=== MACIERZ POMYŁEK ===")
print(f"TP (True Positives):  {wykryte_ataki}")
print(f"FN (False Negatives): {fn}")
print(f"FP (False Positives): {falszywe_alarmy}")
print(f"TN (True Negatives):  {tn}")
print(f"\nRuch legalny (SAFE): wysłano {kategorie['SAFE']['wyslane']}, fałszywe alarmy: {falszywe_alarmy}")

if wyslane_ataki > 0:
    dr = (wykryte_ataki / wyslane_ataki) * 100
    print(f"\nDetection Rate (DR): {dr:.2f}%")

if wyslany_ruch_legalny > 0:
    fpr = (falszywe_alarmy / wyslany_ruch_legalny) * 100
    print(f"False Positive Rate (FPR): {fpr:.2f}%")
