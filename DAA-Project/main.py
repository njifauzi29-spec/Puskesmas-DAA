from collections import deque
import csv
import os


# Dataset default sintetis (6 unit layanan, 8 catatan perpindahan)
DEFAULT_TRANSACTIONS = [
    ("R01", "A", "B", 50, "09:00"),
    ("R02", "A", "C", 20, "09:02"),
    ("R03", "B", "D", 45, "09:05"),
    ("R04", "C", "D", 15, "09:07"),
    ("R05", "D", "E", 40, "09:10"),
    ("R06", "E", "B", 35, "09:12"),
    ("R07", "E", "F", 10, "09:15"),
    ("R08", "F", "C", 9,  "09:18"),
]

UNIT_LABELS = {
    "A": "Poli Umum",
    "B": "Laboratorium",
    "C": "Poli Gigi",
    "D": "Poli KIA",
    "E": "Apotek",
    "F": "Kasir",
}


def load_transactions_from_csv(filepath):
    """Membaca dataset transaksi rujukan dari file CSV dengan validasi input."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File dataset tidak ditemukan: {filepath}")

    records = []
    with open(filepath, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rid = row["id"].strip()
            sender = row["unit_asal"].strip()
            receiver = row["unit_tujuan"].strip()
            volume = int(row["volume_pasien"])
            waktu = row["waktu"].strip()
            validate_record(rid, sender, receiver, volume, waktu)
            records.append((rid, sender, receiver, volume, waktu))
    return records


def validate_record(rid, sender, receiver, volume, waktu):
    """Validasi integritas setiap record transaksi (mencegah input tidak valid)."""
    if not rid or not sender or not receiver or not waktu:
        raise ValueError(f"Field kosong terdeteksi pada record: {rid}")
    if not isinstance(volume, int) or volume < 0:
        raise ValueError(f"Volume pasien tidak valid ({volume}) pada record {rid}: harus bilangan bulat >= 0")


def build_graph(records):
    """
    Membangun Directed Graph menggunakan Adjacency List.
    Tetangga diurutkan secara alfabetis agar hasil penelusuran deterministik.
    """
    graph = {}
    for rid, sender, receiver, volume, waktu in records:
        validate_record(rid, sender, receiver, volume, waktu)
        graph.setdefault(sender, set()).add(receiver)
        graph.setdefault(receiver, set())
    return {unit: sorted(neighbors) for unit, neighbors in graph.items()}


def bfs_reachable(graph, start):
    """
    Algoritma 1: Breadth-First Search (BFS)
    Menelusuri seluruh unit layanan yang dapat dijangkau dari unit awal (start).
    Kompleksitas: Waktu O(V + E), Ruang O(V).
    """
    if start not in graph:
        return set()

    visited = set()
    queue = deque([start])

    while queue:
        node = queue.popleft()
        if node not in visited:
            visited.add(node)
            for neighbor in graph[node]:
                if neighbor not in visited:
                    queue.append(neighbor)
    return visited


def detect_cycle(graph):
    """
    Algoritma 2: Depth-First Search (DFS) dengan Pewarnaan 3-State (WHITE, GRAY, BLACK)
    Mendeteksi keberadaan siklus rujukan berarah (back edge).
    Kompleksitas: Waktu O(V + E), Ruang O(V).
    """
    state = {node: "WHITE" for node in graph}

    def dfs(node):
        state[node] = "GRAY"
        for neighbor in graph[node]:
            if state[neighbor] == "GRAY":
                return True  # Back edge ditemukan -> siklus terdeteksi
            if state[neighbor] == "WHITE":
                if dfs(neighbor):
                    return True
        state[node] = "BLACK"
        return False

    for node in graph:
        if state[node] == "WHITE":
            if dfs(node):
                return True
    return False


def find_cycle_path(graph):
    """Helper tambahan untuk menampilkan contoh lintasan siklus yang terdeteksi."""
    state = {node: "WHITE" for node in graph}
    parent = {}

    def dfs(node):
        state[node] = "GRAY"
        for neighbor in graph[node]:
            if state[neighbor] == "GRAY":
                path = [neighbor, node]
                curr = node
                while curr != neighbor and curr in parent:
                    curr = parent[curr]
                    path.append(curr)
                return list(reversed(path))
            if state[neighbor] == "WHITE":
                parent[neighbor] = node
                res = dfs(neighbor)
                if res:
                    return res
        state[node] = "BLACK"
        return None

    for node in graph:
        if state[node] == "WHITE":
            cycle = dfs(node)
            if cycle:
                return cycle
    return []


def sort_transactions(records):
    """
    Algoritma 3: Merge Sort (Descending berdasarkan Volume Pasien)
    Mengurutkan log perpindahan dari volume terbesar ke terkecil secara stabil.
    Kompleksitas: Waktu O(n log n), Ruang O(n).
    """
    if len(records) <= 1:
        return records[:]

    mid = len(records) // 2
    left = sort_transactions(records[:mid])
    right = sort_transactions(records[mid:])

    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i][3] >= right[j][3]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def run_cli_demo():
    print("=" * 65)
    print("SISTEM ANALISIS ALUR ANTREAN & RUJUKAN PUSKESMAS (INF203 - DAA)")
    print("=" * 65)

    csv_file = "dataset_puskesmas.csv"
    if os.path.exists(csv_file):
        records = load_transactions_from_csv(csv_file)
        print(f"[INFO] Memuat {len(records)} record dari {csv_file}")
    else:
        records = DEFAULT_TRANSACTIONS
        print(f"[INFO] Memuat {len(records)} record dataset bawaan")

    graph = build_graph(records)

    print("\n1. Representasi Graph Berarah (Adjacency List):")
    for unit in sorted(graph):
        label = UNIT_LABELS.get(unit, "Unit Tambahan")
        print(f"   {unit} ({label:12s}) -> {graph[unit]}")

    start_unit = input("\nMasukkan unit awal penelusuran BFS [default: A]: ").strip().upper() or "A"
    reachable = sorted(bfs_reachable(graph, start_unit))
    print(f"\n2. Hasil BFS Reachability dari '{start_unit}':")
    print(f"   Unit terjangkau ({len(reachable)} unit): {reachable}")

    has_cycle = detect_cycle(graph)
    cycle_path = find_cycle_path(graph) if has_cycle else []
    print("\n3. Hasil DFS Deteksi Siklus Rujukan:")
    print(f"   Status Siklus : {has_cycle}")
    if has_cycle:
        print(f"   Lintasan Siklus Terdeteksi: {' -> '.join(cycle_path)}")

    sorted_recs = sort_transactions(records)
    print("\n4. Hasil Merge Sort (Urutan Beban Volume Pasien Tertinggi):")
    for rank, (rid, u, v, vol, waktu) in enumerate(sorted_recs, start=1):
        print(f"   #{rank}. [{rid}] {u} -> {v} | Volume: {vol:2d} pasien | Waktu: {waktu}")

if __name__ == "__main__":
     run_cli_demo()