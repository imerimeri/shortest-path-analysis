"""Generate a valid 16:9 widescreen PowerPoint (.pptx) presentation from scratch.

Produces presentation/BTU_En_Kisa_Yol_Sunum.pptx with 8 slides, native
PowerPoint shapes/tables, embedded matplotlib charts from results/, and
timed 5-minute Turkish speaker notes on every slide.
"""

from __future__ import annotations

import os
import zipfile
from xml.sax.saxutils import escape

from PIL import Image

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(PROJECT_ROOT, "results")
PRES_DIR = os.path.join(PROJECT_ROOT, "presentation")

SLIDE_W = 12192000  # 13.333 in (16:9)
SLIDE_H = 6858000   # 7.5 in
EMU_PER_INCH = 914400
EMU_PER_PT = 12700

# Palette (BTÜ / Academic Navy + Slate + Teal)
NAVY = "0F294A"
BLUE = "1E40AF"
TEAL = "0F766E"
ACCENT = "D97706"
RED = "B91C1C"
GREEN = "15803D"
DARK_TEXT = "1F2937"
MUTED_TEXT = "475569"
LIGHT_BG = "F8FAFC"
CARD_BG = "EFF6FF"
BORDER = "CBD5E1"
WHITE = "FFFFFF"


def in_emu(inches: float) -> int:
    return int(round(inches * EMU_PER_INCH))


def paragraph_xml(
    text: str,
    size_pt: float = 16,
    color: str = DARK_TEXT,
    bold: bool = False,
    italic: bool = False,
    align: str = "l",
    bullet: bool = False,
    space_after_pt: float = 6,
    font_name: str = "Calibri",
) -> str:
    b_attr = ' b="1"' if bold else ""
    i_attr = ' i="1"' if italic else ""
    sz = int(round(size_pt * 100))
    spc = int(round(space_after_pt * 100))
    if bullet:
        ppr = (
            f'<a:pPr algn="{align}" marL="285750" indent="-228600">'
            f'<a:spcAft><a:spcPts val="{spc}"/></a:spcAft>'
            f'<a:buFont typeface="Arial"/>'
            f'<a:buChar char="•"/>'
            f"</a:pPr>"
        )
    else:
        ppr = (
            f'<a:pPr algn="{align}">'
            f'<a:spcAft><a:spcPts val="{spc}"/></a:spcAft>'
            f"<a:buNone/>"
            f"</a:pPr>"
        )
    return (
        f"<a:p>{ppr}"
        f'<a:r><a:rPr lang="tr-TR" sz="{sz}"{b_attr}{i_attr} dirty="0">'
        f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
        f'<a:latin typeface="{font_name}"/><a:cs typeface="{font_name}"/>'
        f"</a:rPr><a:t>{escape(text)}</a:t></a:r>"
        f"</a:p>"
    )


def textbox_xml(
    sp_id: int,
    name: str,
    x: float,
    y: float,
    w: float,
    h: float,
    paragraphs: list[str],
    fill: str | None = None,
    border: str | None = None,
    border_pt: float = 1.0,
    anchor: str = "t",
    margin_in: float = 0.08,
) -> str:
    if fill:
        fill_xml = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>'
    else:
        fill_xml = "<a:noFill/>"

    if border:
        bw = int(round(border_pt * EMU_PER_PT))
        ln_xml = f'<a:ln w="{bw}"><a:solidFill><a:srgbClr val="{border}"/></a:solidFill></a:ln>'
    else:
        ln_xml = "<a:ln><a:noFill/></a:ln>"

    m = in_emu(margin_in)
    return (
        f"<p:sp>"
        f"<p:nvSpPr>"
        f'<p:cNvPr id="{sp_id}" name="{escape(name)}"/>'
        f"<p:cNvSpPr txBox=\"1\"/><p:nvPr/>"
        f"</p:nvSpPr>"
        f"<p:spPr>"
        f'<a:xfrm><a:off x="{in_emu(x)}" y="{in_emu(y)}"/><a:ext cx="{in_emu(w)}" cy="{in_emu(h)}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f"{fill_xml}{ln_xml}"
        f"</p:spPr>"
        f"<p:txBody>"
        f'<a:bodyPr wrap="square" lIns="{m}" tIns="{m}" rIns="{m}" bIns="{m}" anchor="{anchor}"/>'
        f"<a:lstStyle/>"
        f"{''.join(paragraphs)}"
        f"</p:txBody>"
        f"</p:sp>"
    )


def rect_xml(
    sp_id: int,
    name: str,
    x: float,
    y: float,
    w: float,
    h: float,
    fill: str,
) -> str:
    return (
        f"<p:sp>"
        f"<p:nvSpPr><p:cNvPr id=\"{sp_id}\" name=\"{escape(name)}\"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>"
        f"<p:spPr>"
        f'<a:xfrm><a:off x="{in_emu(x)}" y="{in_emu(y)}"/><a:ext cx="{in_emu(w)}" cy="{in_emu(h)}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>'
        f"<a:ln><a:noFill/></a:ln>"
        f"</p:spPr>"
        f"</p:sp>"
    )


def picture_xml(
    sp_id: int,
    name: str,
    rel_id: str,
    x: float,
    y: float,
    max_w: float,
    max_h: float,
    img_path: str,
) -> str:
    with Image.open(img_path) as im:
        pw, ph = im.size
    aspect = pw / ph
    box_aspect = max_w / max_h
    if aspect >= box_aspect:
        w = max_w
        h = max_w / aspect
    else:
        h = max_h
        w = max_h * aspect
    dx = x + (max_w - w) / 2.0
    dy = y + (max_h - h) / 2.0

    return (
        f"<p:pic>"
        f"<p:nvPicPr>"
        f'<p:cNvPr id="{sp_id}" name="{escape(name)}"/>'
        f"<p:cNvPicPr><a:picLocks noChangeAspect=\"1\"/></p:cNvPicPr><p:nvPr/>"
        f"</p:nvPicPr>"
        f"<p:blipFill>"
        f'<a:blip r:embed="{rel_id}"/>'
        f"<a:stretch><a:fillRect/></a:stretch>"
        f"</p:blipFill>"
        f"<p:spPr>"
        f'<a:xfrm><a:off x="{in_emu(dx)}" y="{in_emu(dy)}"/><a:ext cx="{in_emu(w)}" cy="{in_emu(h)}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'<a:ln w="12700"><a:solidFill><a:srgbClr val="{BORDER}"/></a:solidFill></a:ln>'
        f"</p:spPr>"
        f"</p:pic>"
    )


def table_xml(
    sp_id: int,
    name: str,
    x: float,
    y: float,
    col_widths_in: list[float],
    row_height_in: float,
    rows: list[list[str]],
    header_fill: str = NAVY,
    font_pt: float = 11.5,
) -> str:
    total_w = sum(col_widths_in)
    total_h = row_height_in * len(rows)
    grid_cols = "".join(f'<a:gridCol w="{in_emu(cw)}"/>' for cw in col_widths_in)

    tr_xml_list = []
    rh_emu = in_emu(row_height_in)
    for r_idx, row in enumerate(rows):
        is_hdr = r_idx == 0
        bg = header_fill if is_hdr else (LIGHT_BG if r_idx % 2 == 1 else WHITE)
        fg = WHITE if is_hdr else DARK_TEXT
        cells = []
        for c_idx, cell_text in enumerate(row):
            align = "l" if c_idx == 0 or is_hdr else "r"
            if len(row) <= 4 and c_idx < len(row) - 1:
                align = "l"
            p = paragraph_xml(
                cell_text,
                size_pt=font_pt,
                color=fg,
                bold=is_hdr or (c_idx == 0 and r_idx > 0),
                align=align,
                space_after_pt=0,
            )
            border_color = BORDER
            cells.append(
                f"<a:tc>"
                f"<a:txBody><a:bodyPr wrap=\"square\" anchor=\"ctr\"/><a:lstStyle/>{p}</a:txBody>"
                f'<a:tcPr marL="72000" marR="72000" marT="36000" marB="36000" anchor="ctr">'
                f'<a:lnL w="6350"><a:solidFill><a:srgbClr val="{border_color}"/></a:solidFill></a:lnL>'
                f'<a:lnR w="6350"><a:solidFill><a:srgbClr val="{border_color}"/></a:solidFill></a:lnR>'
                f'<a:lnT w="6350"><a:solidFill><a:srgbClr val="{border_color}"/></a:solidFill></a:lnT>'
                f'<a:lnB w="6350"><a:solidFill><a:srgbClr val="{border_color}"/></a:solidFill></a:lnB>'
                f'<a:solidFill><a:srgbClr val="{bg}"/></a:solidFill>'
                f"</a:tcPr>"
                f"</a:tc>"
            )
        tr_xml_list.append(f'<a:tr h="{rh_emu}">{"".join(cells)}</a:tr>')

    return (
        f"<p:graphicFrame>"
        f"<p:nvGraphicFramePr>"
        f'<p:cNvPr id="{sp_id}" name="{escape(name)}"/>'
        f"<p:cNvGraphicFramePr><a:graphicLocks noGrp=\"1\"/></p:cNvGraphicFramePr><p:nvPr/>"
        f"</p:nvGraphicFramePr>"
        f'<p:xfrm><a:off x="{in_emu(x)}" y="{in_emu(y)}"/><a:ext cx="{in_emu(total_w)}" cy="{in_emu(total_h)}"/></p:xfrm>'
        f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
        f"<a:tbl><a:tblPr firstRow=\"1\" bandRow=\"1\"/><a:tblGrid>{grid_cols}</a:tblGrid>"
        f"{''.join(tr_xml_list)}"
        f"</a:tbl></a:graphicData></a:graphic>"
        f"</p:graphicFrame>"
    )


def header_footer_shapes(slide_num: int, total_slides: int, title: str, subtitle: str) -> list[str]:
    return [
        rect_xml(2, "TopBar", 0, 0, 13.333, 0.92, NAVY),
        rect_xml(3, "AccentLine", 0, 0.92, 13.333, 0.05, ACCENT),
        textbox_xml(
            4,
            "HeaderTitle",
            0.5,
            0.12,
            10.5,
            0.72,
            [
                paragraph_xml(title, size_pt=22, color=WHITE, bold=True, space_after_pt=2),
                paragraph_xml(subtitle, size_pt=11.5, color="CBD5E1", space_after_pt=0),
            ],
            margin_in=0.02,
        ),
        rect_xml(5, "FooterBar", 0, 7.15, 13.333, 0.35, LIGHT_BG),
        textbox_xml(
            6,
            "FooterText",
            0.5,
            7.17,
            10.0,
            0.3,
            [
                paragraph_xml(
                    "BTÜ Bilgisayar Mühendisliği | Algoritma Analizi — Imer Imeri (22360859402)",
                    size_pt=10,
                    color=MUTED_TEXT,
                    space_after_pt=0,
                )
            ],
            margin_in=0.01,
        ),
        textbox_xml(
            7,
            "SlideNum",
            11.5,
            7.17,
            1.33,
            0.3,
            [
                paragraph_xml(
                    f"{slide_num} / {total_slides}",
                    size_pt=10,
                    color=NAVY,
                    bold=True,
                    align="r",
                    space_after_pt=0,
                )
            ],
            margin_in=0.01,
        ),
    ]


def build_slides() -> list[dict]:
    """Return list of 8 slide definitions with XML shapes, media refs, and notes."""
    slides = []
    total = 8

    # SLIDE 1: Cover
    s1_shapes = [
        rect_xml(2, "Bg", 0, 0, 13.333, 7.5, NAVY),
        rect_xml(3, "LeftStripe", 0, 0, 0.35, 7.5, ACCENT),
        textbox_xml(
            4,
            "UniHeader",
            1.0,
            0.9,
            11.3,
            1.0,
            [
                paragraph_xml(
                    "BURSA TEKNİK ÜNİVERSİTESİ — BİLGİSAYAR MÜHENDİSLİĞİ",
                    size_pt=15,
                    color="93C5FD",
                    bold=True,
                    space_after_pt=4,
                ),
                paragraph_xml(
                    "Algoritma Analizi Dersi | Proje Konu 3 (2026–2027)",
                    size_pt=13,
                    color="E2E8F0",
                    space_after_pt=0,
                ),
            ],
        ),
        textbox_xml(
            5,
            "MainTitle",
            1.0,
            2.25,
            11.3,
            2.1,
            [
                paragraph_xml(
                    "Ağırlıklı Yönlü Çizgelerde Tek Kaynaklı En Kısa Yol Algoritmalarının Kuramsal ve Deneysel Analizi",
                    size_pt=30,
                    color=WHITE,
                    bold=True,
                    space_after_pt=14,
                ),
                paragraph_xml(
                    "Dizi Tabanlı Dijkstra  •  İkili Yığın (Min-Heap) Tabanlı Dijkstra  •  Bellman-Ford",
                    size_pt=16,
                    color="FCD34D",
                    bold=True,
                    space_after_pt=0,
                ),
            ],
        ),
        textbox_xml(
            6,
            "AuthorBox",
            1.0,
            5.15,
            6.5,
            1.35,
            [
                paragraph_xml("Hazırlayan: Imer Imeri", size_pt=17, color=WHITE, bold=True, space_after_pt=6),
                paragraph_xml("Öğrenci No: 22360859402", size_pt=15, color="E2E8F0", space_after_pt=4),
                paragraph_xml("Sunum Süresi: 5 Dakika", size_pt=13, color="93C5FD", space_after_pt=0),
            ],
            fill="173B66",
            border="3B82F6",
            margin_in=0.18,
        ),
    ]
    slides.append({
        "shapes": s1_shapes,
        "images": [],
        "notes": (
            "[0:00 - 0:20 | 20 sn]\n"
            "Merhaba hocam, ben Imer Imeri, numaram 22360859402. Bugün Algoritma Analizi dersi "
            "kapsamında ağırlıklı yönlü çizgelerde tek kaynaklı en kısa yol algoritmalarının "
            "(dizi tabanlı Dijkstra, min-heap tabanlı Dijkstra ve Bellman-Ford) kuramsal ve "
            "deneysel analizini 5 dakika içinde özetleyeceğim."
        ),
    })

    # SLIDE 2: Scope & From-Scratch Design
    s2_shapes = header_footer_shapes(
        2, total, "Proje Amacı, Kapsam ve Kısıtlamalar", "Sıfırdan veri yapılarıyla veri yapısı seçiminin karmaşıklığa etkisi"
    ) + [
        textbox_xml(
            10,
            "CardLeft",
            0.55,
            1.25,
            5.95,
            5.55,
            [
                paragraph_xml("Sıfırdan Gerçeklenen Yapılar (Python 3.14)", size_pt=17, color=NAVY, bold=True, space_after_pt=10),
                paragraph_xml("Komşuluk Listesi (src/graph.py): Hazır çizge kütüphanesi (networkx vb.) kullanılmadan yazıldı.", size_pt=14, bullet=True, space_after_pt=10),
                paragraph_xml("İkili Min-Heap (src/min_heap.py): heapq / PriorityQueue kullanılmadan insert, extract_min ve O(log V) decrease_key destekli.", size_pt=14, bullet=True, space_after_pt=10),
                paragraph_xml("3 Algoritma: dijkstra_array, dijkstra_heap ve negatif çevrim tespitli bellman_ford.", size_pt=14, bullet=True, space_after_pt=10),
                paragraph_xml("Kapsam Dışı Tutulanlar: Floyd-Warshall, A* ve Fibonacci yığını kesinlikle yazılmadı.", size_pt=14, color=RED, bold=True, bullet=True, space_after_pt=0),
            ],
            fill=LIGHT_BG,
            border=BORDER,
            margin_in=0.2,
        ),
        textbox_xml(
            11,
            "CardRight",
            6.8,
            1.25,
            5.95,
            5.55,
            [
                paragraph_xml("Deney ve Uygulama Kapsamı", size_pt=17, color=TEAL, bold=True, space_after_pt=10),
                paragraph_xml("Seyrek Çizgeler (E ≈ 4V): V = 100 .. 10.000 (Bellman-Ford ≤ 5.000).", size_pt=14, bullet=True, space_after_pt=10),
                paragraph_xml("Yoğun Çizgeler (E ≈ V²/4): V ≤ 2.000 (Bellman-Ford ≤ 1.000).", size_pt=14, bullet=True, space_after_pt=10),
                paragraph_xml("Ölçüm Protokolü: Her (algoritma, tür, V) üçlüsü için 5 tekrarlı süre ölçümü + T/f(V,E) oran tabloları.", size_pt=14, bullet=True, space_after_pt=10),
                paragraph_xml("Doğrulama: 60 rastgele çizgede NetworkX referans kontrolü + ≤5 düğümlü negatif ağırlık karşıt örneği.", size_pt=14, bullet=True, space_after_pt=10),
                paragraph_xml("Uygulama: BTÜ Mimar Sinan Yerleşkesi ve Yıldırım çevresi için 22 düğüm, 70 kenarlı yol ağı.", size_pt=14, bullet=True, space_after_pt=0),
            ],
            fill=CARD_BG,
            border="93C5FD",
            margin_in=0.2,
        ),
    ]
    slides.append({
        "shapes": s2_shapes,
        "images": [],
        "notes": (
            "[0:20 - 0:55 | 35 sn]\n"
            "Projedeki temel amacımız, aynı problemi çözerken veri yapısı seçiminin performansı nasıl "
            "değiştirdiğini görmekti. Tüm çizge ve yığın yapılarını Python ile sıfırdan yazdık; "
            "networkx yalnızca testlerde sonuç doğrulaması için kullanıldı, heapq veya kapsam dışı "
            "algoritmalar kullanılmadı. Seyrek ve yoğun çizgelerde yönergedeki tüm boyut ve üst "
            "sınırlarla 5 tekrarlı ölçümler yaptık."
        ),
    })

    # SLIDE 3: Theoretical Analysis & Greedy Property
    s3_table = table_xml(
        10,
        "ComplexityTable",
        0.55,
        1.25,
        [3.1, 2.3, 1.5, 5.33],
        0.55,
        [
            ["Algoritma", "Zaman Karmaşıklığı", "Ek Bellek", "Temel Özellik / Koşul"],
            ["Dijkstra (Dizi)", "O(V² + E) = O(V²)", "O(V)", "Doğrusal min arama; w ≥ 0 gerektirir"],
            ["Dijkstra (Min-Heap)", "O((V + E) log V)", "O(V)", "Özel MinHeap (decrease_key); w ≥ 0 gerektirir"],
            ["Bellman-Ford", "O(VE)", "O(V)", "V-1 tur gevşetme; negatif kenar + çevrim tespiti"],
        ],
        font_pt=12.5,
    )
    s3_shapes = header_footer_shapes(
        3, total, "Kuramsal Analiz ve Çizge Temsili", "Zaman/bellek karmaşıklığı, komşuluk listesi etkisi ve açgözlü seçim özelliği"
    ) + [
        s3_table,
        textbox_xml(
            11,
            "RepBox",
            0.55,
            3.75,
            5.95,
            3.1,
            [
                paragraph_xml("Çizge Temsilinin Etkisi", size_pt=16, color=BLUE, bold=True, space_after_pt=8),
                paragraph_xml("Komşuluk Listesi O(V+E) bellek kullanır; tüm komşu taramaları toplam E adımdır.", size_pt=13.5, bullet=True, space_after_pt=8),
                paragraph_xml("Komşuluk Matrisi kullanılsaydı her düğümde V sütun taranacağı için yığınlı Dijkstra bile O(V² + E log V)'ye düşer, seyrek avantajı kaybolurdu.", size_pt=13.5, bullet=True, space_after_pt=0),
            ],
            fill=LIGHT_BG,
            border=BORDER,
            margin_in=0.16,
        ),
        textbox_xml(
            12,
            "GreedyBox",
            6.8,
            3.75,
            5.95,
            3.1,
            [
                paragraph_xml("Dijkstra Doğruluk Gerekçesi (Açgözlü Seçim)", size_pt=16, color=TEAL, bold=True, space_after_pt=8),
                paragraph_xml("Ziyaret edilmemiş en küçük dist[u] seçildiğinde w ≥ 0 varsayımı altında dist[u] = δ(s, u) kesindir.", size_pt=13.5, bullet=True, space_after_pt=8),
                paragraph_xml("Çelişki kanıtı: S'den çıkan herhangi bir alternatif yol daha büyük veya eşit bir sınır düğümü y'den geçer; w ≥ 0 olduğu için sonradan daha kısa bir yol oluşamaz.", size_pt=13.5, bullet=True, space_after_pt=0),
            ],
            fill=CARD_BG,
            border="93C5FD",
            margin_in=0.16,
        ),
    ]
    slides.append({
        "shapes": s3_shapes,
        "images": [],
        "notes": (
            "[0:55 - 1:40 | 45 sn]\n"
            "Kuramsal olarak Dizi Dijkstra her adımda V eleman taradığı için O(V²), Min-Heap Dijkstra "
            "ise V extract_min ve en fazla E decrease_key ile O((V+E) log V) sürer. Bellman-Ford "
            "V-1 tur boyunca E kenarı gevşettiği için O(VE)'dir. Komşuluk listesi seçimi kritik; "
            "matris kullansaydık seyrek çizgede bile tarama O(V²) olurdu. Dijkstra'nın doğruluğu "
            "açgözlü seçim özelliğine dayanır: tüm kenarlar ≥ 0 iken kümeden seçilen en küçük "
            "düğümün uzaklığı bir daha kısalmaz."
        ),
    })

    # SLIDE 4: Negative Weight Counterexample & Tests
    s4_shapes = header_footer_shapes(
        4, total, "Negatif Ağırlık Örneği ve Doğrulama Testleri", "Dijkstra neden yanılır, Bellman-Ford neden doğru çalışır?"
    ) + [
        textbox_xml(
            10,
            "CounterEx",
            0.55,
            1.25,
            6.25,
            5.55,
            [
                paragraph_xml("4 Düğümlü Karşıt Örnek (tests/test_correctness.py)", size_pt=16.5, color=NAVY, bold=True, space_after_pt=8),
                paragraph_xml("Kenarlar: 0 → 1 (4),  0 → 2 (5),  2 → 1 (-3),  1 → 3 (2)   [Kaynak: 0]", size_pt=13.5, color=BLUE, bold=True, space_after_pt=10),
                paragraph_xml("Dijkstra (YANLIŞ): 0'dan sonra dist[1]=4 < dist[2]=5 olduğu için 1'i erken kesinleştirir; dist[3]=6 atanır. Sonradan 2→1 (-3) kenarı 5-3=2 bulsa da 1 güncellenmez → [0, 4, 5, 6].", size_pt=13.5, color=RED, bullet=True, space_after_pt=10),
                paragraph_xml("Bellman-Ford (DOĞRU): Erken kesinleştirme yapmaz, V-1 = 3 tur gevşetir ve 2→1 iyileştirmesini yakalar → [0, 2, 5, 4].", size_pt=13.5, color=GREEN, bullet=True, space_after_pt=10),
                paragraph_xml("Negatif Çevrim Tespiti: Basit yol en fazla V-1 kenarlıdır; V. turda hâlâ kısalma varsa negatif çevrim vardır (0→1(2), 1→2(3), 2→3(-4), 3→1(-1) testinde tespit edildi).", size_pt=13.5, bullet=True, space_after_pt=0),
            ],
            fill=LIGHT_BG,
            border=BORDER,
            margin_in=0.18,
        ),
        textbox_xml(
            11,
            "TestBox",
            7.05,
            1.25,
            5.7,
            5.55,
            [
                paragraph_xml("Otomatik Doğrulama Testleri", size_pt=16.5, color=TEAL, bold=True, space_after_pt=10),
                paragraph_xml("60 Rastgele Çizge: 30 seyrek + 30 yoğun çizgede 3 algoritmanın sonuçları birbirleriyle ve NetworkX ile birebir doğrulandı.", size_pt=14, bullet=True, space_after_pt=12),
                paragraph_xml("Sınır Durumları: Tek düğüm, 0 ağırlıklı kenarlar, ulaşılamayan düğümler (∞) ve MinHeap birim testleri.", size_pt=14, bullet=True, space_after_pt=12),
                paragraph_xml("Sonuç: python3 tests/test_correctness.py → 7/7 test birimi 0.145 sn içinde HATASIZ geçti.", size_pt=15, color=GREEN, bold=True, bullet=True, space_after_pt=16),
                paragraph_xml("Özet Çıkarım: Dijkstra açgözlü kesinleştirme nedeniyle negatif kenarlarda güvensizdir; negatif kenar/çevrim varsa Bellman-Ford zorunludur.", size_pt=13.5, color=NAVY, bold=True, space_after_pt=0),
            ],
            fill=CARD_BG,
            border="93C5FD",
            margin_in=0.18,
        ),
    ]
    slides.append({
        "shapes": s4_shapes,
        "images": [],
        "notes": (
            "[1:40 - 2:20 | 40 sn]\n"
            "Negatif ağırlıkta Dijkstra'nın neden bozulduğunu 4 düğümlü örneğimizde görüyoruz: "
            "0'dan 1'e maliyet 4, 2'ye maliyet 5. Dijkstra daha küçük olduğu için 1'i erken "
            "kesinleştiriyor; oysa 2 üzerinden 1'e -3 ağırlıklı kenarla 2 maliyetle gidilebiliyor. "
            "Bellman-Ford erken kesinleştirme yapmadığı için doğru sonucu ([0, 2, 5, 4]) buluyor "
            "ve V. turda gevşeme devam ederse negatif çevrimi yakalıyor. Doğrulama betiğimiz "
            "60 rastgele çizgede NetworkX ile 7/7 tam başarı verdi."
        ),
    })

    # SLIDE 5: Sparse Benchmark Results
    sparse_table = table_xml(
        11,
        "SparseSummaryTable",
        7.35,
        1.25,
        [1.95, 1.0, 1.25, 1.25],
        0.48,
        [
            ["Algoritma", "V", "Ort. Süre", "T / f(V,E)"],
            ["Dijkstra (Heap)", "1.000", "0.0018 s", "3.57e-08"],
            ["Dijkstra (Dizi)", "1.000", "0.0240 s", "2.40e-08"],
            ["Bellman-Ford", "1.000", "0.1787 s", "4.47e-08"],
            ["Dijkstra (Heap)", "5.000", "0.0108 s", "3.51e-08"],
            ["Dijkstra (Dizi)", "5.000", "0.6226 s", "2.49e-08"],
            ["Bellman-Ford", "5.000", "4.6853 s", "4.69e-08"],
            ["Dijkstra (Heap)", "10.000", "0.0232 s", "3.50e-08"],
            ["Dijkstra (Dizi)", "10.000", "2.5282 s", "2.53e-08"],
        ],
        font_pt=10.5,
    )
    s5_shapes = header_footer_shapes(
        5, total, "Deneysel Sonuçlar — Seyrek Çizgeler (E ≈ 4V)", "5 tekrarlı ölçümler ve teorik karmaşıklık oranları"
    ) + [
        picture_xml(10, "SparsePlot", "rIdImg1", 0.45, 1.25, 6.7, 4.55, os.path.join(RESULTS_DIR, "sparse_runtime.png")),
        sparse_table,
        textbox_xml(
            12,
            "SparseTakeaway",
            0.45,
            5.9,
            12.3,
            1.05,
            [
                paragraph_xml(
                    "V = 10.000 seyrek çizgede Min-Heap Dijkstra (0.023s), Dizi Dijkstra'dan (2.528s) ~109 kat daha hızlıdır. "
                    "Ölçülen sürenin teorik fonksiyona oranı (T/f) tüm boyutlarda sabit kalarak O((V+E)log V), O(V²) ve O(VE) tahminlerini doğrulamıştır.",
                    size_pt=13.5,
                    color=NAVY,
                    bold=True,
                    space_after_pt=0,
                )
            ],
            fill=CARD_BG,
            border="93C5FD",
            margin_in=0.12,
        ),
    ]
    slides.append({
        "shapes": s5_shapes,
        "images": [("rIdImg1", os.path.join(RESULTS_DIR, "sparse_runtime.png"))],
        "notes": (
            "[2:20 - 3:05 | 45 sn]\n"
            "Seyrek çizgelerde (E = 4V) sağdaki logaritmik grafikte üç eğri net şekilde ayrılıyor. "
            "V = 10.000'de Min-Heap Dijkstra sadece 23 milisaniye sürerken Dizi Dijkstra 2.53 saniye "
            "sürdü — yani yaklaşık 109 kat hız farkı oluştu. Bellman-Ford ise V=5.000'de 4.69 saniyeye "
            "çıktı. Tablodaki T/f(V,E) oranlarının her algoritma için sabit kalması, implementasyonumuzun "
            "teorik karmaşıklıkla birebir örtüştüğünü kanıtlıyor."
        ),
    })

    # SLIDE 6: Dense Benchmark Results & Discussion
    dense_table = table_xml(
        11,
        "DenseSummaryTable",
        7.35,
        1.25,
        [1.95, 1.0, 1.25, 1.25],
        0.48,
        [
            ["Algoritma", "V", "Ort. Süre", "T / f(V,E)"],
            ["Dijkstra (Heap)", "500", "0.0042 s", "7.39e-09"],
            ["Dijkstra (Dizi)", "500", "0.0079 s", "3.17e-08"],
            ["Bellman-Ford", "500", "1.0477 s", "3.35e-08"],
            ["Dijkstra (Heap)", "1.000", "0.0180 s", "7.20e-09"],
            ["Dijkstra (Dizi)", "1.000", "0.0362 s", "3.62e-08"],
            ["Bellman-Ford", "1.000", "12.5824 s", "5.03e-08"],
            ["Dijkstra (Heap)", "2.000", "0.0948 s", "8.63e-09"],
            ["Dijkstra (Dizi)", "2.000", "0.1732 s", "4.33e-08"],
        ],
        font_pt=10.5,
    )
    s6_shapes = header_footer_shapes(
        6, total, "Yoğun Çizgeler (E ≈ V²/4) ve Karmaşıklık Yorumu", "Dizi tabanlı Dijkstra neden yakalar/geçer? Bellman-Ford ne zaman seçilir?"
    ) + [
        picture_xml(10, "DensePlot", "rIdImg1", 0.45, 1.25, 6.7, 4.4, os.path.join(RESULTS_DIR, "dense_runtime.png")),
        dense_table,
        textbox_xml(
            12,
            "DenseTakeaway",
            0.45,
            5.75,
            12.3,
            1.25,
            [
                paragraph_xml(
                    "Neden Yakalar/Geçer? Yoğun çizgede E = Θ(V²) olduğundan yığın sürümü en kötü durumda O(V² log V) olurken dizi sürümü O(V²) kalır; "
                    "seyrekte 109x olan fark yoğun V=2.000'de (E=1M) 1.83x'e düşmüştür (en kötü durum ağırlıklarında dizi geçer).",
                    size_pt=12.5,
                    color=NAVY,
                    bold=True,
                    space_after_pt=4,
                ),
                paragraph_xml(
                    "Bellman-Ford Ne Zaman Tercih Edilir? Negatif kenar ağırlığı varsa, negatif çevrim tespiti gerekiyorsa veya dağıtık yönlendirme protokollerinde.",
                    size_pt=12.5,
                    color=TEAL,
                    bold=True,
                    space_after_pt=0,
                ),
            ],
            fill=CARD_BG,
            border="93C5FD",
            margin_in=0.1,
        ),
    ]
    slides.append({
        "shapes": s6_shapes,
        "images": [("rIdImg1", os.path.join(RESULTS_DIR, "dense_runtime.png"))],
        "notes": (
            "[3:05 - 3:50 | 45 sn]\n"
            "Yoğun çizgelere (E = V²/4) geçtiğimizde tablo değişiyor: E artık Θ(V²) olduğu için "
            "Min-Heap Dijkstra'nın en kötü durum karmaşıklığı O(V² log V)'ye yükselirken Dizi Dijkstra "
            "O(V²) kalıyor ve yığın güncelleme maliyeti ödemiyor. Bu yüzden seyrekteki 109 katlık fark "
            "V=2.000'de 1.83 kata kadar daraldı; en kötü durum girdilerinde ise dizi sürümü yığını "
            "doğrudan geçer. Bellman-Ford ise V=1.000'de 12.6 saniye sürdüğü için yalnızca negatif "
            "ağırlık veya negatif çevrim tespiti gerektiğinde tercih edilmelidir."
        ),
    })

    # SLIDE 7: Campus Network Application
    campus_table = table_xml(
        11,
        "CampusTable",
        0.55,
        2.55,
        [0.5, 2.7, 2.5, 4.9, 1.63],
        0.72,
        [
            ["#", "Başlangıç", "Varış", "Bulunan En Kısa Güzergâh", "Süre"],
            ["1", "Mimar Sinan Metro (0)", "E Blok / Lab. (11)", "Metro → Güney Kapı (240s) → Teknokent (155s) → E Blok (135s)", "8 dk 50 sn\n(530 sn)"],
            ["2", "KYK Erkek Yurdu (19)", "A Blok / MDBF (7)", "Yurt → Doğu Giriş (180s) → Spor S. (120s) → E Blok (105s) → A Blok (115s)", "8 dk 40 sn\n(520 sn)"],
            ["3", "BTÜ Teknokent (16)", "Merkez Kütüphane (6)", "Teknokent → E Blok (135s) → A Blok (115s) → Kütüphane (90s)", "5 dk 40 sn\n(340 sn)"],
            ["4", "Arabayatağı Metro (1)", "Kapalı Spor Salonu (15)", "Metro → Doğu Giriş (270s) → Kapalı Spor Salonu (120s)", "6 dk 30 sn\n(390 sn)"],
        ],
        font_pt=11,
    )
    s7_shapes = header_footer_shapes(
        7, total, "Uygulama: BTÜ Kampüs ve Yıldırım Yol Ağı", "app/campus_network.py — 22 düğüm, 70 yönlü kenar, 4 başlangıç–varış rotası"
    ) + [
        textbox_xml(
            10,
            "CampusIntro",
            0.55,
            1.2,
            12.23,
            1.15,
            [
                paragraph_xml("Modelleme Detayları (BTÜ Mimar Sinan Yerleşkesi + Yıldırım Çevresi)", size_pt=15.5, color=NAVY, bold=True, space_after_pt=6),
                paragraph_xml(
                    "Metro istasyonları, KYK yurtları, giriş kapıları, fakülte blokları (A–F), Kütüphane, Yemekhane, Spor Salonu ve Teknokent "
                    "dahil 22 düğüm ve tek yönlü araç ringi ile eğim farklarını içeren 70 yönlü kenar (saniye cinsinden) modellendi. Tüm rotalarda 3 algoritma birebir aynı sonucu verdi.",
                    size_pt=13,
                    space_after_pt=0,
                ),
            ],
            fill=LIGHT_BG,
            border=BORDER,
            margin_in=0.14,
        ),
        campus_table,
    ]
    slides.append({
        "shapes": s7_shapes,
        "images": [],
        "notes": (
            "[3:50 - 4:25 | 35 sn]\n"
            "Gerçek hayat uygulaması olarak BTÜ Mimar Sinan Yerleşkesi ve Yıldırım çevresini 22 düğüm "
            "ve 70 yönlü kenarla modelledik; kenar ağırlıkları saniye cinsinden yürüme/ring sürelerini "
            "ve tek yönlü yolları içeriyor. Örneğin Mimar Sinan Metro'dan Merkezi Laboratuvarlara "
            "(E Blok) Güney Kapısı ve Teknokent üzerinden en kısa rota 8 dakika 50 saniye (530 sn) "
            "olarak hesaplandı ve tüm algoritmalarda aynı sonuç doğrulandı."
        ),
    })

    # SLIDE 8: Conclusion
    s8_shapes = [
        rect_xml(2, "Bg", 0, 0, 13.333, 7.5, NAVY),
        rect_xml(3, "Accent", 0, 0, 13.333, 0.14, ACCENT),
        textbox_xml(
            4,
            "ConclTitle",
            0.9,
            0.7,
            11.5,
            0.9,
            [
                paragraph_xml("Sonuç ve Temel Çıkarımlar", size_pt=30, color=WHITE, bold=True, space_after_pt=0),
            ],
        ),
        textbox_xml(
            5,
            "Point1",
            0.9,
            1.8,
            11.5,
            1.15,
            [
                paragraph_xml("1. Veri Yapısı Etkisi (Seyrek Ağlar)", size_pt=17, color="FCD34D", bold=True, space_after_pt=4),
                paragraph_xml("Komşuluk listesi + sıfırdan yazılmış Min-Heap ile seyrek ağlarda (V=10.000) dizi tabanlı Dijkstra'ya göre ~109x hız artışı elde edildi.", size_pt=14.5, color=WHITE, space_after_pt=0),
            ],
            fill="173B66",
            border="3B82F6",
            margin_in=0.15,
        ),
        textbox_xml(
            6,
            "Point2",
            0.9,
            3.15,
            11.5,
            1.15,
            [
                paragraph_xml("2. Yoğun Ağlarda Denge Değişimi", size_pt=17, color="FCD34D", bold=True, space_after_pt=4),
                paragraph_xml("E ≈ V²/4 olduğunda dizi tabanlı Dijkstra farkı 1.83x'e kadar kapatır; en kötü durumda O(V²) yapısı sayesinde O(V² log V)'lik yığını geçer.", size_pt=14.5, color=WHITE, space_after_pt=0),
            ],
            fill="173B66",
            border="3B82F6",
            margin_in=0.15,
        ),
        textbox_xml(
            7,
            "Point3",
            0.9,
            4.5,
            11.5,
            1.15,
            [
                paragraph_xml("3. Doğruluk Sınırı ve Bellman-Ford", size_pt=17, color="FCD34D", bold=True, space_after_pt=4),
                paragraph_xml("Negatif kenar ağırlıklarında Dijkstra açgözlü seçim nedeniyle yanılır; negatif kenar veya çevrim tespiti gereken ağlarda Bellman-Ford kullanılmalıdır.", size_pt=14.5, color=WHITE, space_after_pt=0),
            ],
            fill="173B66",
            border="3B82F6",
            margin_in=0.15,
        ),
        textbox_xml(
            8,
            "Thanks",
            0.9,
            6.05,
            11.5,
            0.9,
            [
                paragraph_xml("Dinlediğiniz için teşekkür ederim — Sorularınız?", size_pt=22, color="93C5FD", bold=True, align="ctr", space_after_pt=4),
                paragraph_xml("Imer Imeri (22360859402)  |  BTÜ Bilgisayar Mühendisliği", size_pt=13, color="CBD5E1", align="ctr", space_after_pt=0),
            ],
        ),
    ]
    slides.append({
        "shapes": s8_shapes,
        "images": [],
        "notes": (
            "[4:25 - 5:00 | 35 sn]\n"
            "Özetle; birinci olarak seyrek çizgelerde min-heap kullanımı 100 katın üzerinde hız "
            "kazancı sağladı. İkinci olarak yoğun çizgelerde kenar sayısı V² mertebesine çıktığı için "
            "dizi tabanlı Dijkstra aradaki farkı kapatarak rekabetçi hale geldi. Üçüncü olarak negatif "
            "ağırlık ve çevrim kontrolü gerektiren problemlerde Bellman-Ford zorunludur. "
            "Dinlediğiniz için teşekkür ederim, sorularınızı alabilirim."
        ),
    })

    return slides


def write_pptx(out_path: str) -> list[dict]:
    slides = build_slides()
    n_slides = len(slides)

    # Collect unique images
    media_files: dict[str, str] = {}
    img_counter = 1
    for s in slides:
        new_imgs = []
        for rid, src_path in s["images"]:
            if src_path not in media_files:
                media_files[src_path] = f"image{img_counter}.png"
                img_counter += 1
            new_imgs.append((rid, media_files[src_path]))
        s["media_refs"] = new_imgs

    # [Content_Types].xml
    overrides = [
        '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>',
        '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>',
        '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>',
        '<Override PartName="/ppt/notesMasters/notesMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesMaster+xml"/>',
        '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>',
    ]
    for i in range(1, n_slides + 1):
        overrides.append(
            f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        )
        overrides.append(
            f'<Override PartName="/ppt/notesSlides/notesSlide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"/>'
        )

    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Default Extension="png" ContentType="image/png"/>'
        f'{"".join(overrides)}'
        "</Types>"
    )

    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
        "</Relationships>"
    )

    pres_rels_items = [
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>',
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster" Target="notesMasters/notesMaster1.xml"/>',
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>',
    ]
    sld_ids = []
    for i in range(1, n_slides + 1):
        rid = f"rId{i + 3}"
        pres_rels_items.append(
            f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>'
        )
        sld_ids.append(f'<p:sldId id="{255 + i}" r:id="{rid}"/>')

    pres_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'{"".join(pres_rels_items)}'
        "</Relationships>"
    )

    presentation_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
        '<p:notesMasterIdLst><p:notesMasterId r:id="rId2"/></p:notesMasterIdLst>'
        f'<p:sldIdLst>{"".join(sld_ids)}</p:sldIdLst>'
        f'<p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}"/>'
        '<p:notesSz cx="6858000" cy="9144000"/>'
        "</p:presentation>"
    )

    theme_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="BTU Theme">'
        "<a:themeElements>"
        '<a:clrScheme name="BTU">'
        '<a:dk1><a:sysClr val="windowText" lastClr="000000"/></a:dk1>'
        '<a:lt1><a:sysClr val="window" lastClr="FFFFFF"/></a:lt1>'
        '<a:dk2><a:srgbClr val="0F294A"/></a:dk2>'
        '<a:lt2><a:srgbClr val="F8FAFC"/></a:lt2>'
        '<a:accent1><a:srgbClr val="1E40AF"/></a:accent1>'
        '<a:accent2><a:srgbClr val="0F766E"/></a:accent2>'
        '<a:accent3><a:srgbClr val="D97706"/></a:accent3>'
        '<a:accent4><a:srgbClr val="B91C1C"/></a:accent4>'
        '<a:accent5><a:srgbClr val="15803D"/></a:accent5>'
        '<a:accent6><a:srgbClr val="475569"/></a:accent6>'
        '<a:hlink><a:srgbClr val="1E40AF"/></a:hlink>'
        '<a:folHlink><a:srgbClr val="475569"/></a:folHlink>'
        "</a:clrScheme>"
        '<a:fontScheme name="Calibri">'
        '<a:majorFont><a:latin typeface="Calibri"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont>'
        '<a:minorFont><a:latin typeface="Calibri"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont>'
        "</a:fontScheme>"
        '<a:fmtScheme name="Simple">'
        "<a:fillStyleLst><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill></a:fillStyleLst>"
        "<a:lnStyleLst><a:ln w=\"9525\"><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill></a:ln><a:ln w=\"9525\"><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill></a:ln><a:ln w=\"9525\"><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill></a:ln></a:lnStyleLst>"
        "<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>"
        "<a:bgFillStyleLst><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill><a:solidFill><a:schemeClr val=\"phClr\"/></a:solidFill></a:bgFillStyleLst>"
        "</a:fmtScheme>"
        "</a:themeElements>"
        "</a:theme>"
    )

    slide_master_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        "<p:cSld><p:bg><p:bgRef idx=\"1001\"><a:schemeClr val=\"lt1\"/></p:bgRef></p:bg>"
        "<p:spTree><p:nvGrpSpPr><p:cNvPr id=\"1\" name=\"\"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree>"
        "</p:cSld>"
        '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
        "</p:sldMaster>"
    )

    slide_master_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
        "</Relationships>"
    )

    slide_layout_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1">'
        '<p:cSld name="Blank">'
        "<p:spTree><p:nvGrpSpPr><p:cNvPr id=\"1\" name=\"\"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree>"
        "</p:cSld>"
        '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
        "</p:sldLayout>"
    )

    slide_layout_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>'
        "</Relationships>"
    )

    notes_master_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:notesMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        "<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id=\"1\" name=\"\"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>"
        '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        "</p:notesMaster>"
    )

    notes_master_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
        "</Relationships>"
    )

    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("ppt/presentation.xml", presentation_xml)
        zf.writestr("ppt/_rels/presentation.xml.rels", pres_rels)
        zf.writestr("ppt/theme/theme1.xml", theme_xml)
        zf.writestr("ppt/slideMasters/slideMaster1.xml", slide_master_xml)
        zf.writestr("ppt/_rels/slideMaster1.xml.rels", slide_master_rels)
        zf.writestr("ppt/slideLayouts/slideLayout1.xml", slide_layout_xml)
        zf.writestr("ppt/_rels/slideLayout1.xml.rels", slide_layout_rels)
        zf.writestr("ppt/notesMasters/notesMaster1.xml", notes_master_xml)
        zf.writestr("ppt/_rels/notesMaster1.xml.rels", notes_master_rels)

        for src_path, media_name in media_files.items():
            with open(src_path, "rb") as mf:
                zf.writestr(f"ppt/media/{media_name}", mf.read())

        for idx, s in enumerate(slides, start=1):
            slide_xml = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
                'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                "<p:cSld><p:spTree>"
                '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>'
                f'{"".join(s["shapes"])}'
                "</p:spTree></p:cSld>"
                '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
                "</p:sld>"
            )
            rel_items = [
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>',
                f'<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide" Target="../notesSlides/notesSlide{idx}.xml"/>',
            ]
            for rid, media_name in s["media_refs"]:
                rel_items.append(
                    f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/{media_name}"/>'
                )
            slide_rels = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                f'{"".join(rel_items)}'
                "</Relationships>"
            )

            note_paras = "".join(
                paragraph_xml(line, size_pt=12, color="000000", space_after_pt=4)
                for line in s["notes"].splitlines()
            )
            notes_xml = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<p:notes xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
                'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                "<p:cSld><p:spTree>"
                '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>'
                "<p:sp><p:nvSpPr><p:cNvPr id=\"2\" name=\"Notes Placeholder\"/><p:cNvSpPr><a:spLocks noGrp=\"1\"/></p:cNvSpPr><p:nvPr><p:ph type=\"body\" idx=\"1\"/></p:nvPr></p:nvSpPr>"
                "<p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/>"
                f"{note_paras}"
                "</p:txBody></p:sp>"
                "</p:spTree></p:cSld>"
                '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
                "</p:notes>"
            )
            notes_rels = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster" Target="../notesMasters/notesMaster1.xml"/>'
                f'<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="../slides/slide{idx}.xml"/>'
                "</Relationships>"
            )

            zf.writestr(f"ppt/slides/slide{idx}.xml", slide_xml)
            zf.writestr(f"ppt/slides/_rels/slide{idx}.xml.rels", slide_rels)
            zf.writestr(f"ppt/notesSlides/notesSlide{idx}.xml", notes_xml)
            zf.writestr(f"ppt/notesSlides/_rels/notesSlide{idx}.xml.rels", notes_rels)

    return slides


def write_speaker_notes_md(slides: list[dict], md_path: str) -> None:
    lines = [
        "# 5 Dakikalık Sözlü Sunum Konuşma Notları",
        "",
        "**Sunucu:** Imer Imeri (22360859402)  ",
        "**Sunum Dosyası:** `BTU_En_Kisa_Yol_Sunum.pptx` (8 Slayt / Toplam ~5 dakika)",
        "",
    ]
    for i, s in enumerate(slides, start=1):
        lines.append(f"## Slayt {i}")
        lines.append(s["notes"])
        lines.append("")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main() -> None:
    os.makedirs(PRES_DIR, exist_ok=True)
    pptx_path = os.path.join(PRES_DIR, "BTU_En_Kisa_Yol_Sunum.pptx")
    notes_md = os.path.join(PRES_DIR, "Sunum_Konusma_Notlari.md")

    slides = write_pptx(pptx_path)
    write_speaker_notes_md(slides, notes_md)
    print(f"PowerPoint sunumu oluşturuldu: {pptx_path}")
    print(f"Konuşma notları oluşturuldu: {notes_md}")


if __name__ == "__main__":
    main()
