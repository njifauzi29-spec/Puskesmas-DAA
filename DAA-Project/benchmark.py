import csv
import gc
import statistics
import time
from dataset_generator import generate_puskesmas_dataset
from puskesmas_daa import (
    build_referral_graph,
    detect_cycle_dfs_3state,
    bfs_referral_hops,
    merge_sort_schedule,
)


def run_benchmark(scales=(10, 50, 100, 500), repeats=30, warmups=5):
    rows = []
    for v_size in scales:
        records = generate_puskesmas_dataset(v_size, seed=1000 + v_size, allow_cycle=False)
        for _ in range(warmups):
            g_w = build_referral_graph(records)
            detect_cycle_dfs_3state(g_w)
            bfs_referral_hops(g_w, records[0][0])
            merge_sort_schedule(records)

        for rep in range(1, repeats + 1):
            seed = 1000 * v_size + rep
            recs_rep = generate_puskesmas_dataset(v_size, seed=seed, allow_cycle=False)

            gc_was_enabled = gc.isenabled()
            gc.disable()
            try:
                t_start_e2e = time.perf_counter()

                t0 = time.perf_counter()
                g = build_referral_graph(recs_rep)
                t_build = (time.perf_counter() - t0) * 1000.0

                t0 = time.perf_counter()
                detect_cycle_dfs_3state(g)
                t_dfs = (time.perf_counter() - t0) * 1000.0

                t0 = time.perf_counter()
                bfs_referral_hops(g, recs_rep[0][0])
                t_bfs = (time.perf_counter() - t0) * 1000.0

                t0 = time.perf_counter()
                merge_sort_schedule(recs_rep)
                t_sort = (time.perf_counter() - t0) * 1000.0

                t_e2e = (time.perf_counter() - t_start_e2e) * 1000.0
            finally:
                if gc_was_enabled:
                    gc.enable()

            e_count = sum(len(v) for v in g.values())
            rows.append({
                "input_size": v_size,
                "edges": e_count,
                "repetition": rep,
                "seed": seed,
                "graph_build_ms": round(t_build, 6),
                "dfs_ms": round(t_dfs, 6),
                "bfs_ms": round(t_bfs, 6),
                "mergesort_ms": round(t_sort, 6),
                "pipeline_e2e_ms": round(t_e2e, 6),
            })

    with open("benchmark_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"{'Skala (V/n)':<12} | {'Edges (E)':<10} | {'Build (ms)':<11} | {'DFS (ms)':<10} | {'BFS (ms)':<10} | {'Sort (ms)':<10} | {'E2E (ms)':<10}")
    print("-" * 86)
    for v_size in scales:
        sub = [r for r in rows if r["input_size"] == v_size]
        e_med = int(statistics.median([r["edges"] for r in sub]))
        b_med = statistics.median([r["graph_build_ms"] for r in sub])
        d_med = statistics.median([r["dfs_ms"] for r in sub])
        f_med = statistics.median([r["bfs_ms"] for r in sub])
        s_med = statistics.median([r["mergesort_ms"] for r in sub])
        e2e_med = statistics.median([r["pipeline_e2e_ms"] for r in sub])
        print(f"{v_size:<12} | {e_med:<10} | {b_med:<11.4f} | {d_med:<10.4f} | {f_med:<10.4f} | {s_med:<10.4f} | {e2e_med:<10.4f}")


if __name__ == "__main__":
    run_benchmark()
