# Tek Kaynaklı En Kısa Yol Algoritmaları — Kuramsal ve Deneysel Analiz

Bursa Teknik Üniversitesi Bilgisayar Mühendisliği **Algoritma Analizi** dersi kapsamında hazırlanan bu proje, ağırlıklı yönlü çizgelerde tek kaynaklı en kısa yol problemini çözen üç algoritmayı (Dizi Tabanlı Dijkstra, İkili Yığın Tabanlı Dijkstra ve Bellman-Ford) sıfırdan Python ile gerçekler ve seyrek/yoğun çizgeler üzerinde karşılaştırır.

## Klasör ve Dosya Yapısı

- `src/graph.py`: Komşuluk listesi tabanlı `DirectedGraph` sınıfı, `reconstruct_path` ve rastgele seyrek ($E \approx 4V$) / yoğun ($E \approx V^2/4$) çizge üreteci.
- `src/min_heap.py`: Hazır kuyruk kütüphanesi kullanılmadan sıfırdan yazılmış `MinHeap` (`insert`, `extract_min`, `decrease_key`).
- `src/dijkstra_array.py`: Dizi tabanlı Dijkstra algoritması ($O(V^2)$).
- `src/dijkstra_heap.py`: `MinHeap` kullanan Dijkstra algoritması ($O((V+E)\log V)$).
- `src/bellman_ford.py`: Negatif çevrim tespitli Bellman-Ford algoritması ($O(VE)$).
- `tests/test_correctness.py`: 60 rastgele çizge (NetworkX doğrulamalı) ve $\le 5$ düğümlü negatif ağırlık / negatif çevrim testleri.
- `experiments/benchmark.py`: 5 tekrarlı süre ölçümleri, CSV çıktıları, teorik karmaşıklık oran tabloları ve `matplotlib` grafikleri.
- `app/campus_network.py`: BTÜ Mimar Sinan Yerleşkesi ve Yıldırım çevresi için 22 düğümlü, 70 yönlü kenarlı yol ağı uygulaması.
- `results/`: Üretilen CSV tabloları, Markdown özetleri, PNG grafikler ve kampüs rota raporu.
- `report/`: Ödev yönergesinin tüm bölümlerini içeren rapor dosyaları (`Odev_Raporu.md`, `Odev_Raporu.pdf`).

## Çalıştırma Komutları

```bash
# 1. Doğruluk testlerini çalıştır
python3 tests/test_correctness.py

# 2. Kampüs yol ağı uygulamasını çalıştır
python3 app/campus_network.py

# 3. Benchmark ve grafik üretimini çalıştır
python3 -u experiments/benchmark.py
```
