# Project UAS INF203 — Desain dan Analisis Algoritma
## Analisis Alur Antrean dan Rujukan Layanan Puskesmas Berbasis Graph Berarah dan Pengurutan Beban Layanan

**Kelompok:** Antrean Puskesmas (INF203)  
**Anggota 1:** Muhammad Zufar Abdul Ghaffar (2025071031)  
**Anggota 2:** Rachmad Fauzi (2025071017)  

### Struktur Folder
- `main.py` — Implementasi inti Graph Berarah (Adjacency List), BFS Reachability, DFS 3-State Cycle Detection, dan Merge Sort.
- `dataset_puskesmas.csv` — Dataset sintetis 6 unit layanan dan 8 catatan rujukan.
- `test_suite.py` — 7 skenario pengujian otomatis (`TC-01` s.d. `TC-07`) dan analisis 2 bug (`reachable_bug` & `detect_cycle_2state_bug`).
- `benchmark.py` — Pengujian performa empiris pada 4 skala input sintetis (`V = 10, 50, 100, 500`).

### Cara Menjalankan di VS Code
1. Buka folder project di **Visual Studio Code**.
2. Buka terminal (`Ctrl + ~`) dan jalankan program utama:
   ```bash
   python main.py
   ```
3. Jalankan pengujian unit test:
   ```bash
   python test_suite.py
   ```
4. Jalankan benchmark performa:
   ```bash
   python benchmark.py
   ```
