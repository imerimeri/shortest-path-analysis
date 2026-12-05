"""Experimental runtime benchmark for single-source shortest path algorithms.

Measures execution times across sparse (E ≈ 4V) and dense (E ≈ V^2 / 4) random
graphs, saves CSV results and theoretical complexity ratio tables, and plots
Time vs V charts with matplotlib in results/.
"""

from __future__ import annotations

import csv
import math
import os
import statistics
import sys
import time

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.bellman_ford import bellman_ford  # noqa: E402
from src.dijkstra_array import dijkstra_array  # noqa: E402
from src.dijkstra_heap import dijkstra_heap  # noqa: E402
from src.graph import generate_random_graph  # noqa: E402

V_VALUES = [100, 500, 1000, 2000, 5000, 10000]
REPEATS = 5

ALGORITHMS = {
    "dijkstra_array": {
        "label": "Dijkstra (Dizi / O(V^2))",
        "fn": dijkstra_array,
        "theory_label": "V^2",
        "theory_fn": lambda v, e: float(v * v),
        "limits": {"sparse": 10000, "dense": 2000},
    },
    "dijkstra_heap": {
        "label": "Dijkstra (Min-Heap / O((V+E)logV))",
        "fn": dijkstra_heap,
        "theory_label": "(V+E)log2(V)",
        "theory_fn": lambda v, e: (v + e) * math.log2(v),
        "limits": {"sparse": 10000, "dense": 2000},
    },
    "bellman_ford": {
        "label": "Bellman-Ford (O(VE))",
        "fn": bellman_ford,
        "theory_label": "V*E",
        "theory_fn": lambda v, e: float(v * e),
        "limits": {"sparse": 5000, "dense": 1000},
    },
}

GRAPH_TYPES = {
    "sparse": {"label": "Seyrek Çizge (E ≈ 4V)", "max_v": 10000},
    "dense": {"label": "Yoğun Çizge (E ≈ V^2/4)", "max_v": 2000},
}


def run_single(algo_name: str, graph, source: int = 0) -> tuple[float, list[float]]:
    """Time one execution of an algorithm on graph from source."""
    fn = ALGORITHMS[algo_name]["fn"]
    start = time.perf_counter()
    res = fn(graph, source)
    elapsed = time.perf_counter() - start
    dist = res[0]
    return elapsed, dist


def run_benchmarks() -> list[dict]:
    """Run all (algorithm, graph_type, V) combinations with REPEATS repeats."""
    results: list[dict] = []

    for gtype, gmeta in GRAPH_TYPES.items():
        valid_vs = [v for v in V_VALUES if v <= gmeta["max_v"]]
        print(f"\n=== {gmeta['label']} ===")

        for v in valid_vs:
            # Pre-generate REPEATS graphs so all algorithms see identical inputs
            # and graph construction time is excluded from measurements.
            seed_base = 100000 if gtype == "sparse" else 200000
            graphs = [
                generate_random_graph(
                    num_vertices=v,
                    graph_type=gtype,
                    min_weight=1,
                    max_weight=100,
                    seed=seed_base + v * 10 + r,
                    ensure_connected=True,
                )
                for r in range(REPEATS)
            ]
            e = graphs[0].E
            reference_dists: list[list[float]] | None = None

            for algo_name, ameta in ALGORITHMS.items():
                if v > ameta["limits"][gtype]:
                    continue

                times: list[float] = []
                dists_for_check: list[list[float]] = []

                for r, graph in enumerate(graphs):
                    elapsed, dist = run_single(algo_name, graph, source=0)
                    times.append(elapsed)
                    if r == 0:
                        dists_for_check.append(dist)

                # Sanity check: all algorithms produce identical shortest distances
                if reference_dists is None:
                    reference_dists = dists_for_check
                elif dists_for_check[0] != reference_dists[0]:
                    raise AssertionError(
                        f"Distance mismatch on {gtype} V={v} for {algo_name}!"
                    )

                mean_t = statistics.mean(times)
                std_t = statistics.stdev(times) if len(times) > 1 else 0.0
                min_t = min(times)
                max_t = max(times)
                theory_val = ameta["theory_fn"](v, e)
                ratio = mean_t / theory_val

                row = {
                    "graph_type": gtype,
                    "algorithm": algo_name,
                    "algorithm_label": ameta["label"],
                    "V": v,
                    "E": e,
                    "repeats": REPEATS,
                    "mean_time_s": mean_t,
                    "std_time_s": std_t,
                    "min_time_s": min_t,
                    "max_time_s": max_t,
                    "theoretical_fn": ameta["theory_label"],
                    "theoretical_value": theory_val,
                    "ratio_t_over_f": ratio,
                }
                results.append(row)
                print(
                    f"  {algo_name:15s} | V={v:5d} | E={e:7d} | "
                    f"mean={mean_t:.6f}s ± {std_t:.6f}s | "
                    f"T/{ameta['theory_label']}={ratio:.3e}"
                )

    return results


def save_csv_outputs(results: list[dict], results_dir: str) -> None:
    """Write benchmark_results.csv and complexity_ratios.csv."""
    os.makedirs(results_dir, exist_ok=True)

    full_csv = os.path.join(results_dir, "benchmark_results.csv")
    full_fields = [
        "graph_type",
        "algorithm",
        "V",
        "E",
        "repeats",
        "mean_time_s",
        "std_time_s",
        "min_time_s",
        "max_time_s",
        "theoretical_fn",
        "theoretical_value",
        "ratio_t_over_f",
    ]
    with open(full_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=full_fields)
        writer.writeheader()
        for r in results:
            writer.writerow({k: r[k] for k in full_fields})

    ratio_csv = os.path.join(results_dir, "complexity_ratios.csv")
    ratio_fields = [
        "graph_type",
        "algorithm",
        "V",
        "E",
        "mean_time_s",
        "theoretical_fn",
        "theoretical_value",
        "ratio_t_over_f",
        "ratio_ns_per_op",
    ]
    with open(ratio_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=ratio_fields)
        writer.writeheader()
        for r in results:
            writer.writerow(
                {
                    "graph_type": r["graph_type"],
                    "algorithm": r["algorithm"],
                    "V": r["V"],
                    "E": r["E"],
                    "mean_time_s": f"{r['mean_time_s']:.6f}",
                    "theoretical_fn": r["theoretical_fn"],
                    "theoretical_value": f"{r['theoretical_value']:.2f}",
                    "ratio_t_over_f": f"{r['ratio_t_over_f']:.4e}",
                    "ratio_ns_per_op": f"{r['ratio_t_over_f'] * 1e9:.2f}",
                }
            )


def save_markdown_tables(results: list[dict], results_dir: str) -> None:
    """Save formatted Markdown tables of runtime and theoretical complexity ratios."""
    md_path = os.path.join(results_dir, "complexity_ratios.md")
    lines = [
        "# Deneysel Karmaşıklık ve Teorik Oran Tabloları",
        "",
        f"Her `(algoritma, girdi türü, V)` üçlüsü için **{REPEATS} tekrarlı** ortalama süre (saniye) "
        "ve ölçülen sürenin öngörülen teorik fonksiyona (`V^2`, `(V+E)log2(V)`, `V*E`) oranı aşağıdadır.",
        "",
    ]

    for gtype, gmeta in GRAPH_TYPES.items():
        lines.append(f"## {gmeta['label']}")
        lines.append("")
        lines.append(
            "| Algoritma | V | E | Ort. Süre (s) | Std Sapma (s) | Teorik Fonksiyon f(V,E) | f(V,E) Değeri | Oran T / f(V,E) | Oran (ns / birim işlem) |"
        )
        lines.append(
            "| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: |"
        )
        subset = [r for r in results if r["graph_type"] == gtype]
        for r in subset:
            lines.append(
                f"| {r['algorithm_label']} | {r['V']} | {r['E']} | "
                f"{r['mean_time_s']:.6f} | {r['std_time_s']:.6f} | "
                f"`{r['theoretical_fn']}` | {r['theoretical_value']:,.0f} | "
                f"{r['ratio_t_over_f']:.3e} | {r['ratio_t_over_f'] * 1e9:.2f} |"
            )
        lines.append("")

    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def plot_graph_type(results: list[dict], gtype: str, out_path: str) -> None:
    """Plot Time vs V (full comparison + log-scale / Dijkstra detail) for one graph type."""
    colors = {
        "dijkstra_array": "#1f77b4",
        "dijkstra_heap": "#2ca02c",
        "bellman_ford": "#d62728",
    }
    markers = {
        "dijkstra_array": "o",
        "dijkstra_heap": "s",
        "bellman_ford": "^",
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2), dpi=150)
    subset = [r for r in results if r["graph_type"] == gtype]

    # Left subplot: Linear scale (all 3 algorithms)
    # Right subplot: Log-Log / Semi-log Y scale to clearly distinguish Dijkstra curves
    for algo_name, ameta in ALGORITHMS.items():
        rows = [r for r in subset if r["algorithm"] == algo_name]
        if not rows:
            continue
        vs = [r["V"] for r in rows]
        means = [r["mean_time_s"] for r in rows]
        stds = [r["std_time_s"] for r in rows]

        ax1.errorbar(
            vs,
            means,
            yerr=stds,
            label=ameta["label"],
            color=colors[algo_name],
            marker=markers[algo_name],
            linewidth=2,
            markersize=6,
            capsize=3,
        )
        ax2.plot(
            vs,
            means,
            label=ameta["label"],
            color=colors[algo_name],
            marker=markers[algo_name],
            linewidth=2,
            markersize=6,
        )

    title_prefix = GRAPH_TYPES[gtype]["label"]
    ax1.set_title(f"{title_prefix} — Doğrusal Ölçek", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Düğüm Sayısı (V)")
    ax1.set_ylabel("Ortalama Çalışma Süresi (saniye)")
    ax1.grid(True, linestyle="--", alpha=0.5)
    ax1.legend(fontsize=8.5)

    ax2.set_title(f"{title_prefix} — Logaritmik Y Ölçeği", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Düğüm Sayısı (V)")
    ax2.set_ylabel("Ortalama Çalışma Süresi (saniye, log)")
    ax2.set_yscale("log")
    ax2.grid(True, which="both", linestyle="--", alpha=0.4)
    ax2.legend(fontsize=8.5)

    fig.suptitle(
        f"En Kısa Yol Algoritmaları Performans Karşılaştırması ({title_prefix})",
        fontsize=13,
        fontweight="bold",
        y=1.01,
    )
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def plot_dijkstra_detail(results: list[dict], out_path: str) -> None:
    """Plot a focused comparison between Array-based and Min-Heap Dijkstra."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0), dpi=150)

    for ax, gtype in [(ax1, "sparse"), (ax2, "dense")]:
        for algo_name, color, marker in [
            ("dijkstra_array", "#1f77b4", "o"),
            ("dijkstra_heap", "#2ca02c", "s"),
        ]:
            rows = [
                r
                for r in results
                if r["graph_type"] == gtype and r["algorithm"] == algo_name
            ]
            vs = [r["V"] for r in rows]
            means = [r["mean_time_s"] * 1000.0 for r in rows]  # ms
            stds = [r["std_time_s"] * 1000.0 for r in rows]
            ax.errorbar(
                vs,
                means,
                yerr=stds,
                label=ALGORITHMS[algo_name]["label"],
                color=color,
                marker=marker,
                linewidth=2,
                markersize=6,
                capsize=3,
            )

        ax.set_title(GRAPH_TYPES[gtype]["label"], fontsize=11, fontweight="bold")
        ax.set_xlabel("Düğüm Sayısı (V)")
        ax.set_ylabel("Ortalama Çalışma Süresi (milisaniye)")
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend(fontsize=8.5)

    fig.suptitle(
        "Dizi Tabanlı ve Min-Heap Tabanlı Dijkstra Karşılaştırması (Seyrek vs. Yoğun)",
        fontsize=13,
        fontweight="bold",
        y=1.01,
    )
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    results_dir = os.path.join(PROJECT_ROOT, "results")
    results = run_benchmarks()
    save_csv_outputs(results, results_dir)
    save_markdown_tables(results, results_dir)

    plot_graph_type(results, "sparse", os.path.join(results_dir, "sparse_runtime.png"))
    plot_graph_type(results, "dense", os.path.join(results_dir, "dense_runtime.png"))
    plot_dijkstra_detail(results, os.path.join(results_dir, "dijkstra_comparison.png"))

    print(f"\nTüm benchmark çıktıları '{results_dir}' klasörüne kaydedildi.")


if __name__ == "__main__":
    main()
