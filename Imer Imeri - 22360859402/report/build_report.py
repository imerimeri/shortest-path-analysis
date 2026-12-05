"""Build styled HTML and PDF versions of the assignment report."""

from __future__ import annotations

import base64
import csv
import os
import subprocess
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(PROJECT_ROOT, "results")
REPORT_DIR = os.path.join(PROJECT_ROOT, "report")


def img_to_data_uri(path: str) -> str:
    """Encode PNG image as base64 data URI for reliable headless PDF embedding."""
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def load_ratio_rows(graph_type: str) -> list[dict[str, str]]:
    """Read complexity ratio rows for sparse or dense graphs from CSV."""
    csv_path = os.path.join(RESULTS_DIR, "benchmark_results.csv")
    rows: list[dict[str, str]] = []
    with open(csv_path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["graph_type"] == graph_type:
                rows.append(row)
    return rows


def render_table(rows: list[dict[str, str]]) -> str:
    """Render an HTML table from benchmark rows."""
    name_map = {
        "dijkstra_array": "Dijkstra (Dizi)",
        "dijkstra_heap": "Dijkstra (Min-Heap)",
        "bellman_ford": "Bellman-Ford",
    }
    html_rows = []
    for r in rows:
        mean_s = float(r["mean_time_s"])
        std_s = float(r["std_time_s"])
        th_val = float(r["theoretical_value"])
        ratio = float(r["ratio_t_over_f"])
        ns_op = ratio * 1e9
        html_rows.append(
            f"<tr>"
            f"<td>{name_map.get(r['algorithm'], r['algorithm'])}</td>"
            f"<td class='num'>{int(r['V']):,}</td>"
            f"<td class='num'>{int(r['E']):,}</td>"
            f"<td class='num'>{mean_s:.6f}</td>"
            f"<td class='num'>{std_s:.6f}</td>"
            f"<td><code>{r['theoretical_fn']}</code></td>"
            f"<td class='num'>{th_val:,.0f}</td>"
            f"<td class='num'>{ratio:.3e}</td>"
            f"<td class='num'>{ns_op:.2f}</td>"
            f"</tr>"
        )
    return (
        "<table>"
        "<thead><tr>"
        "<th>Algoritma</th><th>V</th><th>E</th><th>Ort. Süre (s)</th>"
        "<th>Std Sapma (s)</th><th>Teorik f(V,E)</th><th>f(V,E)</th>"
        "<th>T / f(V,E)</th><th>ns / işlem</th>"
        "</tr></thead>"
        f"<tbody>{''.join(html_rows)}</tbody>"
        "</table>"
    )


def build_html() -> str:
    """Assemble the complete academic report HTML."""
    sparse_img = img_to_data_uri(os.path.join(RESULTS_DIR, "sparse_runtime.png"))
    dense_img = img_to_data_uri(os.path.join(RESULTS_DIR, "dense_runtime.png"))
    cmp_img = img_to_data_uri(os.path.join(RESULTS_DIR, "dijkstra_comparison.png"))

    sparse_table = render_table(load_ratio_rows("sparse"))
    dense_table = render_table(load_ratio_rows("dense"))

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<title>Algoritma Analizi Proje Raporu — En Kısa Yol Algoritmaları</title>
<style>
  @page {{
    size: A4;
    margin: 20mm 18mm 20mm 18mm;
  }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #1f2937;
    line-height: 1.55;
    font-size: 10.5pt;
    margin: 0;
  }}
  .cover {{
    page-break-after: always;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 245mm;
    text-align: center;
    padding: 20mm 10mm;
    box-sizing: border-box;
    border: 1.5px solid #cbd5e1;
    border-radius: 6px;
  }}
  .cover h1 {{ font-size: 20pt; color: #0f172a; margin-bottom: 6px; }}
  .cover h2 {{ font-size: 14pt; color: #1e40af; font-weight: 600; margin-top: 4px; }}
  .cover h3 {{ font-size: 12pt; color: #334155; font-weight: 500; }}
  .cover .meta {{
    margin: 24px auto;
    width: 75%;
    border-collapse: collapse;
    text-align: left;
  }}
  .cover .meta td {{
    padding: 8px 12px;
    border: 1px solid #cbd5e1;
  }}
  .cover .meta td:first-child {{
    font-weight: 600;
    background: #f1f5f9;
    width: 40%;
  }}
  h1, h2, h3 {{ color: #0f172a; page-break-after: avoid; }}
  h2 {{
    border-bottom: 2px solid #1e40af;
    padding-bottom: 4px;
    margin-top: 22px;
    font-size: 13.5pt;
  }}
  h3 {{ font-size: 11.5pt; color: #1e3a8a; margin-top: 16px; }}
  pre {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-left: 4px solid #1e40af;
    padding: 10px 12px;
    font-family: "SFMono-Regular", Menlo, Consolas, monospace;
    font-size: 9pt;
    line-height: 1.45;
    white-space: pre-wrap;
    page-break-inside: avoid;
  }}
  code {{
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
    font-family: "SFMono-Regular", Menlo, Consolas, monospace;
    font-size: 9.2pt;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 12px 0;
    font-size: 9pt;
    page-break-inside: avoid;
  }}
  th, td {{
    border: 1px solid #cbd5e1;
    padding: 5px 7px;
    text-align: left;
  }}
  th {{
    background: #1e3a8a;
    color: #ffffff;
    font-weight: 600;
  }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  td.num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
  h4 {{ color: #1e3a8a; margin: 14px 0 6px 0; page-break-after: avoid; font-size: 10.5pt; }}
  .figure {{
    text-align: center;
    margin: 14px 0;
    page-break-inside: avoid;
  }}
  .figure img {{
    max-width: 100%;
    border: 1px solid #e2e8f0;
    border-radius: 4px;
  }}
  .caption {{
    font-size: 9pt;
    color: #475569;
    margin-top: 4px;
    font-style: italic;
  }}
  .toc {{ page-break-after: always; }}
  .toc ul {{ list-style: none; padding-left: 0; line-height: 1.9; }}
  .toc li.sub {{ padding-left: 20px; font-size: 10pt; color: #334155; }}
  .callout {{
    background: #eff6ff;
    border-left: 4px solid #2563eb;
    padding: 10px 14px;
    margin: 12px 0;
    page-break-inside: avoid;
  }}
</style>
</head>
<body>

<div class="cover">
  <div>
    <h3>BURSA TEKNİK ÜNİVERSİTESİ</h3>
    <h3>Mühendislik ve Doğa Bilimleri Fakültesi — Bilgisayar Mühendisliği Bölümü</h3>
    <p><strong>2026–2027 Eğitim-Öğretim Yılı</strong></p>
  </div>
  <div>
    <h1>ALGORİTMA ANALİZİ</h1>
    <h2>Proje Konu 3: Ağırlıklı Yönlü Çizgelerde Tek Kaynaklı En Kısa Yol Algoritmalarının Kuramsal ve Deneysel Analizi</h2>
  </div>
  <div>
    <table class="meta">
      <tr><td>Ders Adı</td><td>Algoritma Analizi</td></tr>
      <tr><td>Çalışma Türü</td><td>Bireysel</td></tr>
      <tr><td>Öğrenci Adı Soyadı</td><td>Imer Imeri</td></tr>
      <tr><td>Öğrenci Numarası</td><td>22360859402</td></tr>
      <tr><td>Teslim Tarihi</td><td>Aralık 2026</td></tr>
    </table>
  </div>
</div>

<div class="toc">
  <h2>İçindekiler</h2>
  <ul>
    <li><strong>1. Giriş</strong></li>
    <li><strong>2. Yöntem ve Kuramsal Analiz</strong></li>
    <li class="sub">2.1 Çizge Temsili ve Veri Yapılarının Karmaşıklığa Etkisi</li>
    <li class="sub">2.2 Algoritmaların Sözde Kodları, Zaman Karmaşıklığı ve Ek Bellek Analizi</li>
    <li class="sub">2.3 Dijkstra Algoritmasının Doğruluk Gerekçesi (Açgözlü Seçim Özelliği)</li>
    <li class="sub">2.4 Negatif Ağırlıklı Kenar Örneği ve Negatif Çevrim Tespiti</li>
    <li><strong>3. Deneysel Bulgular ve Karşılaştırma</strong></li>
    <li class="sub">3.1 Otomatik Doğrulama Testleri</li>
    <li class="sub">3.2 Seyrek ve Yoğun Çizgelerde Süre Ölçümleri ve Oran Tabloları</li>
    <li class="sub">3.3 Yoğun Çizgelerde Dizi vs. Yığın ve Bellman-Ford Tercih Koşulları</li>
    <li><strong>4. Uygulama: BTÜ Mimar Sinan Yerleşkesi ve Yıldırım Yol Ağı</strong></li>
    <li><strong>5. Sonuç</strong></li>
    <li><strong>6. Kaynakça ve Akademik Dürüstlük Beyanı</strong></li>
  </ul>
</div>

<h2>1. Giriş</h2>
<p>
Ağırlıklı yönlü bir <em>G = (V, E)</em> çizgesinde tek bir kaynak düğümden diğer tüm düğümlere giden en kısa yolların hesaplanması, navigasyon sistemlerinden ağ yönlendirme protokollerine kadar pek çok uygulamanın temel problemidir. Bu çalışmada veri yapısı seçiminin algoritmik karmaşıklığa etkisi üç algoritma üzerinden incelenmiştir: <strong>Dizi Tabanlı Dijkstra</strong> (<code>O(V²)</code>), <strong>İkili Yığın Tabanlı Dijkstra</strong> (<code>O((V+E) log V)</code>) ve <strong>Bellman-Ford</strong> (<code>O(VE)</code>).
</p>
<p>
Tüm yazılımlar Python 3.14 ile geliştirilmiş; komşuluk listesi (<code>src/graph.py</code>) ve ikili min-heap (<code>src/min_heap.py</code>) yapıları herhangi bir hazır çizge veya öncelik kuyruğu kütüphanesi kullanılmadan sıfırdan kodlanmıştır. Kapsam dışı tutulan Floyd-Warshall, A* ve Fibonacci yığını algoritmalarına yer verilmemiş; <code>networkx</code> yalnızca <code>tests/test_correctness.py</code> içinde sonuç doğrulaması amacıyla kullanılmıştır.
</p>

<h2>2. Yöntem ve Kuramsal Analiz</h2>

<h3>2.1 Çizge Temsili ve Veri Yapılarının Karmaşıklığa Etkisi</h3>
<table>
  <thead>
    <tr><th>Özellik</th><th>Komşuluk Listesi (Adjacency List)</th><th>Komşuluk Matrisi (Adjacency Matrix)</th></tr>
  </thead>
  <tbody>
    <tr><td>Bellek Karmaşıklığı</td><td><code>O(V + E)</code></td><td><code>O(V²)</code></td></tr>
    <tr><td><code>u</code> düğümünün komşularını gezme</td><td><code>O(outdeg(u))</code></td><td><code>O(V)</code></td></tr>
    <tr><td>Kenar varlığı sorgulama <code>(u, v)</code></td><td><code>O(outdeg(u))</code></td><td><code>O(1)</code></td></tr>
    <tr><td>Dijkstra (Min-Heap) toplam zamanı</td><td><code>O((V + E) log V)</code></td><td><code>O(V² + E log V)</code></td></tr>
  </tbody>
</table>
<p>
Komşuluk matrisi kullanıldığında, her düğüm çıkarımında yalnızca gerçek komşular yerine tüm <code>V</code> sütunun taranması gerektiğinden toplam tarama maliyeti seyrek çizgelerde bile <code>O(V²)</code> olur ve yığın kullanımının sağladığı asimptotik hız kazancı kaybolur. Komşuluk listesi ise tüm komşu taramalarını toplam <code>E</code> adımda tamamlar. Ayrıca <code>MinHeap</code> sınıfımızda tutulan <code>_pos</code> konum sözlüğü sayesinde <code>decrease_key(v, new_dist)</code> işlemi <code>O(log V)</code> sürede gerçekleştirilir ve yığın boyutu hiçbir zaman <code>V</code>'yi aşmaz.
</p>

<h3>2.2 Algoritmaların Sözde Kodları, Zaman Karmaşıklığı ve Ek Bellek Analizi</h3>

<p><strong>A. Dizi Tabanlı Dijkstra (<code>src/dijkstra_array.py</code>)</strong></p>
<pre>ALGORİTMA Dijkstra-Dizi(G, s):
  Her v ∈ V için: dist[v] ← ∞, parent[v] ← YOK, visited[v] ← YANLIŞ
  dist[s] ← 0
  i = 1 .. |V| için:
      visited[v] == YANLIŞ olanlar içinden dist[u] en küçük u düğümünü doğrusal taramayla seç
      Eğer u yok veya dist[u] == ∞ ise: döngüden çık
      visited[u] ← DOĞRU
      Her (v, w) ∈ Adj[u] için:
          Eğer visited[v] == YANLIŞ ve dist[u] + w &lt; dist[v] ise:
              dist[v] ← dist[u] + w
              parent[v] ← u
  Döndür (dist, parent)</pre>
<ul>
  <li><strong>Zaman Karmaşıklığı — <code>O(V²)</code>:</strong> Dış döngü en fazla <code>V</code> kez çalışır ve her adımda doğrusal minimum arama <code>O(V)</code> sürer (<code>O(V²)</code>). Tüm kenarlar boyunca gevşetme toplamda <code>O(E)</code> adım alır. Basit çizgelerde <code>E ≤ V²</code> olduğundan toplam zaman <code>O(V² + E) = O(V²)</code>'dir.</li>
  <li><strong>Ek Bellek — <code>O(V)</code>:</strong> <code>dist</code>, <code>parent</code> ve <code>visited</code> dizilerinin her biri <code>V</code> uzunluğundadır.</li>
</ul>

<p><strong>B. İkili Yığın Tabanlı Dijkstra (<code>src/dijkstra_heap.py</code>)</strong></p>
<pre>ALGORİTMA Dijkstra-Yığın(G, s):
  Her v ∈ V için: dist[v] ← ∞, parent[v] ← YOK, visited[v] ← YANLIŞ
  dist[s] ← 0; H ← Boş MinHeap; H.insert(s, 0)
  H boş değilken:
      (u, d_u) ← H.extract_min()
      visited[u] ← DOĞRU
      Her (v, w) ∈ Adj[u] için:
          Eğer visited[v] == YANLIŞ ve d_u + w &lt; dist[v] ise:
              dist[v] ← d_u + w
              parent[v] ← u
              Eğer v ∈ H ise: H.decrease_key(v, dist[v])
              Değilse: H.insert(v, dist[v])
  Döndür (dist, parent)</pre>
<ul>
  <li><strong>Zaman Karmaşıklığı — <code>O((V + E) log V)</code>:</strong> Her düğüm yığından en fazla 1 kez çıkarılır (<code>V</code> adet <code>extract_min</code>: <code>O(V log V)</code>). Her yönlü kenar en fazla 1 kez gevşetilir ve en çok 1 adet <code>insert</code> veya <code>decrease_key</code> tetikler (<code>O(E log V)</code>). Toplam karmaşıklık <code>O((V + E) log V)</code>'dir.</li>
  <li><strong>Ek Bellek — <code>O(V)</code>:</strong> <code>dist</code>, <code>parent</code>, <code>visited</code> ve boyutu <code>≤ V</code> olan <code>MinHeap</code> dizileri/konum haritası <code>O(V)</code> yer tutar.</li>
</ul>

<p><strong>C. Bellman-Ford Algoritması (<code>src/bellman_ford.py</code>)</strong></p>
<pre>ALGORİTMA Bellman-Ford(G, s):
  Her v ∈ V için: dist[v] ← ∞, parent[v] ← YOK
  dist[s] ← 0
  i = 1 .. |V| - 1 için:
      Her u ∈ V için (dist[u] ≠ ∞ ise):
          Her (v, w) ∈ Adj[u] için:
              Eğer dist[u] + w &lt; dist[v] ise:
                  dist[v] ← dist[u] + w; parent[v] ← u
  negatif_çevrim ← YANLIŞ
  Her u ∈ V için (dist[u] ≠ ∞ ise):
      Her (v, w) ∈ Adj[u] için:
          Eğer dist[u] + w &lt; dist[v] ise: negatif_çevrim ← DOĞRU; çık
  Döndür (dist, parent, negatif_çevrim)</pre>
<ul>
  <li><strong>Zaman Karmaşıklığı — <code>O(VE)</code>:</strong> Komşuluk listesi üzerinden tüm kenarların bir kez taranması <code>O(V + E)</code> sürer. Bu işlem <code>V - 1</code> gevşetme turu ve 1 çevrim kontrol turu boyunca tekrarlandığından toplam süre <code>O(VE)</code> olur.</li>
  <li><strong>Ek Bellek — <code>O(V)</code>:</strong> Yalnızca <code>dist</code> ve <code>parent</code> dizileri (<code>2V</code>) tutulur.</li>
</ul>

<h3>2.3 Dijkstra Algoritmasının Doğruluk Gerekçesi (Açgözlü Seçim Özelliği)</h3>
<p>
Dijkstra, ziyaret edilmemiş <code>V \\ S</code> kümesinden en küçük geçici uzaklığa sahip <code>u</code> düğümünü seçtiğinde <code>dist[u] = δ(s, u)</code> olduğunu varsayar. Tüm kenar ağırlıkları negatif olmadığında (<code>w ≥ 0</code>) bu açgözlü seçim çelişkiyle kanıtlanabilir: Eğer <code>dist[u] &gt; δ(s, u)</code> olsaydı, <code>s</code>'den <code>u</code>'ya giden en kısa <code>P</code> yolu <code>S</code> kümesini ilk kez bir <code>(x, y)</code> kenarıyla terk etmek zorunda kalırdı (<code>x ∈ S, y ∈ V \\ S</code>). <code>x</code> kesinleştirilirken <code>(x, y)</code> kenarı gevşetildiğinden <code>dist[y] ≤ δ(s, y)</code> sağlanır. Kalan yol negatif olmayan kenarlardan oluştuğundan <code>δ(s, y) ≤ δ(s, u)</code> olur. Buradan <code>dist[y] ≤ δ(s, u) &lt; dist[u]</code> sonucu çıkar; ancak bu durum <code>u</code>'nun <code>V \\ S</code> içindeki en küçük <code>dist</code> değerine sahip seçilmiş olmasıyla çelişir. Dolayısıyla her seçilen düğümün uzaklığı kalıcı olarak en kısadır.
</p>

<h3>2.4 Negatif Ağırlıklı Kenar Örneği ve Negatif Çevrim Tespiti</h3>
<div class="callout">
  <strong>4 Düğümlü Karşıt Örnek (<code>tests/test_correctness.py</code>):</strong><br>
  Kenarlar: <code>0 → 1 (4)</code>, <code>0 → 2 (5)</code>, <code>2 → 1 (-3)</code>, <code>1 → 3 (2)</code>; Kaynak: <code>0</code>.
</div>
<ul>
  <li><strong>Dijkstra Neden Yanlış Sonuç Verir?</strong> Kaynak <code>0</code> işlendikten sonra <code>dist[1] = 4</code> ve <code>dist[2] = 5</code> olur. Açgözlü kural gereği daha küçük olan <code>1</code> seçilir, kesinleşir ve <code>dist[3] = 4 + 2 = 6</code> atanır. Daha sonra <code>2</code> çıkarıldığında <code>2 → 1 (-3)</code> kenarı <code>5 - 3 = 2 &lt; 4</code> iyileştirmesini sunar; ancak <code>1</code> artık kesinleşmiş sayıldığından güncellenmez. Dijkstra <code>[0, 4, 5, 6]</code> döndürürken gerçek en kısa uzaklıklar <code>[0, 2, 5, 4]</code>'tür.</li>
  <li><strong>Bellman-Ford Neden Doğru Sonuç Verir?</strong> Hiçbir düğümü erken kesinleştirmez ve tüm kenarları <code>V - 1 = 3</code> tur boyunca tekrar gevşetir; 1. turda <code>2 → 1</code> kenarını işleyip <code>dist[1] = 2</code> ve <code>dist[3] = 4</code> değerlerine ulaşır.</li>
  <li><strong>Negatif Çevrim Tespiti:</strong> Basit bir en kısa yol en fazla <code>V - 1</code> kenardan oluşur. Dolayısıyla <code>V - 1</code> tur sonunda tüm gerçek en kısa yollar yakınsamış olmalıdır. <code>V</code>. turda hâlâ <code>dist[u] + w &lt; dist[v]</code> sağlayan bir kenar varsa, kaynaktan ulaşılabilen toplam ağırlığı negatif bir çevrim vardır. Testimizdeki <code>0→1(2), 1→2(3), 2→3(-4), 3→1(-1)</code> (çevrim toplamı <code>-2</code>) örneğinde <code>bellman_ford</code> bu çevrimi başarıyla tespit etmektedir.</li>
</ul>

<h2>3. Deneysel Bulgular ve Karşılaştırma</h2>

<h3>3.1 Otomatik Doğrulama Testleri</h3>
<p>
<code>python3 tests/test_correctness.py</code> betiğiyle koşulan <strong>7 test biriminin tamamı (0.147 sn)</strong> başarıyla geçmiştir. Testlerde 30 seyrek ve 30 yoğun olmak üzere toplam <strong>60 rastgele çizgede</strong> üç algoritmanın ürettiği uzaklık dizilerinin birbirleriyle ve <code>networkx</code> referansıyla birebir aynı olduğu doğrulanmıştır.
</p>

<h3>3.2 Seyrek ve Yoğun Çizgelerde Süre Ölçümleri ve Oran Tabloları</h3>
<h4>Seyrek Çizge (E ≈ 4V)</h4>
{sparse_table}
<div class="figure">
  <img src="{sparse_img}" alt="Seyrek Çizge Süre-V Grafiği">
  <div class="caption">Şekil 1: Seyrek çizgelerde (E ≈ 4V) çalışma süresi – düğüm sayısı (V) grafiği.</div>
</div>

<h4>Yoğun Çizge (E ≈ V²/4)</h4>
{dense_table}
<div class="figure">
  <img src="{dense_img}" alt="Yoğun Çizge Süre-V Grafiği">
  <div class="caption">Şekil 2: Yoğun çizgelerde (E ≈ V²/4) çalışma süresi – düğüm sayısı (V) grafiği.</div>
</div>

<div class="figure">
  <img src="{cmp_img}" alt="Dijkstra Dizi vs Min-Heap Karşılaştırması">
  <div class="caption">Şekil 3: Dizi tabanlı ve Min-Heap tabanlı Dijkstra sürümlerinin seyrek ve yoğun çizgelerdeki milisaniye karşılaştırması.</div>
</div>

<h3>3.3 Yoğun Çizgelerde Dizi vs. Yığın ve Bellman-Ford Tercih Koşulları</h3>
<p>
<strong>Yoğun çizgelerde dizi tabanlı Dijkstra yığın tabanlı sürümü neden yakalar veya geçer?</strong><br>
Seyrek çizgelerde <code>E = 4V</code> iken <code>O((V+E) log V)</code> ile <code>O(V²)</code> arasında çok büyük asimptotik fark vardır (deneyimizde <code>V = 10.000</code> için yığın sürümü <code>0.023s</code>, dizi sürümü <code>2.528s</code> ile <strong>~109 kat</strong> fark oluşmuştur). Buna karşın yoğun çizgelerde <code>E = Θ(V²)</code> olduğundan yığın sürümünün en kötü durum karmaşıklığı <code>O(V² log V)</code>'ye çıkarken dizi sürümü <code>O(V²)</code> olarak kalır. Ayrıca dizi sürümü kenar gevşetmesinde yalnızca <code>O(1)</code>'lik basit bir atama yapar, yığın kaydırma ve konum haritası maliyeti ödemez. Deneylerimizde de <code>V = 2.000, E = 1.000.000</code> yoğun çizgede hız farkı <strong>~1.83 kata</strong> (<code>0.095s</code> vs <code>0.173s</code>) düşmüştür. Rastgele tekdüze ağırlıklı grafiklerde ortalama durumda <code>decrease_key</code> tüm <code>E</code> kenarlar için değil yaklaşık <code>O(V ln(E/V))</code> kez tetiklendiğinden <code>T / ((V+E)log2(V))</code> oranı <code>7.2e-9</code> seviyesine inmiş ve yığın sürümü az farkla önde kalmıştır; ancak her gevşetmenin güncelleme ürettiği en kötü durum yoğun girdilerde dizi tabanlı Dijkstra yığın sürümünü geçer.
</p>
<p>
<strong>Bellman-Ford hangi durumda tercih edilmelidir?</strong><br>
Çizgede <em>negatif ağırlıklı kenarlar</em> bulunduğunda, <em>negatif ağırlıklı çevrimlerin tespit edilmesi</em> gerektiğinde (örn. finansal arbitraj veya kısıt tutarlılığı kontrolü) ve yalnızca komşu düğümlerle yerel durum paylaşan <em>dağıtık yönlendirme protokollerinde</em> Bellman-Ford tercih edilmelidir. Negatif olmayan ağırlıklı büyük çizgelerde ise Dijkstra çok daha verimlidir.
</p>

<h2>4. Uygulama: BTÜ Mimar Sinan Yerleşkesi ve Yıldırım Yol Ağı</h2>
<p>
<code>app/campus_network.py</code> dosyasında Bursa Teknik Üniversitesi (BTÜ) Mimar Sinan Yerleşkesi ve Yıldırım çevresi için <strong>22 düğüm ve 70 yönlü kenardan</strong> oluşan bir ulaşım ağı modellenmiştir (ağırlıklar saniye cinsinden seyahat süreleridir ve tek yönlü araç ringi ile eğim farklarını içerir). Hesaplanan 4 başlangıç–varış çifti üç algoritmanın tamamında aynı sonucu vermiştir:
</p>
<table>
  <thead>
    <tr><th>#</th><th>Başlangıç</th><th>Varış</th><th>En Kısa Güzergâh</th><th>Toplam Süre</th></tr>
  </thead>
  <tbody>
    <tr><td>1</td><td>Mimar Sinan Metro İstasyonu (0)</td><td>E Blok / Merkezi Lab. (11)</td><td>Metro → Güney Kapısı (240s) → Teknokent (155s) → E Blok (135s)</td><td><strong>8 dk 50 sn (530 sn)</strong></td></tr>
    <tr><td>2</td><td>KYK Erkek Öğrenci Yurdu (19)</td><td>A Blok / MDBF (7)</td><td>Yurt → Doğu Giriş (180s) → Spor Salonu (120s) → E Blok (105s) → A Blok (115s)</td><td><strong>8 dk 40 sn (520 sn)</strong></td></tr>
    <tr><td>3</td><td>BTÜ Teknokent / BUTEKOM (16)</td><td>Merkez Kütüphane (6)</td><td>Teknokent → E Blok (135s) → A Blok (115s) → Kütüphane (90s)</td><td><strong>5 dk 40 sn (340 sn)</strong></td></tr>
    <tr><td>4</td><td>Arabayatağı Metro İstasyonu (1)</td><td>Kapalı Spor Salonu (15)</td><td>Metro → Doğu Giriş (270s) → Kapalı Spor Salonu (120s)</td><td><strong>6 dk 30 sn (390 sn)</strong></td></tr>
  </tbody>
</table>

<h2>5. Sonuç</h2>
<p>
Kuramsal analiz ve 5 tekrarlı deneysel ölçümler, veri yapısı seçiminin çalışma süresini doğrudan belirlediğini göstermiştir. Ölçülen sürelerin teorik karmaşıklık fonksiyonlarına oranları (<code>T/V² ≈ 2.3–4.3×10⁻⁸</code>, <code>T/((V+E)log₂V) ≈ 7.2×10⁻⁹–4.2×10⁻⁸</code>, <code>T/(VE) ≈ 2.7–5.0×10⁻⁸</code>) algoritmaların beklenen asimptotik davranışını doğrulamıştır. Seyrek ağlarda min-heap tabanlı Dijkstra açık ara en hızlı seçenekken, yoğun ağlarda dizi tabanlı Dijkstra farkı kapatmakta; negatif ağırlıklı çizgelerde ise Bellman-Ford zorunlu çözüm olarak öne çıkmaktadır.
</p>

<h2>6. Kaynakça ve Akademik Dürüstlük Beyanı</h2>
<ul>
  <li>Cormen, T. H., Leiserson, C. E., Rivest, R. L., &amp; Stein, C. (2022). <em>Introduction to Algorithms</em> (4th ed.). MIT Press.</li>
  <li>Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. <em>Numerische Mathematik</em>, 1(1), 269–271.</li>
  <li>Bellman, R. (1958). On a routing problem. <em>Quarterly of Applied Mathematics</em>, 16(1), 87–90.</li>
  <li>Ford, L. R. (1956). <em>Network Flow Theory</em>. RAND Corporation Paper P-923.</li>
</ul>
<p>
<strong>Yapay Zekâ Kullanım Açıklaması (Madde 7):</strong> Kod iskeletinin düzenlenmesi, deney/grafik otomasyonu ve rapor biçimlendirmesinde üretken yapay zekâ asistanından destek alınmıştır; tüm kaynak kodlar, deneysel çıktılar ve kuramsal analizler tarafımdan gözden geçirilerek doğrulanmıştır.
</p>

</body>
</html>
"""


def main() -> None:
    os.makedirs(REPORT_DIR, exist_ok=True)
    html_path = os.path.join(REPORT_DIR, "Odev_Raporu.html")
    pdf_path = os.path.join(REPORT_DIR, "Odev_Raporu.pdf")

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(build_html())
    print(f"HTML rapor oluşturuldu: {html_path}")

    chrome_bin = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if os.path.exists(chrome_bin):
        cmd = [
            chrome_bin,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--user-data-dir=/tmp/chrome-headless",
            f"--print-to-pdf={pdf_path}",
            "--no-pdf-header-footer",
            f"file://{html_path}",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0 and os.path.exists(pdf_path):
            print(f"PDF rapor oluşturuldu: {pdf_path}")
        else:
            print("Chrome PDF dönüşümü başarısız:", res.stderr, file=sys.stderr)
            sys.exit(1)
    else:
        print("Google Chrome bulunamadı; yalnızca HTML/Markdown üretildi.")


if __name__ == "__main__":
    main()
