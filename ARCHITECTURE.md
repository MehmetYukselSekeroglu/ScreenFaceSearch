# Mimari ve kaynak kodu notları

Uygulama tek Python dosyasında yer alan PyQt6 masaüstü yazılımıdır. Bu belge var olan kodu açıklar; yeni yetenek eklenmemiştir.

| Bileşen | İşlev |
|---|---|
| `MainWindow` | Arayüz, model ve FAISS indeksinin hazırlanması, referans yönetimi, oturum kontrolü |
| `FaceWorker` | QThread üzerinde ekran yakalama, model çıkarımı, benzerlik ve UI sinyalleri |
| `TargetWidget` | Geçici sonuç kartı, süre göstergesi, manuel kayıt ve silme |
| `draw_high_tech_hud` | Benzerlik skorunu ve yüz sınır kutusunu önizlemede çizme |
| `create_beep_file` | Çalışma dizininde 900 Hz, 0.4 saniyelik WAV oluşturma (dosya yoksa) |

## Veri yaşam döngüsü

Referans resimleri diskten okunur; ilk yüzün embedding'i L2 normalize edilir ve bellekteki `IndexFlatIP(512)` indeksine eklenir. Worker ekran görüntüsünü yarı ölçeğe küçültüp modelden geçirir ve her yüzü indeksin en yakın vektörüyle karşılaştırır. Skor `THRESHOLD` değerini aşınca HUD çizilir. Ortak 2 saniyelik cooldown dolmuşsa tam ekran görüntüsü UI'a iletilir. Kartlar 400 saniye sonra listeden kaldırılır. Kalıcı kayıt yalnızca manuel kaydetme yoluyla gerçekleşir.

## Bilinen teknik sınırlamalar

- Referans kimliği/etiketi saklanmaz; indeks tek oturumluk ve bellektedir.
- Cooldown kişi bazlı değil, worker genelindedir.
- Tarama öncesi referansları yüklemek gerekir; model ve indeks için eşzamanlı erişim koruması yoktur.
- Model yüklemesi UI iş parçacığında gerçekleşir; başlangıçta arayüz gecikebilir.
- Ekran yakalama başlangıcındaki hata worker döngüsünün hata işleyicisinin dışındadır.
- İşlem gecikmesi donanıma ve görüntüye bağlıdır. 30 ms alt sınır beklemesi gerçek 33 FPS garantisi değildir.
- `alarm.mp3` kaynakta kullanılmaz. `alert_sound.wav` çalışma dizininde oluşturulur.
- Yakalanan kartların kaldırılması güvenli RAM sıfırlama garantisi değildir.

## Doğrulama kapsamı

Paketleme aşamasında orijinal Python dosyasının sözdizimi ve ZIP içeriği kontrol edilmiştir. Gerçek ekran yakalama, ONNX model yükleme, ses ve grafik arayüzü çalıştırılmamıştır.
