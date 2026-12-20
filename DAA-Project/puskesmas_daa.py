from collections import deque
import json

DEFAULT_PUSKESMAS_RECORDS = [
    ("PK-001", "REGULER", "08:00", "POLI-UMUM", "DR-01", None, "SELESAI"),
    ("RJ-001", "RUJUKAN", "09:00", "POLI-LAB", "DR-04", "PK-001", "MENUNGGU"),
    ("RJ-004", "RUJUKAN", "09:00", "POLI-FARMASI", "DR-07", "PK-001", "MENUNGGU"),
    ("RJ-002", "RUJUKAN", "10:00", "POLI-RADIOLOGI", "DR-05", "RJ-001", "MENUNGGU"),
    ("RJ-003", "RUJUKAN", "11:00", "POLI-SPESIALIS", "DR-06", "RJ-002", "MENUNGGU"),
    ("PK-002", "REGULER", "08:30", "POLI-GIGI", "DR-02", None, "SELESAI"),
    ("PK-003", "REGULER", "09:00", "POLI-KIA", "DR-03", None, "MENUNGGU"),
]

VALID_QUEUE_TYPES = {"REGULER", "RUJUKAN"}
VALID_STATUSES = {"MENUNGGU", "DIPROSES", "SELESAI", "BATAL"}


def validate_record(rec):
    if not isinstance(rec, (tuple, list)) or len(rec) != 7:
        raise ValueError("Record harus berupa tuple/list dengan 7 field: (queue_id, queue_type, time_slot, poli_id, doctor_id, parent_ref_id, status)")
    queue_id, queue_type, time_slot, poli_id, doctor_id, parent_ref_id, status = rec
    if not queue_id or not isinstance(queue_id, str):
        raise ValueError("queue_id tidak boleh kosong")
    if queue_type not in VALID_QUEUE_TYPES:
        raise ValueError(f"queue_type tidak valid: {queue_type}")
    if not time_slot or not isinstance(time_slot, str):
        raise ValueError("time_slot tidak boleh kosong")
    if status not in VALID_STATUSES:
        raise ValueError(f"status tidak valid: {status}")
    return {
        "queue_id": queue_id,
        "queue_type": queue_type,
        "time_slot": time_slot,
        "poli_id": poli_id,
        "doctor_id": doctor_id,
        "parent_ref_id": parent_ref_id,
        "status": status,
    }


def build_referral_graph(records):
    """Membangun graf berarah G=(V, E) menggunakan adjacency list dari record antrean Puskesmas."""
    graph = {}
    parsed = []
    for raw in records:
        item = validate_record(raw)
        parsed.append(item)
        qid = item["queue_id"]
        if qid not in graph:
            graph[qid] = []

    for item in parsed:
        parent = item["parent_ref_id"]
        qid = item["queue_id"]
        if parent is not None:
            if parent not in graph:
                graph[parent] = []
            if qid not in graph[parent]:
                graph[parent].append(qid)
    return graph


def detect_cycle_dfs_3state(graph):
    """
    Iterative 3-State DFS (WHITE=0, GRAY=1, BLACK=2) untuk mendeteksi siklus rujukan dalam O(V + E).
    Mengembalikan (has_cycle: bool, cycle_path: list[str]).
    """
    state = {node: 0 for node in graph}
    for start_node in graph:
        if state[start_node] != 0:
            continue
        state[start_node] = 1
        path = [start_node]
        stack = [(start_node, 0)]

        while stack:
            node, idx = stack[-1]
            neighbors = graph.get(node, [])
            if idx < len(neighbors):
                stack[-1] = (node, idx + 1)
                nxt = neighbors[idx]
                if nxt not in state:
                    state[nxt] = 0
                if state[nxt] == 1:
                    cycle_start = path.index(nxt)
                    return True, path[cycle_start:] + [nxt]
                elif state[nxt] == 0:
                    state[nxt] = 1
                    path.append(nxt)
                    stack.append((nxt, 0))
            else:
                state[node] = 2
                stack.pop()
                path.pop()

    return False, []


def bfs_referral_hops(graph, start_id):
    """
    Level-Order BFS dalam O(V + E) untuk menelusuri keterjangkauan rujukan dan jarak hop minimum
    dari antrean awal (start_id). Mengembalikan list of tuples (queue_id, hop_distance).
    """
    if start_id not in graph:
        return []
    visited = {start_id}
    queue = deque([(start_id, 0)])
    result = []

    while queue:
        curr, hop = queue.popleft()
        result.append((curr, hop))
        for nxt in graph.get(curr, []):
            if nxt not in visited:
                visited.add(nxt)
                queue.append((nxt, hop + 1))

    return result


def _merge_schedules(left, right):
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        # Menggunakan <= agar stabil: jika time_slot sama, elemen kiri (urutan awal) didahulukan
        if left[i][2] <= right[j][2]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    while i < len(left):
        merged.append(left[i])
        i += 1
    while j < len(right):
        merged.append(right[j])
        j += 1
    return merged


def merge_sort_schedule(records):
    """Stable Merge Sort berdasarkan time_slot dalam waktu O(n log n)."""
    items = [tuple(r) for r in records]
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left = merge_sort_schedule(items[:mid])
    right = merge_sort_schedule(items[mid:])
    return _merge_schedules(left, right)


if __name__ == "__main__":
    with open("dataset_puskesmas.json", "w", encoding="utf-8") as f:
        json.dump(
            [
                {
                    "queue_id": r[0],
                    "queue_type": r[1],
                    "time_slot": r[2],
                    "poli_id": r[3],
                    "doctor_id": r[4],
                    "parent_ref_id": r[5],
                    "status": r[6],
                }
                for r in DEFAULT_PUSKESMAS_RECORDS
            ],
            f,
            indent=2,
        )
    g = build_referral_graph(DEFAULT_PUSKESMAS_RECORDS)
    has_cyc, cyc_path = detect_cycle_dfs_3state(g)
    hops = bfs_referral_hops(g, "PK-001")
    ordered = merge_sort_schedule(DEFAULT_PUSKESMAS_RECORDS)
    print("Graf:", g)
    print("Siklus:", has_cyc, cyc_path)
    print("BFS Hop dari PK-001:", hops)
    print("Jadwal Terurut:", [(x[0], x[2], x[3]) for x in ordered])
