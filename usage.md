# Kurulum ve kullanım

## 1. Ön koşullar

Python 3.10 x64 önerilir. Windows 10/11 ve Linux X11 hedef ortamlarıdır; bunlarda uçtan uca doğrulama yapılmamıştır. Kaynak kodu `mss` ile ilk fiziksel monitörü yakalar. KDE/GNOME Wayland oturumunda tam ekran yakalama çalışmayabilir; izinli test için varsa X11 oturumu kullanın. Yönetici/root yetkisi normal kullanım için gerekmez.

- Windows: InsightFace 0.7.3 için hazır wheel bulunmadığında [Visual Studio Build Tools](https://visualstudio.microsoft.com/downloads/) → Desktop development with C++ (MSVC ve Windows SDK) gerekebilir. Derleyiciyi Developer Command Prompt içinde `cl` ile kontrol edin.
- Ubuntu/Kubuntu: gerekirse `sudo apt install build-essential python3-dev python3-venv libgl1 libglib2.0-0 libxcb-cursor0` (paket adları dağıtım sürümüne bağlıdır). Python 3.10 sisteminizde yoksa ayrı bir Python ortamı kullanın; sistem Python'unu değiştirmeyin.

## 2. Sanal ortam ve bağımlılıklar

Proje klasörüne geçip `README.md` içindeki platformunuza uygun komutları uygulayın. `requirements.txt` eski kaynak sürümüyle uyumluluk hedefleyen CPU tabanlı bir başlangıç listesidir; tam çözümleme ve kurulum testi yapılmamıştır. `onnxruntime` doğrudan eklenmiştir. GPU kullanımı garanti edilmez; ayrı GPU sağlayıcı kurulumu bu paketin kapsamında değildir.

Kurulumdan sonra bağımlılık kontrolü:

```bash
python -m pip check
```

Bu komutu sanal ortamın Python yorumlayıcısıyla çalıştırın.

## 3. Model dosyaları

Kod `insightface.app.FaceAnalysis(name='antelopev2')` çağrısını yapar. Model dosyaları arşivde yoktur. InsightFace sürümüne göre ilk açılışta indirme denenebilir veya model paketinin elle kurulması gerekebilir. Resmi [InsightFace releases](https://github.com/deepinsight/insightface/releases) sayfasını ve [model zoo](https://github.com/deepinsight/insightface/blob/master/python-package/docs/model_zoo.md) açıklamalarını inceleyin. Model lisansını kabul edip kullanım yetkinizi doğrulamadan ağırlıkları kullanmayın.

Model dizini (varsayılan): `~/.insightface/models/antelopev2/` — Windows'ta `~` kullanıcı profilini ifade eder. ONNX dosyaları doğrudan bu dizinde olmalıdır; fazladan iç içe klasör bırakmayın. Bu paket hiçbir model ağırlığı dağıtmaz.

## 4. Kullanım

1. Uygulamayı proje kökünden başlatın. Log panelinde model yükleme durumunu kontrol edin.
2. Yalnızca izinli referans fotoğraflarıyla **Hedef Ekle** düğmesini kullanın. Birden fazla JPG/PNG seçebilirsiniz. Her fotoğrafta ilk tespit edilen yüz alınır.
3. **BAŞLAT** ile yerel ekran önizleme işlemini başlatın. Sonuçların model benzerliği olduğunu, kimliği kesinleştirmediğini unutmayın.
4. **DURDUR** ile taramayı durdurun. Sonuç kartları süreleri dolana kadar kalabilir.
5. **YAKALANAN HEDEFLER** sekmesinde **KAYDET** ile izinli görüntüyü kaydedebilir veya **SİL** ile kartı kaldırabilirsiniz. Görüntü tüm ekranı içerdiğinden hassas içerik olmadığını kontrol edin.
6. İşlem sonunda uygulamayı kapatın. Referans indeksi kalıcı olarak yazılmaz. Manuel kaydedilen dosyaları gerektiğinde işletim sisteminden silin.

## 5. Sorun giderme

| Belirti | Kontrol |
|---|---|
| `No module named onnxruntime` | Doğru sanal ortam ve `requirements.txt` kurulumunu kontrol edin. |
| C++ derleme hatası | Python mimarisi, derleyici ve Python geliştirme başlıklarını kontrol edin. |
| NumPy/FAISS import hatası | Aynı sanal ortamda NumPy 1.x ve listelenen FAISS sürümünü doğrulayın. |
| Qt platform eklentisi hatası | Qt sistem kütüphaneleri ve X11 oturumunu kontrol edin; `QT_DEBUG_PLUGINS=1` Linux'ta tanılama sağlar. |
| Model yükleme hatası | Resmi model dosyaları, yerel dizin, izinler ve ONNX Runtime kurulumunu kontrol edin. |
| Siyah ekran veya MSS hatası | Masaüstü oturumunun X11/Wayland türünü ve ekran yakalama izinlerini kontrol edin. |
| Ses çıkmıyor | Sistem ses çıkışını ve Qt Multimedia desteğini kontrol edin. Kod `alert_sound.wav` üretir; `alarm.mp3` kullanılmaz. |

Önce modelin başarıyla yüklendiğinden emin olun; model yükleme hatasından sonra orijinal arayüz referans ekleme düğmesini otomatik devre dışı bırakmaz. Tarama sırasında yeni referans eklemeyin: kaynak kodunda eşzamanlı FAISS güncellemesi için kilit yoktur.

Tarihsel kurulum rehberi (yalnızca proje adı güncellendi): [docs/usage-original.md](docs/usage-original.md). Eski talimatlar güncel kurulum önerisi değildir.
