# ScreenFaceSearch - Ekran Yüz Takip Sistemi Kurulum Rehberi

Bu rehber, ScreenFaceSearch uygulamasının **Windows işletim sistemi** üzerinde çalıştırılabilmesi için gerekli tüm adımları içermektedir. Özellikle `insightface` kütüphanesinin kurulumu için Visual Studio Build Tools (C++) gerekliliklerini detaylı olarak açıklamaktadır.

## 📋 İçindekiler
1. [Sistem Gereksinimleri](#sistem-gereksinimleri)
2. [Visual Studio Build Tools Kurulumu](#visual-studio-build-tools-kurulumu)
3. [Python Kurulumu](#python-kurulumu)
4. [Proje Dosyalarının Hazırlanması](#proje-dosyalarının-hazırlanması)
5. [Sanal Ortam Oluşturma](#sanal-ortam-oluşturma)
6. [Python Kütüphanelerinin Kurulumu](#python-kütüphanelerinin-kurulumu)
7. [Uygulamayı Çalıştırma](#uygulamayı-çalıştırma)
8. [Sorun Giderme](#sorun-giderme)
9. [Ek Bilgiler](#ek-bilgiler)

---

## 🖥️ Sistem Gereksinimleri

### Minimum Sistem Gereksinimleri:
- **İşletim Sistemi:** Windows 10/11 (64-bit)
- **İşlemci:** Intel Core i5 veya eşdeğeri
- **RAM:** 8 GB
- **Depolama:** 2 GB boş alan
- **Ekran Kartı:** Entegre ekran kartı yeterli (NVIDIA GPU isteğe bağlı)
- **İnternet Bağlantısı:** İlk kurulum için gereklidir (model dosyalarını indirmek için)

### Önerilen Sistem Gereksinimleri:
- **İşletim Sistemi:** Windows 11 (64-bit)
- **İşlemci:** Intel Core i7 veya AMD Ryzen 7
- **RAM:** 16 GB veya üzeri
- **Depolama:** SSD, 10 GB boş alan
- **Ekran Kartı:** NVIDIA GPU (CUDA desteği için)

---

## 🔧 Visual Studio Build Tools Kurulumu

`insightface` ve diğer bazı kütüphaneler C++ derleyicisi gerektirdiğinden, Visual Studio Build Tools kurulumu **zorunludur**.

### Adım 1: İndirme
1. Microsoft'un resmi sitesinden Visual Studio Build Tools 2022'yi indirin:
   - **İndirme Linki:** [https://visualstudio.microsoft.com/tr/downloads/#build-tools-for-visual-studio-2022](https://visualstudio.microsoft.com/tr/downloads/#build-tools-for-visual-studio-2022)
   - "Build Tools for Visual Studio 2022" altındaki "Ücretsiz indir" butonuna tıklayın

### Adım 2: Kurulum
1. İndirilen `vs_BuildTools.exe` dosyasını çalıştırın
2. Açılan ekranda "İş Yükleri" (Workloads) sekmesine tıklayın
3. **"Desktop development with C++"** seçeneğini işaretleyin
4. Sağ tarafta görünen bileşenlerden şunları kontrol edin:
   - ✅ MSVC v143 - VS 2022 C++ x64/x86 derleyicisi
   - ✅ Windows 10 SDK (veya Windows 11 SDK)
   - ✅ C++ CMake araçları
   - ✅ Test temelleri çekirdek özellikleri - Araçlar ve Çerçeveler

5. Sağ alttaki **"İndirken yükle"** butonuna tıklayın
6. Kurulum tamamlanana kadar bekleyin (İnternet hızınıza bağlı olarak 2-10 dakika)
7. Kurulum tamamlandığında "Bilgisayarı yeniden başlat" seçeneğini işaretleyip bilgisayarınızı yeniden başlatın

### Adım 3: Doğrulama
Kurulumun başarılı olduğunu kontrol etmek için:
1. Windows arama çubuğuna "cmd" yazın ve Komut İstemi'ni **Yönetici olarak** çalıştırın
2. Şu komutu çalıştırın:
```bash
cl
```
Eğer "Microsoft (R) C/C++ Optimizing Compiler" gibi bir çıktı alıyorsanız, kurulum başarılıdır.

---

## 🐍 Python Kurulumu

### Adım 1: Python İndirme
1. Python'un resmi sitesine gidin: [https://www.python.org/downloads/](https://www.python.org/downloads/)
2. **Python 3.9.13** veya **3.10.x** sürümünü indirin (3.11+ bazı kütüphanelerle uyum sorunları yaşatabilir)
3. Windows için 64-bit sürümünü seçin

### Adım 2: Python Kurulumu
1. İndirilen `python-3.x.x-amd64.exe` dosyasını çalıştırın
2. **ÖNEMLİ:** Açılan ekranda en altta **"Add Python to PATH"** seçeneğini işaretleyin
3. "Customize installation" seçeneğine tıklayın
4. Tüm seçenekleri işaretli bırakın ve "Next" butonuna tıklayın
5. "Advanced Options" ekranında:
   - ✅ Install for all users
   - ✅ Associate files with Python
   - ✅ Create shortcuts
   - ✅ Add Python to environment variables (zaten işaretli olmalı)
   - ✅ Precompile standard library
6. Yükleme yolunu değiştirmek istemiyorsanız, "Install" butonuna tıklayın
7. Kurulum tamamlandığında "Close" butonuna tıklayın

### Adım 3: Python Kurulumunu Doğrulama
1. Komut İstemi'ni açın (Yönetici olmasına gerek yok)
2. Şu komutları sırayla çalıştırın:
```bash
python --version
```
```bash
pip --version
```
Her iki komut da versiyon bilgisi göstermelidir.

---

## 📁 Proje Dosyalarının Hazırlanması

### Adım 1: Proje Klasörü Oluşturma
1. Masaüstünde veya istediğiniz bir konumda yeni bir klasör oluşturun, örneğin: `ScreenFaceSearch`
2. `screen_face_searcher.py` dosyasını bu klasöre kopyalayın

### Adım 2: Gereksinimler Dosyası Oluşturma
Aynı klasörde `requirements.txt` adında yeni bir metin belgesi oluşturun ve **aşağıdaki içeriği tam olarak kopyalayın**:

```txt
numpy==1.24.3
opencv-python==4.8.1.78
PyQt6==6.6.0
mss==9.0.1
faiss-cpu==1.7.4
scikit-learn==1.3.2
insightface==0.7.3
```

### Adım 3: Ek Klasörleri Oluşturma
Aynı klasörde `captured` adında yeni bir klasör oluşturun (uygulama buraya yakalanan resimleri kaydedecek).

---

## 🏗️ Sanal Ortam Oluşturma

Sanal ortam, projenizin bağımlılıklarını sisteminizden izole eder ve paket çakışmalarını önler.

### Adım 1: Sanal Ortam Oluşturma
1. Komut İstemi'ni açın ve proje klasörünüze gidin:
```bash
cd C:\Users\KullaniciAdi\Desktop\ScreenFaceSearch
```
(Yol kendi konumunuza göre değiştirin)

2. Sanal ortamı oluşturun:
```bash
python -m venv venv
```

### Adım 2: Sanal Ortamı Etkinleştirme
1. Sanal ortamı etkinleştirin:
```bash
venv\Scripts\activate
```
Başarılı olduğunda komut satırınızın başında `(venv)` göreceksiniz.

---

## 📦 Python Kütüphanelerinin Kurulumu

### Adım 1: pip'i Güncelleme
Sanal ortam etkinken şu komutu çalıştırın:
```bash
python -m pip install --upgrade pip
```

### Adım 2: Temel Bağımlılıkları Kurma
Önce bazı temel kütüphaneleri kurun:
```bash
pip install wheel setuptools
```

### Adım 3: OpenCV Kurulumu
```bash
pip install opencv-python==4.8.1.78
```

### Adım 4: PyQt6 Kurulumu
```bash
pip install PyQt6==6.6.0
```

### Adım 5: Diğer Bağımlılıklar
```bash
pip install mss==9.0.1
pip install scikit-learn==1.3.2
pip install numpy==1.24.3
```

### Adım 6: FAISS Kurulumu
Bu kütüphane vektör araması için kullanılır:
```bash
pip install faiss-cpu==1.7.4
```

### Adım 7: InsightFace Kurulumu (EN ÖNEMLİ ADIM)
Bu adımda C++ derleyicisi gerekebilir. Eğer Visual Studio Build Tools'u doğru kurduysanız sorun yaşamazsınız:
```bash
pip install insightface==0.7.3
```

### Alternatif: Tüm Paketleri Tek Komutla Kurma
Eğer adım adım kurulumda sorun yaşamazsanız, tek komutla da kurabilirsiniz:
```bash
pip install -r requirements.txt
```

---

## 🚀 Uygulamayı Çalıştırma

### Adım 1: Model Dosyalarını İndirme
İlk çalıştırmada insightface otomatik olarak model dosyalarını indirecektir (~200 MB). İnternet bağlantınızın olduğundan emin olun.

### Adım 2: Uygulamayı Başlatma
Sanal ortam etkinken ve proje klasöründe iken:
```bash
python screen_face_searcher.py
```

### Adım 3: İlk Kullanım
1. Uygulama açıldığında "Hedef Ekle" butonuna tıklayın
2. Aranacak kişinin resimlerini seçin (birden fazla seçebilirsiniz)
3. "BAŞLAT" butonuna tıklayarak taramayı başlatın

---

## 🐛 Sorun Giderme

### Sorun 1: "Microsoft Visual C++ 14.0 or greater is required"
**Çözüm:**
1. Visual Studio Build Tools'u yeniden yükleyin
2. Bilgisayarınızı yeniden başlatın
3. Şu komutu deneyin:
```bash
pip install --upgrade setuptools
```

### Sorun 2: "DLL load failed"
**Çözüm:**
1. Visual C++ Redistributable'ı indirip kurun:
   - [https://aka.ms/vs/17/release/vc_redist.x64.exe](https://aka.ms/vs/17/release/vc_redist.x64.exe)
2. Bilgisayarı yeniden başlatın

### Sorun 3: PyQt6 ile ilgili hatalar
**Çözüm:**
PyQt6'yı tamamen kaldırıp yeniden kurun:
```bash
pip uninstall PyQt6 PyQt6-sip PyQt6-Qt6 -y
pip install PyQt6==6.6.0
```

### Sorun 4: FAISS kurulum hatası
**Çözüm:**
FAISS'ın önceki bir sürümünü deneyin:
```bash
pip uninstall faiss-cpu -y
pip install faiss-cpu==1.7.2
```

### Sorun 5: InsightFace model indirme hatası
**Çözüm:**
1. İnternet bağlantınızı kontrol edin
2. Manuel olarak modeli indirip uygun klasöre yerleştirin:
   - Modeller şuraya indirilir: `C:\Users\KullanıcıAdı\.insightface\models\`

---

## 📝 Ek Bilgiler

### Performans İpuçları:
1. **Daha hızlı tarama için:** `screen_face_searcher.py` dosyasındaki `scale` değerini 0.3'e düşürün (satır ~115)
2. **Daha az CPU kullanımı için:** `time.sleep(0.03 - elapsed)` değerini `time.sleep(0.05 - elapsed)` olarak değiştirin

### Güvenlik Notları:
1. Uygulama sadece ekran görüntüsü alır ve işler, internet'e veri göndermez
2. Yakalanan resimler sadece sizin belirlediğiniz klasörde saklanır
3. Uygulamayı kullanırken gizlilik yasalarına uyduğunuzdan emin olun

### Güncelleme:
Uygulamayı güncellemek için:
1. Sanal ortamı etkinleştirin
2. Tüm paketleri güncelleyin:
```bash
pip install --upgrade -r requirements.txt
```

---

## 📞 Destek

Sorun yaşarsanız şu adımları izleyin:

1. Hata mesajını tam olarak not alın
2. Python ve pip versiyonlarınızı kontrol edin
3. Visual Studio Build Tools'un kurulu olduğunu doğrulayın
4. Tüm kurulum adımlarını tekrar kontrol edin

---

**Önemli Not:** Bu uygulama eğitim ve kişisel kullanım amaçlıdır. Başkalarının gizlilik haklarına saygı gösterin ve yerel yasalara uygun şekilde kullanın.

Kurulum tamamlandığında uygulama şu şekilde çalışacaktır:
- Ekranınızı gerçek zamanlı olarak tarayacak
- Hedef yüzleri tespit ettiğinde sesli uyarı verecek
- Yakalanan hedefleri 400 saniye boyunca bellekte tutacak
- İstediğiniz resimleri kalıcı olarak kaydetmenize izin verecek

Başarılar! 🎯