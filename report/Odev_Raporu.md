<div align="center">

# BURSA TEKNİK ÜNİVERSİTESİ
### Mühendislik ve Doğa Bilimleri Fakültesi — Bilgisayar Mühendisliği Bölümü
**2026–2027 Eğitim-Öğretim Yılı**

---

# ALGORİTMA ANALİZİ DERSİ PROJE RAPORU

### Konu 3: Ağırlıklı Yönlü Çizgelerde Tek Kaynaklı En Kısa Yol Algoritmalarının Kuramsal ve Deneysel Analizi

**Hazırlayan:** Imer Imeri  
**Öğrenci No:** 22360859402  
**Çalışma Türü:** Bireysel  
**Tarih:** Aralık 2026  

</div>

---

## İçindekiler

1. [Giriş](#1-giriş)
2. [Yöntem ve Kuramsal Analiz](#2-yöntem-ve-kuramsal-analiz)
   - [2.1 Çizge Temsili ve Veri Yapılarının Etkisi](#21-çizge-temsili-ve-veri-yapılarının-etkisi)
   - [2.2 Algoritmaların Sözde Kodları, Zaman Karmaşıklığı ve Bellek Analizi](#22-algoritmaların-sözde-kodları-zaman-karmaşıklığı-ve-bellek-analizi)
   - [2.3 Dijkstra Algoritmasının Doğruluk Gerekçesi (Açgözlü Seçim Özelliği)](#23-dijkstra-algoritmasının-doğruluk-gerekçesi-açgözlü-seçim-özelliği)
   - [2.4 Negatif Ağırlıklı Kenar Örneği ve Negatif Çevrim Tespiti](#24-negatif-ağırlıklı-kenar-örneği-ve-negatif-çevrim-tespiti)
3. [Deneysel Bulgular ve Karşılaştırma](#3-deneysel-bulgular-ve-karşılaştırma)
   - [3.1 Otomatik Doğrulama Testleri](#31-otomatik-doğrulama-testleri)
   - [3.2 Seyrek ve Yoğun Çizgelerde Süre Ölçümleri ve Oran Tabloları](#32-seyrek-ve-yoğun-çizgelerde-süre-ölçümleri-ve-oran-tabloları)
   - [3.3 Yoğun Çizgelerde Dizi vs. Yığın ve Bellman-Ford Tercih Koşulları](#33-yoğun-çizgelerde-dizi-vs-yığın-ve-bellman-ford-tercih-koşulları)
4. [Uygulama: BTÜ Mimar Sinan Yerleşkesi ve Yıldırım Yol Ağı](#4-uygulama-btü-mimar-sinan-yerleşkesi-ve-yıldırım-yol-ağı)
5. [Sonuç](#5-sonuç)
6. [Kaynakça ve Yapay Zekâ Kullanım Beyanı](#6-kaynakça-ve-yapay-zekâ-kullanım-beyanı)

---

## 1. Giriş

Ağırlıklı yönlü bir $G = (V, E)$ çizgesinde belirli bir kaynak düğümden ($s \in V$) diğer tüm düğümlere olan en kısa yolların bulunması (Single-Source Shortest Path — SSSP), ulaşım ağlarından bilgisayar ağlarında paket yönlendirmeye kadar pek çok mühendislik probleminin temelini oluşturur. Bu çalışmanın temel amacı, aynı algoritmik fikrin farklı veri yapılarıyla gerçeklenmesinin çalışma süresine etkisini kuramsal ve deneysel olarak incelemektir.

Bu kapsamda üç yöntem ele alınmıştır:
1. **Dizi Tabanlı Dijkstra ($O(V^2)$):** En küçük geçici uzaklığa sahip düğümü doğrusal tarama ile seçen sürüm.
2. **İkili Yığın (Min-Heap) Tabanlı Dijkstra ($O((V+E)\log V)$):** Python'ın hazır `heapq` veya `PriorityQueue` modülleri kullanılmadan sıfırdan yazılmış ikili yığın yapısı ile hızlandırılmış sürüm.
3. **Bellman-Ford ($O(VE)$):** Tüm kenarları $V-1$ tur boyunca gevşeten ve negatif ağırlıklı kenarlar ile negatif çevrimleri ele alabilen algoritma.

Projedeki tüm kaynak kodlar Python 3.14 ile yazılmış; çizge yapısı komşuluk listesi olarak sıfırdan modellenmiş (`src/graph.py`), ikili yığın sıfırdan kodlanmış (`src/min_heap.py`) ve kapsam dışı bırakılan Floyd-Warshall, A* ve Fibonacci yığını algoritmalarına yer verilmemiştir. Hazır çizge kütüphanesi (`networkx`) yalnızca `tests/test_correctness.py` içindeki sonuç doğrulamasında referans (oracle) olarak kullanılmıştır.

---

## 2. Yöntem ve Kuramsal Analiz

### 2.1 Çizge Temsili ve Veri Yapılarının Etkisi

Çizgenin bellekte temsil biçimi, algoritmaların hem zaman hem de alan karmaşıklığını doğrudan belirler:

| Özellik | Komşuluk Listesi (Adjacency List) | Komşuluk Matrisi (Adjacency Matrix) |
| :--- | :--- | :--- |
| **Bellek Gereksinimi** | $O(V + E)$ | $O(V^2)$ |
| **$u$'nun tüm komşularını gezme** | $O(\text{outdeg}(u))$ | $O(V)$ |
| **$(u, v)$ kenarı var mı kontrolü** | $O(\text{outdeg}(u))$ | $O(1)$ |
| **Seyrek çizgelerde ($E \approx 4V$) verim** | Yüksek (bellek ve tarama doğrusal) | Düşük ($V^2$ boş hücre taranır) |
| **Dijkstra + Yığın Karmaşıklığı** | $O((V + E)\log V)$ | $O(V^2 + E \log V)$ (komşu taraması $V^2$ olur) |

- **Komşuluk Listesi Seçiminin Gerekçesi:** Seyrek çizgelerde ($V = 10\,000, E = 40\,000$) komşuluk matrisi $10^8$ hücrelik bellek ve her düğüm çıkarımında $10\,000$ hücrelik tarama gerektirir; bu durum min-heap'in sağladığı $O((V+E)\log V)$ avantajını ortadan kaldırıp karmaşıklığı yeniden $O(V^2)$'ye çeker. Komşuluk listesi ile tüm komşu taramalarının toplam maliyeti $\sum_{u \in V} \text{outdeg}(u) = E$ ile sınırlıdır.
- **İkili Yığın (`MinHeap`) Tasarımı:** `src/min_heap.py` içinde üç paralel yapı tutulmuştur: öncelik değerleri dizisi (`_keys`), düğüm dizisi (`_items`) ve her düğümün yığın içindeki güncel indeksini $O(1)$ sürede veren konum sözlüğü (`_pos`). Böylece `decrease_key(v, new_dist)` işlemi yığını doğrusal aramadan $O(\log V)$ sürede tamamlanır ve yığın boyutu hiçbir zaman $V$'yi aşmaz.

---

### 2.2 Algoritmaların Sözde Kodları, Zaman Karmaşıklığı ve Bellek Analizi

#### A. Dizi Tabanlı Dijkstra

```text
ALGORİTMA Dijkstra-Dizi(G, s)
1.  Her v ∈ V için: dist[v] ← ∞, parent[v] ← YOK, visited[v] ← YANLIŞ
2.  dist[s] ← 0
3.  i = 1 .. |V| için tekrarla:
4.      visited[v] == YANLIŞ olanlar arasından dist[u] en küçük u düğümünü doğrusal taramayla bul
5.      Eğer u bulunamazsa veya dist[u] == ∞ ise: döngüyü sonlandır
6.      visited[u] ← DOĞRU
7.      Her (v, w) ∈ Adj[u] için:
8.          Eğer visited[v] == YANLIŞ ve dist[u] + w < dist[v] ise:
9.              dist[v] ← dist[u] + w
10.             parent[v] ← u
11. Döndür (dist, parent)
```

- **Zaman Karmaşıklığı ($O(V^2)$):** Dış döngü en fazla $V$ kez çalışır. Her adımda en küçük uzaklıklı ziyaret edilmemiş düğümü bulmak için $V$ elemanlı `dist` ve `visited` dizileri taranır: $V \times O(V) = O(V^2)$. Kenar gevşetme adımları tüm algoritma boyunca her kenar için en fazla bir kez çalışır: $\sum_{u \in V} \text{outdeg}(u) = O(E)$. Basit yönlü çizgelerde $E \le V(V-1)$ olduğundan toplam karmaşıklık $O(V^2 + E) = O(V^2)$'dir.
- **Ek Bellek Gereksinimi ($O(V)$):** Çizgenin kendisi dışında `dist`, `parent` ve `visited` dizilerinin her biri $V$ uzunluğunda olduğundan $3V = O(V)$ ek bellek kullanılır.

#### B. İkili Yığın (Min-Heap) Tabanlı Dijkstra

```text
ALGORİTMA Dijkstra-Yığın(G, s)
1.  Her v ∈ V için: dist[v] ← ∞, parent[v] ← YOK, visited[v] ← YANLIŞ
2.  dist[s] ← 0
3.  H ← Boş MinHeap
4.  H.insert(s, 0)
5.  H boş olmadığı sürece:
6.      (u, d_u) ← H.extract_min()
7.      visited[u] ← DOĞRU
8.      Her (v, w) ∈ Adj[u] için:
9.          Eğer visited[v] == YANLIŞ ve d_u + w < dist[v] ise:
10.             dist[v] ← d_u + w
11.             parent[v] ← u
12.             Eğer v ∈ H ise:
13.                 H.decrease_key(v, dist[v])
14.             Değilse:
15.                 H.insert(v, dist[v])
16. Döndür (dist, parent)
```

- **Zaman Karmaşıklığı ($O((V+E)\log V)$):** Her düğüm yığına en fazla bir kez girer ve bir kez çıkarılır; dolayısıyla en fazla $V$ adet `extract_min` işlemi yapılır ve her biri $O(\log V)$ sürer: $O(V \log V)$. Her yönlü kenar $(u, v)$ yalnızca $u$ çıkarıldığında bir kez incelenir; gevşetme gerçekleştiğinde yapılan `insert` veya `decrease_key` işleminin maliyeti $O(\log V)$ olduğundan kenar kaynaklı toplam maliyet en çok $O(E \log V)$'dir. Toplam zaman karmaşıklığı $O((V + E)\log V)$ olur.
- **Ek Bellek Gereksinimi ($O(V)$):** `dist`, `parent`, `visited` dizileri $O(V)$ yer kaplar. Yığında `decrease_key` desteği sayesinde aynı düğümün kopyaları birikmez; `_keys`, `_items` ve `_pos` yapılarının boyutu en fazla $V$ olur. Dolayısıyla toplam ek bellek $O(V)$'dir.

#### C. Bellman-Ford Algoritması

```text
ALGORİTMA Bellman-Ford(G, s)
1.  Her v ∈ V için: dist[v] ← ∞, parent[v] ← YOK
2.  dist[s] ← 0
3.  i = 1 .. |V| - 1 için tekrarla:
4.      Her u ∈ V için:
5.          Eğer dist[u] == ∞ ise: devam et
6.          Her (v, w) ∈ Adj[u] için:
7.              Eğer dist[u] + w < dist[v] ise:
8.                  dist[v] ← dist[u] + w
9.                  parent[v] ← u
10. negatif_çevrim ← YANLIŞ
11. Her u ∈ V için:
12.     Eğer dist[u] == ∞ ise: devam et
13.     Her (v, w) ∈ Adj[u] için:
14.         Eğer dist[u] + w < dist[v] ise:
15.             negatif_çevrim ← DOĞRU; döngüden çık
16. Döndür (dist, parent, negatif_çevrim)
```

- **Zaman Karmaşıklığı ($O(VE)$):** İlklendirme $O(V)$ sürer. Ana döngü $V - 1$ tur boyunca komşuluk listesindeki tüm $V$ düğümü ve toplam $E$ kenarı dolaşır; bir turun maliyeti $O(V + E)$'dir. Bağlantılı/erişilebilir bileşenlerde $(V-1) \cdot O(V + E) = O(VE)$ (negatif çevrim kontrolü olan $V$. tur da $O(V + E)$ ekler). Dolayısıyla toplam karmaşıklık $O(VE)$'dir.
- **Ek Bellek Gereksinimi ($O(V)$):** Yalnızca `dist` ve `parent` dizileri tutulduğundan ek bellek $2V = O(V)$'dir.

---

### 2.3 Dijkstra Algoritmasının Doğruluk Gerekçesi (Açgözlü Seçim Özelliği)

Dijkstra algoritması her adımda ziyaret edilmemiş düğümler kümesi $V \setminus S$ içerisinden en küçük geçici uzaklığa (`dist[u]`) sahip $u$ düğümünü seçer ve $u$'yu kesinleşmiş düğümler kümesi $S$'ye ekler (**açgözlü seçim**). Bu seçimin doğruluğu, **tüm kenar ağırlıklarının negatif olmaması ($w(x,y) \ge 0$)** varsayımına dayanır:

- Başlangıçta $S = \emptyset$ ve $dist[s] = 0 = \delta(s, s)$ olduğundan değişmezlik (invariant) sağlanır.
- Tümevarım adımı olarak, $S$'deki her düğüm için $dist[x] = \delta(s, x)$ olduğunu varsayalım ve $u \in V \setminus S$ düğümünün $dist[u]$ en küçük olduğu için seçildiği ilk anda $dist[u] > \delta(s, u)$ olduğunu kabul edelim (çelişkiyle kanıt).
- $s$'den $u$'ya giden gerçek bir en kısa $P$ yolu bulunmalıdır. $s \in S$ ve $u \notin S$ olduğundan, $P$ yolu boyunca $S$'den ilk kez çıkan bir $(x, y)$ kenarı ($x \in S, y \in V \setminus S$) mutlaka vardır.
- $x \in S$ daha önce kesinleştirildiğinde $(x, y)$ kenarı gevşetilmiştir; dolayısıyla $dist[y] \le dist[x] + w(x, y) = \delta(s, x) + w(x, y) = \delta(s, y)$ sağlanır.
- $P$ yolunun $y$'den $u$'ya kalan alt yolundaki tüm kenarların ağırlığı $\ge 0$ olduğu için $\delta(s, y) \le \delta(s, u)$ olmak zorundadır.
- Bu eşitsizlikler birleştirildiğinde $dist[y] \le \delta(s, y) \le \delta(s, u) < dist[u]$ elde edilir. Ancak algoritma $u$'yu $V \setminus S$ içindeki en küçük `dist` değerine sahip düğüm olarak seçtiği için $dist[u] \le dist[y]$ olmalıdır. Bu bir **çelişkidir**.
- Dolayısıyla $u$ seçildiği anda $dist[u] = \delta(s, u)$ kesin olarak doğrudur ve bir daha güncellenmesine gerek yoktur.

---

### 2.4 Negatif Ağırlıklı Kenar Örneği ve Negatif Çevrim Tespiti

#### Dijkstra'nın Yanıldığı ve Bellman-Ford'un Doğru Çalıştığı 4 Düğümlü Örnek

`tests/test_correctness.py` içindeki `test_negative_weight_counterexample_at_most_5_nodes` testinde tanımlanan 4 düğümlü ($V = \{0, 1, 2, 3\}$) yönlü çizge:

- Kenarlar: `0 → 1 (4)`, `0 → 2 (5)`, `2 → 1 (-3)`, `1 → 3 (2)` (Kaynak: `0`).

**Dijkstra İzlemesi (Yanlış Sonuç):**
1. Başlangıç: `dist = [0, ∞, ∞, ∞]`. `0` çıkarılır: `dist[1] = 4`, `dist[2] = 5`.
2. Açgözlü seçim: Ziyaret edilmemişler arasından en küçük `dist[1] = 4` olduğundan düğüm **`1` seçilir ve kesinleşmiş (`visited[1] = True`) sayılır**. Ardından `1 → 3` gevşetilir: `dist[3] = 4 + 2 = 6`.
3. Sonraki adım: Düğüm `2` (`dist[2] = 5`) çıkarılır. `2 → 1 (-3)` kenarı incelendiğinde `5 + (-3) = 2 < 4` olmasına rağmen `1` daha önce kesinleşmiş kabul edildiğinden (`visited[1] == True`) güncellenmez; güncellense dahi `3` düğümü çoktan `6` değeriyle kesinleştirilmiş olurdu.
4. **Dijkstra Çıktısı:** `dist = [0, 4, 5, 6]` (**YANLIŞ** — gerçek en kısa yol `0 → 2 → 1` maliyeti `2`, `0 → 2 → 1 → 3` maliyeti `4`'tür).

**Bellman-Ford İzlemesi (Doğru Sonuç):**
Bellman-Ford hiçbir düğümü erken kesinleştirmez ve tüm kenarları $V - 1 = 3$ tur boyunca tekrar gevşetir:
1. **1. Tur:** `0 → 1` ile `dist[1] = 4`; `0 → 2` ile `dist[2] = 5`; `2 → 1` ile `dist[1] = min(4, 5 - 3) = 2`; `1 → 3` ile `dist[3] = min(∞, 2 + 2) = 4`.
2. **2. ve 3. Turlar:** Tüm kenarlarda `dist[u] + w >= dist[v]` olduğundan değerler değişmez (`[0, 2, 5, 4]`).
3. **4. Tur (Negatif Çevrim Kontrolü):** Hiçbir kenar daha fazla gevşetilemez $\implies$ `has_negative_cycle = False`.

#### Negatif Çevrimin Tespit Edilmesi

Basit bir en kısa yol en fazla $|V| - 1$ kenar içerebilir. Dolayısıyla $|V| - 1$ turun sonunda kaynaktan ulaşılabilen tüm en kısa yollar yakınsamış olmalıdır. Eğer $|V|$. turda hâlâ `dist[u] + w(u, v) < dist[v]` koşulunu sağlayan bir kenar bulunuyorsa, bu kenar kaynaktan erişilebilen ve toplam ağırlığı negatif olan bir çevrime bağlıdır (aksi takdirde en fazla $|V|-1$ kenarlı bir yol üzerinden daha kısa uzaklık kalmamış olurdu). `tests/test_correctness.py` içindeki 4 düğümlü çevrim örneğinde (`0→1: 2`, `1→2: 3`, `2→3: -4`, `3→1: -1`, çevrim toplamı `-2`) 4. turda gevşeme devam ettiği için `bellman_ford` `has_negative_cycle = True` döndürür.

---

## 3. Deneysel Bulgular ve Karşılaştırma

### 3.1 Otomatik Doğrulama Testleri

`python3 tests/test_correctness.py` çalıştırmasında toplam **7 test birimi `0.147s` içinde hatasız geçmiştir**:
- `MinHeap` birim testleri (`insert`, `extract_min`, `decrease_key`, boş yığın istisnaları).
- **60 rastgele çizge** (30 seyrek + 30 yoğun; $V \in \{10, 20, 35, 50, 75, 100\}$, bağlantılı ve bağlantısız durumlar dahil) üzerinde `dijkstra_array`, `dijkstra_heap` ve `bellman_ford` çıktılarının birbirleriyle ve `networkx.single_source_dijkstra_path_length` referansıyla birebir eşleşmesi; ayrıca `reconstruct_path` ile oluşturulan yolların kenar ağırlığı toplamının `dist[v]` değerine eşitliği doğrulanmıştır.
- Tek düğüm, sıfır ağırlıklı kenarlar, ulaşılamayan düğümler ($\infty$), 4 düğümlü negatif kenar yanılgısı ve 4 düğümlü negatif çevrim tespiti doğrulanmıştır.

---

### 3.2 Seyrek ve Yoğun Çizgelerde Süre Ölçümleri ve Oran Tabloları

Ölçümler `experiments/benchmark.py` betiğiyle her `(algoritma, girdi türü, V)` üçlüsü için **5 farklı rastgele çizgede tekrarlanarak** `time.perf_counter()` ile alınmıştır. Çizge üretme süresi ölçümlere dahil edilmemiştir.

#### Seyrek Çizge ($E \approx 4V$) Sonuçları ve Oran Tablosu

| Algoritma | V | E | Ort. Süre (s) | Std Sapma (s) | Teorik $f(V,E)$ | $f(V,E)$ Değeri | Oran $T / f(V,E)$ | Oran (ns / işlem) |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: |
| Dijkstra (Dizi) | 100 | 400 | 0.000262 | 0.000006 | `V^2` | 10,000 | 2.617e-08 | 26.17 |
| Dijkstra (Min-Heap) | 100 | 400 | 0.000138 | 0.000016 | `(V+E)log2(V)` | 3,322 | 4.151e-08 | 41.51 |
| Bellman-Ford | 100 | 400 | 0.001487 | 0.000038 | `V*E` | 40,000 | 3.718e-08 | 37.18 |
| Dijkstra (Dizi) | 500 | 2000 | 0.005830 | 0.000051 | `V^2` | 250,000 | 2.332e-08 | 23.32 |
| Dijkstra (Min-Heap) | 500 | 2000 | 0.000873 | 0.000048 | `(V+E)log2(V)` | 22,414 | 3.896e-08 | 38.96 |
| Bellman-Ford | 500 | 2000 | 0.045301 | 0.000846 | `V*E` | 1,000,000 | 4.530e-08 | 45.30 |
| Dijkstra (Dizi) | 1000 | 4000 | 0.023999 | 0.000079 | `V^2` | 1,000,000 | 2.400e-08 | 24.00 |
| Dijkstra (Min-Heap) | 1000 | 4000 | 0.001779 | 0.000042 | `(V+E)log2(V)` | 49,829 | 3.570e-08 | 35.70 |
| Bellman-Ford | 1000 | 4000 | 0.178738 | 0.004927 | `V*E` | 4,000,000 | 4.468e-08 | 44.68 |
| Dijkstra (Dizi) | 2000 | 8000 | 0.097516 | 0.000382 | `V^2` | 4,000,000 | 2.438e-08 | 24.38 |
| Dijkstra (Min-Heap) | 2000 | 8000 | 0.003938 | 0.000239 | `(V+E)log2(V)` | 109,658 | 3.591e-08 | 35.91 |
| Bellman-Ford | 2000 | 8000 | 0.716678 | 0.011292 | `V*E` | 16,000,000 | 4.479e-08 | 44.79 |
| Dijkstra (Dizi) | 5000 | 20000 | 0.622599 | 0.007180 | `V^2` | 25,000,000 | 2.490e-08 | 24.90 |
| Dijkstra (Min-Heap) | 5000 | 20000 | 0.010774 | 0.000373 | `(V+E)log2(V)` | 307,193 | 3.507e-08 | 35.07 |
| Bellman-Ford | 5000 | 20000 | 4.685340 | 0.226692 | `V*E` | 100,000,000 | 4.685e-08 | 46.85 |
| Dijkstra (Dizi) | 10000 | 40000 | 2.528210 | 0.018708 | `V^2` | 100,000,000 | 2.528e-08 | 25.28 |
| Dijkstra (Min-Heap) | 10000 | 40000 | 0.023235 | 0.000454 | `(V+E)log2(V)` | 664,386 | 3.497e-08 | 34.97 |

![Seyrek Çizge Süre-V Grafiği](../results/sparse_runtime.png)

#### Yoğun Çizge ($E \approx V^2 / 4$) Sonuçları ve Oran Tablosu

| Algoritma | V | E | Ort. Süre (s) | Std Sapma (s) | Teorik $f(V,E)$ | $f(V,E)$ Değeri | Oran $T / f(V,E)$ | Oran (ns / işlem) |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: |
| Dijkstra (Dizi) | 100 | 2500 | 0.000315 | 0.000033 | `V^2` | 10,000 | 3.154e-08 | 31.54 |
| Dijkstra (Min-Heap) | 100 | 2500 | 0.000241 | 0.000014 | `(V+E)log2(V)` | 17,274 | 1.394e-08 | 13.94 |
| Bellman-Ford | 100 | 2500 | 0.006732 | 0.000073 | `V*E` | 250,000 | 2.693e-08 | 26.93 |
| Dijkstra (Dizi) | 500 | 62500 | 0.007923 | 0.000123 | `V^2` | 250,000 | 3.169e-08 | 31.69 |
| Dijkstra (Min-Heap) | 500 | 62500 | 0.004174 | 0.000328 | `(V+E)log2(V)` | 564,844 | 7.389e-09 | 7.39 |
| Bellman-Ford | 500 | 62500 | 1.047675 | 0.016586 | `V*E` | 31,250,000 | 3.353e-08 | 33.53 |
| Dijkstra (Dizi) | 1000 | 250000 | 0.036234 | 0.000201 | `V^2` | 1,000,000 | 3.623e-08 | 36.23 |
| Dijkstra (Min-Heap) | 1000 | 250000 | 0.018002 | 0.000774 | `(V+E)log2(V)` | 2,501,412 | 7.197e-09 | 7.20 |
| Bellman-Ford | 1000 | 250000 | 12.582407 | 0.685893 | `V*E` | 250,000,000 | 5.033e-08 | 50.33 |
| Dijkstra (Dizi) | 2000 | 1000000 | 0.173206 | 0.000467 | `V^2` | 4,000,000 | 4.330e-08 | 43.30 |
| Dijkstra (Min-Heap) | 2000 | 1000000 | 0.094823 | 0.000486 | `(V+E)log2(V)` | 10,987,716 | 8.630e-09 | 8.63 |

![Yoğun Çizge Süre-V Grafiği](../results/dense_runtime.png)

![Dizi ve Min-Heap Dijkstra Karşılaştırması](../results/dijkstra_comparison.png)

---

### 3.3 Yoğun Çizgelerde Dizi vs. Yığın ve Bellman-Ford Tercih Koşulları

1. **Yoğun Çizgelerde Dizi Tabanlı Dijkstra Yığın Tabanlı Sürümü Neden Yakalıyor veya Geçiyor?**
   - **Asimptotik Büyüme Farkı:** Yoğun çizgelerde $E = \Theta(V^2)$ olduğundan dizi tabanlı Dijkstra $O(V^2 + E) = O(V^2)$ kalırken, ikili yığın tabanlı Dijkstra en kötü durumda $O((V + E)\log V) = O(V^2 \log V)$ zaman alır. Yani her gevşetmenin `decrease_key` tetiklediği en kötü durumda dizi sürümü $\log V$ çarpanı kadar daha hızlıdır.
   - **Sabit Çarpan ve Önbellek Etkisi:** Dizi taraması ardışık bellek erişimiyle çok düşük sabit çarpanla çalışır ve kenar gevşetmesinde yalnızca $O(1)$'lik dizi ataması yapar. İkili yığında ise her `decrease_key` çağrısı ağaç yukarı taşıma (`_sift_up`), konum sözlüğü güncellemesi ve karşılaştırmalar içerir.
   - **Deneysel Gözlem:** Seyrek çizgelerde ($V = 10\,000$) yığın sürümü dizi sürümünden **~109 kat** hızlıyken (`0.023s` vs `2.528s`), yoğun çizgelerde ($V = 2\,000, E = 1\,000\,000$) aradaki fark **~1.83 kata** (`0.095s` vs `0.173s`) daralmıştır. Rastgele tekdüze ağırlıklı (`[1, 100]`) yoğun çizgelerde `decrease_key` ortalama durumda $E$ kez değil yalnızca $O(V \ln(E/V))$ kez tetiklendiğinden `T / ((V+E)log2(V))` oranı `3.5e-8`'den `7.2e-9`'a düşmüş ve yığın sürümü az farkla önde kalmıştır; ancak kenarların art arda iyileştirme yarattığı en kötü durum yoğun çizgelerde dizi sürümü yığın sürümünü geçer.

2. **Bellman-Ford Hangi Durumda Tercih Edilmelidir?**
   - Çizgede **negatif ağırlıklı kenarlar** bulunduğunda (Dijkstra açgözlü seçim varsayımı bozulduğu için hatalı sonuç üretir).
   - Çizgede **negatif ağırlıklı çevrimlerin tespit edilmesi** gerektiğinde (ör. döviz arbitraj tespiti veya tutarsızlık analizi).
   - Ağ düğümlerinin yalnızca komşularıyla yerel bilgi alışverişi yaptığı **dağıtık yönlendirme protokollerinde** (örn. Distance-Vector / RIP).
   - Yalnızca en fazla $k$ aktarmalı (hop-bounded) en kısa yolların arandığı durumlarda.

---

## 4. Uygulama: BTÜ Mimar Sinan Yerleşkesi ve Yıldırım Yol Ağı

`app/campus_network.py` dosyasında Bursa Teknik Üniversitesi (BTÜ) Mimar Sinan Yerleşkesi ve Yıldırım çevresindeki ana ulaşım noktaları (Mimar Sinan ve Arabayatağı Metro istasyonları, kampüs giriş kapıları, Rektörlük, Kütüphane, A–F blokları, Yemekhane, Spor Salonu, BTÜ Teknokent/BUTEKOM, KYK yurtları, ring durakları) **22 düğüm ve 70 yönlü kenar** ile modellenmiştir. Ağırlıklar yürüyüş/ring/bağlantı sürelerini **saniye cinsinden negatif olmayan tamsayılar** olarak temsil eder ve tek yönlü araç ringleri ile eğim farklarını yansıtır.

Hesaplanan 4 başlangıç–varış rotası (üç algoritmanın tamamında aynı sonuçlar doğrulanmıştır):

1. **Mimar Sinan Metro İstasyonu (0) $\to$ E Blok / Merkezi Laboratuvarlar (11):**
   - **Toplam Süre:** `8 dk 50 sn (530 sn)`
   - **Güzergâh:** `Mimar Sinan Metro İstasyonu` $\xrightarrow{240\,\text{sn}}$ `Güney Kapısı (Ankara Yolu)` $\xrightarrow{155\,\text{sn}}$ `BTÜ Teknokent / BUTEKOM` $\xrightarrow{135\,\text{sn}}$ `E Blok (Merkezi Laboratuvarlar)`

2. **KYK Erkek Öğrenci Yurdu / Yıldırım (19) $\to$ A Blok / MDBF (7):**
   - **Toplam Süre:** `8 dk 40 sn (520 sn)`
   - **Güzergâh:** `KYK Erkek Öğrenci Yurdu` $\xrightarrow{180\,\text{sn}}$ `Doğu Giriş Kapısı (Eğitim Cd.)` $\xrightarrow{120\,\text{sn}}$ `Kapalı Spor Salonu` $\xrightarrow{105\,\text{sn}}$ `E Blok (Merkezi Laboratuvarlar)` $\xrightarrow{115\,\text{sn}}$ `A Blok (MDBF - Bilgisayar / Elektrik)`

3. **BTÜ Teknokent / BUTEKOM (16) $\to$ Merkez Kütüphane (6):**
   - **Toplam Süre:** `5 dk 40 sn (340 sn)`
   - **Güzergâh:** `BTÜ Teknokent / BUTEKOM` $\xrightarrow{135\,\text{sn}}$ `E Blok (Merkezi Laboratuvarlar)` $\xrightarrow{115\,\text{sn}}$ `A Blok (MDBF - Bilgisayar / Elektrik)` $\xrightarrow{90\,\text{sn}}$ `Merkez Kütüphane`

4. **Arabayatağı Metro İstasyonu (1) $\to$ Kapalı Spor Salonu (15):**
   - **Toplam Süre:** `6 dk 30 sn (390 sn)`
   - **Güzergâh:** `Arabayatağı Metro İstasyonu` $\xrightarrow{270\,\text{sn}}$ `Doğu Giriş Kapısı (Eğitim Cd.)` $\xrightarrow{120\,\text{sn}}$ `Kapalı Spor Salonu`

---

## 5. Sonuç

Bu çalışmada veri yapısı seçiminin en kısa yol algoritmalarının performansı üzerindeki belirleyici rolü kuramsal ve deneysel olarak ortaya konmuştur. Komşuluk listesi ve sıfırdan yazılmış ikili yığın kullanan Dijkstra algoritması, seyrek çizgelerde ($E \approx 4V$) dizi tabanlı sürüme kıyasla iki mertebeden fazla hız kazancı sağlarken ($V = 10\,000$'de ~109x), yoğun çizgelerde ($E \approx V^2 / 4$) $E \log V$ teriminin $V^2$'yi aşmasıyla dizi tabanlı sürüm aradaki farkı kapatmaktadır (~1.83x). Bellman-Ford ise negatif olmayan ağırlıklı büyük çizgelerde $O(VE)$ maliyetiyle yavaş kalsa da negatif kenar ağırlığı içeren durumlarda doğruluğu garanti etmesi ve negatif çevrimleri tespit edebilmesi nedeniyle vazgeçilmezdir.

---

## 6. Kaynakça ve Yapay Zekâ Kullanım Beyanı

### Kaynakça
1. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to Algorithms* (4th ed.). MIT Press.
2. Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. *Numerische Mathematik*, 1(1), 269–271.
3. Bellman, R. (1958). On a routing problem. *Quarterly of Applied Mathematics*, 16(1), 87–90.
4. Ford, L. R. (1956). *Network Flow Theory*. RAND Corporation Paper P-923.

### Akademik Dürüstlük ve Yapay Zekâ Kullanım Beyanı
Ödev yönergesinin 7. maddesi uyarınca: Bu projede üretken yapay zekâ aracı (kodlama asistanı), modüler proje yapısının oluşturulması, test/deney betiklerinin düzenlenmesi ve raporun biçimlendirilmesinde yardımcı araç olarak kullanılmıştır. Tüm kaynak kodlar, deney sonuçları ve kuramsal analizler tarafımdan gözden geçirilerek doğrulanmıştır.
