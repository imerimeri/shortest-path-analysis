# 5 Dakikalık Sözlü Sunum Konuşma Notları

**Sunucu:** Imer Imeri (22360859402)  
**Sunum Dosyası:** `BTU_En_Kisa_Yol_Sunum.pptx` (8 Slayt / Toplam ~5 dakika)

## Slayt 1
[0:00 - 0:20 | 20 sn]
Merhaba hocam, ben Imer Imeri, numaram 22360859402. Bugün Algoritma Analizi dersi kapsamında ağırlıklı yönlü çizgelerde tek kaynaklı en kısa yol algoritmalarının (dizi tabanlı Dijkstra, min-heap tabanlı Dijkstra ve Bellman-Ford) kuramsal ve deneysel analizini 5 dakika içinde özetleyeceğim.

## Slayt 2
[0:20 - 0:55 | 35 sn]
Projedeki temel amacımız, aynı problemi çözerken veri yapısı seçiminin performansı nasıl değiştirdiğini görmekti. Tüm çizge ve yığın yapılarını Python ile sıfırdan yazdık; networkx yalnızca testlerde sonuç doğrulaması için kullanıldı, heapq veya kapsam dışı algoritmalar kullanılmadı. Seyrek ve yoğun çizgelerde yönergedeki tüm boyut ve üst sınırlarla 5 tekrarlı ölçümler yaptık.

## Slayt 3
[0:55 - 1:40 | 45 sn]
Kuramsal olarak Dizi Dijkstra her adımda V eleman taradığı için O(V²), Min-Heap Dijkstra ise V extract_min ve en fazla E decrease_key ile O((V+E) log V) sürer. Bellman-Ford V-1 tur boyunca E kenarı gevşettiği için O(VE)'dir. Komşuluk listesi seçimi kritik; matris kullansaydık seyrek çizgede bile tarama O(V²) olurdu. Dijkstra'nın doğruluğu açgözlü seçim özelliğine dayanır: tüm kenarlar ≥ 0 iken kümeden seçilen en küçük düğümün uzaklığı bir daha kısalmaz.

## Slayt 4
[1:40 - 2:20 | 40 sn]
Negatif ağırlıkta Dijkstra'nın neden bozulduğunu 4 düğümlü örneğimizde görüyoruz: 0'dan 1'e maliyet 4, 2'ye maliyet 5. Dijkstra daha küçük olduğu için 1'i erken kesinleştiriyor; oysa 2 üzerinden 1'e -3 ağırlıklı kenarla 2 maliyetle gidilebiliyor. Bellman-Ford erken kesinleştirme yapmadığı için doğru sonucu ([0, 2, 5, 4]) buluyor ve V. turda gevşeme devam ederse negatif çevrimi yakalıyor. Doğrulama betiğimiz 60 rastgele çizgede NetworkX ile 7/7 tam başarı verdi.

## Slayt 5
[2:20 - 3:05 | 45 sn]
Seyrek çizgelerde (E = 4V) sağdaki logaritmik grafikte üç eğri net şekilde ayrılıyor. V = 10.000'de Min-Heap Dijkstra sadece 23 milisaniye sürerken Dizi Dijkstra 2.53 saniye sürdü — yani yaklaşık 109 kat hız farkı oluştu. Bellman-Ford ise V=5.000'de 4.69 saniyeye çıktı. Tablodaki T/f(V,E) oranlarının her algoritma için sabit kalması, implementasyonumuzun teorik karmaşıklıkla birebir örtüştüğünü kanıtlıyor.

## Slayt 6
[3:05 - 3:50 | 45 sn]
Yoğun çizgelere (E = V²/4) geçtiğimizde tablo değişiyor: E artık Θ(V²) olduğu için Min-Heap Dijkstra'nın en kötü durum karmaşıklığı O(V² log V)'ye yükselirken Dizi Dijkstra O(V²) kalıyor ve yığın güncelleme maliyeti ödemiyor. Bu yüzden seyrekteki 109 katlık fark V=2.000'de 1.83 kata kadar daraldı; en kötü durum girdilerinde ise dizi sürümü yığını doğrudan geçer. Bellman-Ford ise V=1.000'de 12.6 saniye sürdüğü için yalnızca negatif ağırlık veya negatif çevrim tespiti gerektiğinde tercih edilmelidir.

## Slayt 7
[3:50 - 4:25 | 35 sn]
Gerçek hayat uygulaması olarak BTÜ Mimar Sinan Yerleşkesi ve Yıldırım çevresini 22 düğüm ve 70 yönlü kenarla modelledik; kenar ağırlıkları saniye cinsinden yürüme/ring sürelerini ve tek yönlü yolları içeriyor. Örneğin Mimar Sinan Metro'dan Merkezi Laboratuvarlara (E Blok) Güney Kapısı ve Teknokent üzerinden en kısa rota 8 dakika 50 saniye (530 sn) olarak hesaplandı ve tüm algoritmalarda aynı sonuç doğrulandı.

## Slayt 8
[4:25 - 5:00 | 35 sn]
Özetle; birinci olarak seyrek çizgelerde min-heap kullanımı 100 katın üzerinde hız kazancı sağladı. İkinci olarak yoğun çizgelerde kenar sayısı V² mertebesine çıktığı için dizi tabanlı Dijkstra aradaki farkı kapatarak rekabetçi hale geldi. Üçüncü olarak negatif ağırlık ve çevrim kontrolü gerektiren problemlerde Bellman-Ford zorunludur. Dinlediğiniz için teşekkür ederim, sorularınızı alabilirim.
