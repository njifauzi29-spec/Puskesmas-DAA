import csv
from puskesmas_daa import (
    DEFAULT_PUSKESMAS_RECORDS,
    build_referral_graph,
    detect_cycle_dfs_3state,
    bfs_referral_hops,
    merge_sort_schedule,
)


def run_all_tests():
    results = []

    # TC-01: Normal dataset 7 antrean
    g1 = build_referral_graph(DEFAULT_PUSKESMAS_RECORDS)
    cyc1, path1 = detect_cycle_dfs_3state(g1)
    hops1 = bfs_referral_hops(g1, "PK-001")
    assert cyc1 is False and path1 == []
    assert hops1 == [("PK-001", 0), ("RJ-001", 1), ("RJ-004", 1), ("RJ-002", 2), ("RJ-003", 3)]
    results.append(("TC-01", "Normal", "Dataset default 7 antrean (PK-001..RJ-004)", "PASS"))

    # TC-02: Stabilitas Merge Sort 4-way tie pada jam 09:00
    tie_records = [
        ("PK-10", "REGULER", "09:00", "POLI-UMUM", "DR-01", None, "MENUNGGU"),
        ("PK-02", "REGULER", "08:00", "POLI-GIGI", "DR-02", None, "SELESAI"),
        ("PK-20", "REGULER", "09:00", "POLI-KIA", "DR-03", None, "MENUNGGU"),
        ("PK-30", "REGULER", "09:00", "POLI-LAB", "DR-04", None, "MENUNGGU"),
        ("RJ-01", "RUJUKAN", "09:00", "POLI-FARMASI", "DR-07", "PK-02", "MENUNGGU"),
    ]
    sorted_tie = merge_sort_schedule(tie_records)
    assert [r[0] for r in sorted_tie] == ["PK-02", "PK-10", "PK-20", "PK-30", "RJ-01"]
    results.append(("TC-02", "Stabilitas", "Merge Sort 4-way tie pada jam 09:00", "PASS"))

    # TC-03: Boundary dataset kosong
    g3 = build_referral_graph([])
    assert g3 == {}
    assert detect_cycle_dfs_3state(g3) == (False, [])
    assert bfs_referral_hops(g3, "PK-001") == []
    assert merge_sort_schedule([]) == []
    results.append(("TC-03", "Boundary", "Dataset kosong ([])", "PASS"))

    # TC-04: Boundary simpul terisolasi PK-002
    iso_records = [("PK-002", "REGULER", "08:30", "POLI-GIGI", "DR-02", None, "SELESAI")]
    g4 = build_referral_graph(iso_records)
    assert detect_cycle_dfs_3state(g4) == (False, [])
    assert bfs_referral_hops(g4, "PK-002") == [("PK-002", 0)]
    results.append(("TC-04", "Boundary", "Simpul terisolasi PK-002", "PASS"))

    # TC-05: Siklus/Regresi RJ-003 -> RJ-001 (DFS mendeteksi siklus, BFS unik & terminasi)
    cyc_records = [
        ("PK-001", "REGULER", "08:00", "POLI-UMUM", "DR-01", None, "SELESAI"),
        ("RJ-001", "RUJUKAN", "09:00", "POLI-LAB", "DR-04", "RJ-003", "MENUNGGU"),
        ("RJ-002", "RUJUKAN", "10:00", "POLI-RADIOLOGI", "DR-05", "RJ-001", "MENUNGGU"),
        ("RJ-003", "RUJUKAN", "11:00", "POLI-SPESIALIS", "DR-06", "RJ-002", "MENUNGGU"),
    ]
    g5 = build_referral_graph(cyc_records)
    has_c5, _ = detect_cycle_dfs_3state(g5)
    hops5 = bfs_referral_hops(g5, "PK-001")
    ids5 = [x[0] for x in hops5]
    assert has_c5 is True
    assert len(ids5) == len(set(ids5))
    results.append(("TC-05", "Siklus/Regresi", "Siklus RJ-003 -> RJ-001 (DFS & BFS unik)", "PASS"))

    # TC-06: Invalid ID fiktif PK-999
    assert bfs_referral_hops(g1, "PK-999") == []
    results.append(("TC-06", "Invalid", "Pencarian BFS ID fiktif PK-999", "PASS"))

    # TC-07: Disconnected siklus komponen terpisah (X1 <-> X2)
    disc_records = [
        ("PK-001", "REGULER", "08:00", "POLI-UMUM", "DR-01", None, "SELESAI"),
        ("X1", "RUJUKAN", "09:00", "POLI-LAB", "DR-04", "X2", "MENUNGGU"),
        ("X2", "RUJUKAN", "09:30", "POLI-FARMASI", "DR-07", "X1", "MENUNGGU"),
    ]
    g7 = build_referral_graph(disc_records)
    has_c7, _ = detect_cycle_dfs_3state(g7)
    assert has_c7 is True
    results.append(("TC-07", "Disconnected", "Siklus komponen terpisah (X1 <-> X2)", "PASS"))

    # TC-08: Scale/Depth rantai 2.500 simpul tanpa RecursionError
    chain_records = [("N-0000", "REGULER", "08:00", "POLI-UMUM", "DR-01", None, "SELESAI")]
    for i in range(1, 2500):
        chain_records.append((f"N-{i:04d}", "RUJUKAN", "09:00", "POLI-LAB", "DR-04", f"N-{i-1:04d}", "MENUNGGU"))
    g8 = build_referral_graph(chain_records)
    has_c8, _ = detect_cycle_dfs_3state(g8)
    hops8 = bfs_referral_hops(g8, "N-0000")
    assert has_c8 is False
    assert len(hops8) == 2500
    results.append(("TC-08", "Scale/Depth", "Graf rantai dalam 2.500 simpul tanpa RecursionError", "PASS"))

    with open("test_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["test_id", "category", "scenario", "status"])
        writer.writerows(results)

    for r in results:
        print(f"{r[0]} | {r[1]:<12} | {r[2]:<48} | {r[3]}")


if __name__ == "__main__":
    run_all_tests()
