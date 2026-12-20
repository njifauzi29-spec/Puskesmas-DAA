from collections import deque
from main import (
    DEFAULT_TRANSACTIONS,
    build_graph,
    bfs_reachable,
    detect_cycle,
    sort_transactions,
)


# --- KODE BUG 1 & PERBAIKANNYA ---
def reachable_bug(graph, start):
    """BUG 1: visited tidak pernah diisi dan tidak dicek -> infinite loop pada graph bersiklus."""
    visited = set()
    queue = deque([start])
    steps = 0
    while queue:
        node = queue.popleft()
        steps += 1
        if steps > 100:  # Guard pengaman agar test tidak hang selamanya
            raise RuntimeError("Infinite loop terdeteksi pada reachable_bug!")
        for neighbor in graph.get(node, []):
            queue.append(neighbor)
    return visited


# --- KODE BUG 2 & PERBAIKANNYA ---
def detect_cycle_2state_bug(graph):
    """
    BUG 2: Hanya memakai 2 state (visited set) untuk graph berarah.
    Keliru menganggap cross/forward edge pada DAG (misal A->B->D dan A->C->D) sebagai siklus!
    """
    visited = set()

    def dfs(node):
        visited.add(node)
        for neighbor in graph.get(node, []):
            if neighbor in visited:
                return True  # BUG: Salah mengira node BLACK sebagai siklus!
            if dfs(neighbor):
                return True
        return False

    for node in graph:
        if node not in visited:
            if dfs(node):
                return True
    return False


# --- TEST SUITE LENGKAP (TC-01 s.d. TC-07) ---
def test_tc01_normal_graph():
    g = build_graph(DEFAULT_TRANSACTIONS)
    assert bfs_reachable(g, "A") == {"A", "B", "C", "D", "E", "F"}
    assert detect_cycle(g) is True


def test_tc02_empty_graph():
    assert bfs_reachable({}, "A") == set()
    assert detect_cycle({}) is False
    assert sort_transactions([]) == []


def test_tc03_nonexistent_start_unit():
    g = build_graph(DEFAULT_TRANSACTIONS)
    assert bfs_reachable(g, "Z") == set()


def test_tc04_isolated_vertex():
    g = {"G": []}
    assert bfs_reachable(g, "G") == {"G"}
    assert detect_cycle(g) is False


def test_tc05_dag_without_cycle():
    g_dag = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}
    assert detect_cycle(g_dag) is False


def test_tc06_duplicate_edges_and_zero_volume():
    dup_records = [
        ("R1", "A", "B", 10, "09:00"),
        ("R2", "A", "B", 0, "09:01"),
    ]
    g = build_graph(dup_records)
    assert g["A"] == ["B"]
    sorted_res = sort_transactions(dup_records)
    assert sorted_res[-1][3] == 0


def test_tc07_invalid_negative_volume():
    invalid_records = [("R99", "A", "B", -5, "10:00")]
    try:
        build_graph(invalid_records)
        assert False, "Seharusnya memunculkan ValueError untuk volume negatif"
    except ValueError:
        pass

def test_bug1_regression():
    g_cyclic = build_graph(DEFAULT_TRANSACTIONS)
    try:
        reachable_bug(g_cyclic, "A")
        assert False, "Seharusnya memunculkan RuntimeError pada reachable_bug"
    except RuntimeError:
        pass
    assert bfs_reachable(g_cyclic, "A") == {"A", "B", "C", "D", "E", "F"}

def test_bug2_regression():
    # DAG bentuk diamond: A->B->D dan A->C->D (bukan siklus)
    g_diamond = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}
    assert detect_cycle_2state_bug(g_diamond) is True   # Bug: False positive
    assert detect_cycle(g_diamond) is False             # Fixed (3-state): Akurat


if __name__ == "__main__":
    test_tc01_normal_graph()
    test_tc02_empty_graph()
    test_tc03_nonexistent_start_unit()
    test_tc04_isolated_vertex()
    test_tc05_dag_without_cycle()
    test_tc06_duplicate_edges_and_zero_volume()
    test_tc07_invalid_negative_volume()
    test_bug1_regression()
    test_bug2_regression()
    print("SEMUA TEST CASE (TC-01 s.d. TC-07) & REGRESSION TEST BUG 1-2 BERHASIL PASS!")
