# Gizlilik ve sorumlu kullanım

Bu deneysel uygulama biyometrik yüz vektörleri ve ekran görüntüleri işler. Yalnızca açık rızaya ve uygun yetkiye dayanan kontrollü araştırma/test ortamlarında kullanılmalıdır. Gizli gözetim, rızasız takip veya kişiler hakkında otomatik karar verme için kullanılmamalıdır.

- Referans vektörleri ve geçici sonuçlar uygulama oturumunda RAM'de tutulur; kaynak kodda kalıcı bir embedding veritabanı yoktur.
- Sonuç kartlarında yüz kırpımı yerine tüm ekran görüntüsü bulunabilir. Özel mesajlar, parolalar ve başka kişilerin görüntüleri de yakalanabilir; test ekranını buna göre hazırlayın.
- 400 saniye kartların UI listesinden kaldırılması anlamına gelir; güvenli bellek silme garantisi değildir. Elle kaydedilmiş görüntülere uygulanmaz.
- Kaynak uygulamada ekran görüntülerini uzak sunucuya gönderen bir yol bulunmamaktadır. Paket ve model kurulumu ağ erişimi gerektirebilir; üçüncü taraf kütüphanelerin tüm davranışları denetlenmemiştir.
- Skor, kimlik doğruluğu yüzdesi değildir. Yanlış eşleşmeler mümkündür.
- Uygulanabilir veri koruma ve biyometrik veri işleme yükümlülüklerini kullanım öncesinde ayrıca değerlendirin.
