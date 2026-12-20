import json
import random

POLIS = ["POLI-UMUM", "POLI-GIGI", "POLI-KIA", "POLI-LAB", "POLI-FARMASI", "POLI-RADIOLOGI", "POLI-SPESIALIS"]
DOCTORS = ["DR-01", "DR-02", "DR-03", "DR-04", "DR-05", "DR-06", "DR-07"]
SLOTS = ["08:00", "08:30", "09:00", "09:30", "10:00", "10:30", "11:00", "11:30"]
STATUSES = ["MENUNGGU", "DIPROSES", "SELESAI"]


def generate_puskesmas_dataset(num_records, seed=2026, allow_cycle=False):
    rng = random.Random(seed)
    records = []
    ids = []
    for i in range(num_records):
        if i % 3 == 0:
            qid = f"PK-{i+1:03d}"
            qtype = "REGULER"
            parent = None
        else:
            qid = f"RJ-{i+1:03d}"
            qtype = "RUJUKAN"
            parent = rng.choice(ids) if ids else None
        slot = rng.choice(SLOTS)
        poli = rng.choice(POLIS)
        doc = rng.choice(DOCTORS)
        status = rng.choice(STATUSES)
        records.append((qid, qtype, slot, poli, doc, parent, status))
        ids.append(qid)

    if allow_cycle and len(records) >= 3:
        # Buat rantai rujukan lalu tutup kembali ke simpul sebelumnya agar membentuk siklus terarah
        r1 = list(records[1])
        r2 = list(records[2])
        r1[1] = "RUJUKAN"
        r1[5] = None
        r2[1] = "RUJUKAN"
        r2[5] = r1[0]
        r1[5] = r2[0]
        records[1] = tuple(r1)
        records[2] = tuple(r2)

    return records


if __name__ == "__main__":
    sample = generate_puskesmas_dataset(15, seed=2026, allow_cycle=False)
    with open("dataset_puskesmas_15.json", "w", encoding="utf-8") as f:
        json.dump(sample, f, indent=2)
    print(f"Generated {len(sample)} records.")
