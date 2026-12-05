"""Bursa Teknik Üniversitesi (BTÜ) Mimar Sinan Yerleşkesi ve Yıldırım Yol Ağı Uygulaması.

En az 20 düğüm ve 40 yönlü kenardan oluşan gerçekçi bir kampüs + yakın çevre
ulaşım ağı (yürüyüş, ring ve araç/bağlantı yolları; saniye cinsinden seyahat
süreleri) modeller ve en az 3 başlangıç-varış çifti için en kısa yolları hesaplar.
"""

from __future__ import annotations

import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.bellman_ford import bellman_ford  # noqa: E402
from src.dijkstra_array import dijkstra_array  # noqa: E402
from src.dijkstra_heap import dijkstra_heap  # noqa: E402
from src.graph import DirectedGraph, reconstruct_path  # noqa: E402

NODES: list[str] = [
    "Mimar Sinan Metro İstasyonu",              # 0
    "Arabayatağı Metro İstasyonu",              # 1
    "Batı Giriş Kapısı (Ana Giriş)",            # 2
    "Doğu Giriş Kapısı (Eğitim Cd.)",           # 3
    "Güney Kapısı (Ankara Yolu)",               # 4
    "Rektörlük Binası",                         # 5
    "Merkez Kütüphane",                         # 6
    "A Blok (MDBF - Bilgisayar / Elektrik)",    # 7
    "B Blok (Mühendislik Derslikleri)",         # 8
    "C Blok (Mimarlık ve Tasarım Fak.)",        # 9
    "D Blok (İnsan ve Toplum Bilimleri)",       # 10
    "E Blok (Merkezi Laboratuvarlar)",          # 11
    "F Blok (Yabancı Diller / Hazırlık)",       # 12
    "Merkezi Yemekhane ve Kafeterya",           # 13
    "Turkuaz Amfi ve Öğrenci Meydanı",          # 14
    "Kapalı Spor Salonu",                       # 15
    "BTÜ Teknokent / BUTEKOM",                  # 16
    "Açık Otopark (Batı)",                      # 17
    "Ring Durağı (Merkez)",                     # 18
    "KYK Erkek Öğrenci Yurdu (Yıldırım)",       # 19
    "KYK Kız Öğrenci Yurdu (Mimar Sinan)",      # 20
    "Yıldırım Kültür Merkezi Durağı",           # 21
]

# Directed weighted edges: (u, v, travel_time_seconds)
# Includes one-way ring roads and asymmetric slope/traffic durations.
DIRECTED_EDGES: list[tuple[int, int, int]] = [
    # Metro ve çevre bağlantıları
    (0, 2, 210),   # Mimar Sinan Metro -> Batı Ana Giriş
    (2, 0, 195),   # Batı Ana Giriş -> Mimar Sinan Metro (hafif iniş)
    (0, 20, 160),  # Mimar Sinan Metro -> KYK Kız Yurdu
    (20, 0, 175),
    (0, 4, 240),   # Mimar Sinan Metro -> Güney Kapısı
    (4, 0, 250),
    (1, 3, 270),   # Arabayatağı Metro -> Doğu Giriş
    (3, 1, 260),
    (1, 19, 190),  # Arabayatağı Metro -> KYK Erkek Yurdu
    (19, 1, 205),
    (1, 21, 150),  # Arabayatağı Metro -> Yıldırım Kültür Merkezi
    (21, 1, 150),
    # Yurtlar ve çevre kapı bağlantıları
    (19, 3, 180),  # KYK Erkek Yurdu -> Doğu Giriş
    (3, 19, 195),
    (19, 21, 140), # KYK Erkek Yurdu -> Yıldırım Kültür Merkezi
    (21, 19, 140),
    (20, 2, 130),  # KYK Kız Yurdu -> Batı Ana Giriş
    (2, 20, 145),
    (21, 16, 220), # Yıldırım Kültür Merkezi -> Teknokent
    (16, 21, 215),
    # Kapılar -> Kampüs içi ana arterler (tek yönlü araç ringi + yürüyüş yolları)
    (2, 17, 65),   # Batı Giriş -> Açık Otopark
    (17, 2, 70),
    (2, 5, 95),    # Batı Giriş -> Rektörlük
    (5, 2, 95),
    (17, 18, 80),  # Açık Otopark -> Ring Durağı
    (18, 5, 60),   # Ring Durağı -> Rektörlük (tek yön ring)
    (5, 6, 75),    # Rektörlük -> Merkez Kütüphane
    (6, 5, 80),
    (4, 17, 110),  # Güney Kapısı -> Açık Otopark
    (4, 16, 155),  # Güney Kapısı -> Teknokent
    (16, 4, 160),
    # Kampüs merkezi & fakülte blokları
    (5, 14, 70),   # Rektörlük -> Turkuaz Amfi
    (14, 5, 75),
    (6, 14, 65),   # Kütüphane -> Turkuaz Amfi
    (14, 6, 65),
    (6, 7, 85),    # Kütüphane -> A Blok (MDBF)
    (7, 6, 90),
    (14, 7, 75),   # Turkuaz Amfi -> A Blok
    (7, 14, 75),
    (14, 13, 55),  # Turkuaz Amfi -> Yemekhane
    (13, 14, 60),
    (18, 13, 50),  # Ring Durağı -> Yemekhane
    (13, 18, 55),
    (13, 8, 70),   # Yemekhane -> B Blok
    (8, 13, 70),
    (7, 8, 50),    # A Blok -> B Blok
    (8, 7, 50),
    (8, 9, 65),    # B Blok -> C Blok (Mimarlık)
    (9, 8, 65),
    (9, 10, 60),   # C Blok -> D Blok (İTBF)
    (10, 9, 60),
    (10, 12, 85),  # D Blok -> F Blok (Hazırlık)
    (12, 10, 85),
    (7, 11, 110),  # A Blok -> E Blok (Lablar)
    (11, 7, 115),
    (8, 11, 95),   # B Blok -> E Blok (Lablar)
    (11, 8, 100),
    (11, 15, 105), # E Blok -> Spor Salonu
    (15, 11, 105),
    (12, 3, 95),   # F Blok -> Doğu Giriş
    (3, 12, 90),
    (15, 3, 125),  # Spor Salonu -> Doğu Giriş
    (3, 15, 120),
    (16, 11, 135), # Teknokent -> E Blok (Lablar)
    (11, 16, 140),
    (16, 15, 145), # Teknokent -> Spor Salonu
    (15, 16, 145),
    (13, 15, 130), # Yemekhane -> Spor Salonu
    (15, 13, 130),
    (18, 8, 90),   # Ring Durağı -> B Blok (ring hattı tek yön)
]


def build_campus_graph() -> DirectedGraph:
    """Construct the BTÜ Mimar Sinan Campus & Yıldırım road network."""
    graph = DirectedGraph(len(NODES), labels=NODES)
    for u, v, w in DIRECTED_EDGES:
        graph.add_edge(u, v, w)
    return graph


def format_duration(seconds: float) -> str:
    """Format duration in seconds as X dk Y sn."""
    total_s = int(round(seconds))
    mins, secs = divmod(total_s, 60)
    if mins == 0:
        return f"{secs} sn"
    return f"{mins} dk {secs} sn ({total_s} sn)"


def solve_route(graph: DirectedGraph, source: int, target: int) -> dict:
    """Compute shortest route and cross-verify across all 3 algorithms."""
    dist_heap, parent_heap = dijkstra_heap(graph, source)
    dist_arr, _ = dijkstra_array(graph, source)
    dist_bf, _, has_neg_cycle = bellman_ford(graph, source)

    assert not has_neg_cycle, "Kampüs yol ağında negatif çevrim beklenmez."
    assert dist_heap[target] == dist_arr[target] == dist_bf[target], (
        "Algoritmalar farklı uzaklık üretti!"
    )

    path = reconstruct_path(parent_heap, source, target)
    segments = []
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        w = min(weight for nbr, weight in graph.neighbors(u) if nbr == v)
        segments.append((graph.get_label(u), graph.get_label(v), w))

    return {
        "source": source,
        "target": target,
        "source_label": graph.get_label(source),
        "target_label": graph.get_label(target),
        "distance_s": dist_heap[target],
        "path": path,
        "path_labels": [graph.get_label(idx) for idx in path],
        "segments": segments,
    }


def main() -> None:
    graph = build_campus_graph()
    assert graph.V >= 20, f"En az 20 düğüm gerekli, mevcut: {graph.V}"
    assert graph.E >= 40, f"En az 40 kenar gerekli, mevcut: {graph.E}"

    queries = [
        (0, 11),   # Mimar Sinan Metro -> E Blok (Merkezi Laboratuvarlar)
        (19, 7),   # KYK Erkek Öğrenci Yurdu -> A Blok (MDBF)
        (16, 6),   # BTÜ Teknokent / BUTEKOM -> Merkez Kütüphane
        (1, 15),   # Arabayatağı Metro -> Kapalı Spor Salonu
    ]

    lines: list[str] = [
        "=" * 76,
        "BTÜ Mimar Sinan Yerleşkesi ve Yıldırım Çevresi Yol Ağı En Kısa Yol Raporu",
        f"Toplam Düğüm (V): {graph.V} | Toplam Yönlü Kenar (E): {graph.E}",
        "=" * 76,
    ]

    for idx, (src, dst) in enumerate(queries, start=1):
        res = solve_route(graph, src, dst)
        lines.append(
            f"\n[{idx}] {res['source_label']} ({src})  --->  {res['target_label']} ({dst})"
        )
        lines.append(f"    Toplam En Kısa Süre : {format_duration(res['distance_s'])}")
        lines.append("    Güzergâh Adımları   :")
        for step_no, (u_lbl, v_lbl, seg_w) in enumerate(res["segments"], start=1):
            lines.append(f"      {step_no}. {u_lbl} -> {v_lbl}  [{seg_w} sn]")

    report_text = "\n".join(lines)
    print(report_text)

    results_dir = os.path.join(PROJECT_ROOT, "results")
    os.makedirs(results_dir, exist_ok=True)
    out_file = os.path.join(results_dir, "campus_routes.txt")
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(report_text + "\n")
    print(f"\nRapor '{out_file}' dosyasına kaydedildi.")


if __name__ == "__main__":
    main()
