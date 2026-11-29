# ScreenFaceSearch

![Python](https://img.shields.io/badge/Python-3.10-blue) ![UI](https://img.shields.io/badge/UI-PyQt6-green) ![Runtime](https://img.shields.io/badge/Inference-ONNX%20Runtime-orange) ![Status](https://img.shields.io/badge/Status-experimental-lightgrey)

[![GitHub](https://img.shields.io/badge/GitHub-ScreenFaceSearch-181717?logo=github)](https://github.com/MehmetYukselSekeroglu/ScreenFaceSearch)

**Yerel çalışan, masaüstü ekran görüntülerinde referans yüz benzerliği arayan deneysel Python uygulaması.**

[GitHub deposu](https://github.com/MehmetYukselSekeroglu/ScreenFaceSearch) · [Sorun bildir](https://github.com/MehmetYukselSekeroglu/ScreenFaceSearch/issues) · [English README](README.en.md) · [Kurulum ve kullanım](usage.md) · [Mimari](docs/ARCHITECTURE.md) · [Gizlilik](docs/PRIVACY.md)

ScreenFaceSearch, kullanıcı tarafından seçilen referans fotoğraflarından yüz vektörleri oluşturur ve görünür masaüstü ekranındaki yüzlerle karşılaştırır. Eşik üstündeki benzerlikleri canlı önizlemede işaretler ve sesli bildirim verir. Sonuçlar doğrulanmış kimlik tespiti değil, model benzerlik skorlarıdır. Uygulama yalnızca izinli, kontrollü görüntülerle araştırma ve kişisel test için kullanılmalıdır.

## Özellikler

- PyQt6 tabanlı koyu temalı masaüstü arayüzü ve canlı önizleme.
- InsightFace `antelopev2` ile yüz tespiti ve 512 boyutlu embedding üretimi.
- FAISS `IndexFlatIP` ve L2 normalize vektörlerle kosinüs benzerliği araması.
- Birden fazla JPG/PNG referansı yükleme; her görüntüden ilk tespit edilen yüz kullanılır.
- Eşik üstü benzerliklerde HUD, sesli uyarı ve geçici sonuç kartı.
- Sonuçları manuel JPG/PNG olarak kaydetme veya listeden silme.
- 400 saniyelik geçici sonuç süresi; referans vektörleri oturum boyunca RAM'de tutulur.

## Hızlı başlangıç

Önerilen temel ortam: **Python 3.10, 64 bit**, Windows 10/11 veya Linux X11. Paket sürümleri kaynak projenin eski bağımlılıkları temel alınarak seçilmiştir; bu ortamda tam GUI kurulumu doğrulanmamıştır.

```bash
git clone https://github.com/MehmetYukselSekeroglu/ScreenFaceSearch.git
cd ScreenFaceSearch
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe screen_face_searcher.py
```

Linux:

```bash
.venv/bin/python -m pip install --upgrade pip setuptools wheel
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python screen_face_searcher.py
```

Windows için C++ Build Tools, Linux için X11 ve derleme bağımlılıkları gerekebilir. Model ağırlıkları ZIP içinde değildir; `antelopev2` modelinin lisans koşullarını kontrol edin ve gerekiyorsa resmi model paketini yerel InsightFace model dizinine yerleştirin. Ayrıntılar: [usage.md](usage.md).

## Çalışma mantığı

```mermaid
flowchart TD
    A[İzinli referans fotoğrafları] --> B[InsightFace]
    B --> C[L2 normalize embedding]
    C --> D[FAISS RAM indeksi]
    E[Masaüstü ekran görüntüsü] --> F[InsightFace]
    F --> G[Normalize embedding]
    G --> H[En yakın vektörü ara]
    D --> H
    H --> I{Skor > 0.45?}
    I -->|Evet| J[HUD ve geçici sonuç]
    I -->|Hayır| K[Canlı önizleme]
```

## Varsayılan ayarlar

| Ayar | Değer | Açıklama |
|---|---:|---|
| `THRESHOLD` | 0.45 | Kosinüs benzerliği eşiği; doğruluk olasılığı değildir |
| `COOLDOWN` | 2 sn | Tüm eşleşmeler için ortak bildirim aralığı |
| `MEMORY_DURATION` | 400 sn | Geçici sonuç kartlarının listede kalma süresi |
| `scale` | 0.5 | Tespit öncesi ekran görüntüsü ölçeği |
| `det_size` | 640 × 640 | Model tespit giriş boyutu |
| `IndexFlatIP` | 512 | Vektör boyutu |

## Proje yapısı

```text
ScreenFaceSearch/
├── screen_face_searcher.py  # Ana uygulama
├── alarm.mp3               # Orijinal ses varlığı (mevcut kod kullanmıyor)
├── README.md
├── README.en.md
├── usage.md
├── requirements.txt
├── .gitignore
├── .gitattributes
├── CHANGELOG.md
├── LICENSE-NOTICE.md
├── captured/               # Manuel kayıtlar için varsayılan dizin
└── docs/
    ├── ARCHITECTURE.md
    ├── PRIVACY.md
    └── usage-original.md   # Tarihsel rehber; güncel kurulum için usage.md
```

## Sınırlamalar

- İlk fiziksel monitör (`mss.monitors[1]`) kullanılır; monitör seçimi yoktur. Wayland ekran yakalama desteklenmiş veya doğrulanmış değildir.
- Kayıt kartları yalnızca yüzü değil, bütün ekran görüntüsünü içerir. Kaydedilen dosyalar otomatik silinmez.
- Vektörler ayrı kişilere etiketlenmez; referans sayısı kişi sayısı değildir. Referansları tarama başlamadan yükleyin.
- Küçük, bulanık, kapalı veya farklı açılardaki yüzlerde yanlış pozitif/negatif oluşabilir. Uygulamanın doğruluk/FPS ölçümü bulunmamaktadır.
- Model yükleme hataları, ekran yakalama ve ses sorunları sistem ortamına bağlıdır. Yerel GUI ve gerçek model çıkarımı bu paketleme sırasında test edilmemiştir.

## Lisans ve üçüncü taraf bileşenler

Bu arşivin orijinal kaynak kodu ve ses dosyası için bir lisans belirtilmemiştir. Bu nedenle proje sahibinin yerine açık kaynak lisansı atanmadı. InsightFace kütüphane kodu ve hazır model ağırlıkları farklı lisans koşullarına tabidir; hazır model ağırlıklarının ticari kullanım için ayrıca lisanslanması gerekebilir. [Lisans notu](LICENSE-NOTICE.md) ve [InsightFace resmi lisans açıklaması](https://github.com/deepinsight/insightface#license).

**Gizlilik:** Yalnızca açık rızası bulunan kişilere ait referansları ve işlemeye yetkili olduğunuz görüntüleri kullanın. Sonuçları otomatik kimlik doğrulama veya kişiler hakkında karar verme aracı olarak kullanmayın.
