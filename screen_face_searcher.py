import sys
import os
import time
import math
import struct
import wave
import cv2
import numpy as np
import faiss
from mss import mss
from sklearn.preprocessing import normalize
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QFileDialog, 
                             QTextEdit, QGroupBox, QTabWidget, QScrollArea, 
                             QFrame, QSizePolicy)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QUrl, QTimer, QSize
from PyQt6.QtGui import QImage, QPixmap, QIcon, QFont
from PyQt6.QtMultimedia import QSoundEffect
import insightface

# --- AYARLAR ---
THRESHOLD = 0.45          # Benzerlik eşiği
COOLDOWN = 2.0            # Aynı kişi için tekrar alarm süresi
MEMORY_DURATION = 400     # Bellekte tutma süresi (Saniye)

# --- SES OLUŞTURUCU ---
def create_beep_file(filename="alert_sound.wav"):
    if os.path.exists(filename): return
    sample_rate = 44100
    duration = 0.4
    frequency = 900.0
    n_samples = int(sample_rate * duration)
    with wave.open(filename, 'w') as obj:
        obj.setnchannels(1)
        obj.setsampwidth(2)
        obj.setframerate(sample_rate)
        for i in range(n_samples):
            value = int(32767.0 * 0.5 * math.sin(2.0 * math.pi * frequency * i / sample_rate))
            data = struct.pack('<h', value)
            obj.writeframesraw(data)

create_beep_file()

# --- ÖZEL HUD ÇİZİM FONKSİYONU ---
def draw_high_tech_hud(img, bbox, score):
    """
    OpenCV kullanarak yüksek kaliteli, yarı saydam ve şık bir arayüz çizer.
    """
    x1, y1, x2, y2 = bbox.astype(int)
    w, h = x2 - x1, y2 - y1
    
    # Renkler (BGR formatı)
    neon_green = (50, 255, 50)  
    dark_bg = (0, 40, 0)
    
    # 1. Yarı Saydam Arka Plan (Köşeler İçin)
    overlay = img.copy()
    
    # Çerçeve Kalınlığı ve Uzunluğu
    t = 2 # Kalınlık
    l = int(w / 5) # Köşe uzunluğu
    
    # Köşeleri Çiz (Sol Üst, Sağ Üst, Sol Alt, Sağ Alt)
    # Sol Üst
    cv2.line(img, (x1, y1), (x1 + l, y1), neon_green, t, cv2.LINE_AA)
    cv2.line(img, (x1, y1), (x1, y1 + l), neon_green, t, cv2.LINE_AA)
    # Sağ Üst
    cv2.line(img, (x2, y1), (x2 - l, y1), neon_green, t, cv2.LINE_AA)
    cv2.line(img, (x2, y1), (x2, y1 + l), neon_green, t, cv2.LINE_AA)
    # Sol Alt
    cv2.line(img, (x1, y2), (x1 + l, y2), neon_green, t, cv2.LINE_AA)
    cv2.line(img, (x1, y2), (x1, y2 - l), neon_green, t, cv2.LINE_AA)
    # Sağ Alt
    cv2.line(img, (x2, y2), (x2 - l, y2), neon_green, t, cv2.LINE_AA)
    cv2.line(img, (x2, y2), (x2, y2 - l), neon_green, t, cv2.LINE_AA)

    # 2. Bilgi Kutusu (Text Box)
    text = f"TARGET ID: MATCH %{int(score*100)}"
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.6
    font_thickness = 1
    
    (text_w, text_h), baseline = cv2.getTextSize(text, font, font_scale, font_thickness)
    
    # Kutu Pozisyonu (Yüzün üstüne, ortalı)
    box_x1 = x1 + (w - text_w) // 2 - 10
    box_y1 = y1 - 35
    box_x2 = box_x1 + text_w + 20
    box_y2 = box_y1 + text_h + 20
    
    # Ekran dışına taşarsa aşağı al
    if box_y1 < 0:
        box_y1 = y2 + 10
        box_y2 = box_y1 + text_h + 20
        
    # Yarı saydam siyah kutu
    cv2.rectangle(overlay, (box_x1, box_y1), (box_x2, box_y2), dark_bg, -1)
    
    # Saydamlığı uygula
    alpha = 0.7
    cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0, img)
    
    # Kutunun etrafına ince yeşil çerçeve
    cv2.rectangle(img, (box_x1, box_y1), (box_x2, box_y2), neon_green, 1, cv2.LINE_AA)
    
    # 3. Bağlantı Çizgisi (Kutudan yüze küçük bir "pin")
    pin_start_y = box_y2 if box_y1 < y1 else box_y1
    target_y = y1 if box_y1 < y1 else y2
    
    cv2.line(img, (x1 + w//2, pin_start_y), (x1 + w//2, target_y), neon_green, 1, cv2.LINE_AA)
    cv2.circle(img, (x1 + w//2, target_y), 3, neon_green, -1, cv2.LINE_AA)
    
    # 4. Yazıyı Yaz
    text_x = box_x1 + 10
    text_y = box_y1 + text_h + 10
    cv2.putText(img, text, (text_x, text_y), font, font_scale, (255, 255, 255), font_thickness, cv2.LINE_AA)

# --- İŞÇİ THREAD (ARKA PLAN) ---
class FaceWorker(QThread):
    frame_signal = pyqtSignal(QImage)         # Canlı yayın için
    capture_signal = pyqtSignal(np.ndarray, float) # Yakalanan hedef için (Resim, Skor)
    log_signal = pyqtSignal(str)
    
    def __init__(self, model, index):
        super().__init__()
        self.model = model
        self.index = index
        self.running = True
        self.last_match_time = 0

    def run(self):
        self.log_signal.emit("Tarama başlatıldı...")
        with mss() as sct:
            monitor = sct.monitors[1]
            
            while self.running:
                start_time = time.time()
                try:
                    # Ekranı Al
                    screenshot = sct.grab(monitor)
                    img_bgra = np.array(screenshot)
                    
                    # İşleme kopyası (Detection)
                    detect_frame = cv2.cvtColor(img_bgra, cv2.COLOR_BGRA2BGR)
                    
                    # Görüntüleme kopyası (RGB)
                    display_frame = cv2.cvtColor(img_bgra, cv2.COLOR_BGRA2RGB)
                    
                    # Performans optimizasyonu (Detection küçük resimde yapılır)
                    scale = 0.5
                    small_frame = cv2.resize(detect_frame, (0, 0), fx=scale, fy=scale)
                    
                    faces = self.model.get(small_frame)
                    
                    for face in faces:
                        if self.index.ntotal == 0: break
                        
                        emb = face.embedding.reshape(1, -1)
                        normalize(emb, norm='l2', copy=False)
                        
                        sims, ids = self.index.search(emb, 1)
                        score = sims[0][0]
                        
                        if score > THRESHOLD:
                            real_bbox = face.bbox / scale
                            current_time = time.time()
                            
                            # HUD Çiz (Ekranda görünsün diye display_frame üzerine)
                            draw_high_tech_hud(display_frame, real_bbox, score)
                            
                            # Yakalama Mantığı (Sadece Cooldown bittiyse)
                            if (current_time - self.last_match_time) > COOLDOWN:
                                # Kaydedilecek/Listelenecek resim (HUD Çizilmiş Hali)
                                # OpenCV BGR formatında resim gönderiyoruz sinyal ile
                                captured_bgr = cv2.cvtColor(display_frame, cv2.COLOR_RGB2BGR)
                                self.capture_signal.emit(captured_bgr, score)
                                self.last_match_time = current_time
                    
                    # Canlı Yayını Güncelle
                    h, w, ch = display_frame.shape
                    bytes_per_line = ch * w
                    qt_img = QImage(display_frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
                    qt_img_scaled = qt_img.scaled(800, 450, Qt.AspectRatioMode.KeepAspectRatio)
                    self.frame_signal.emit(qt_img_scaled)
                    
                    # FPS Limitleme
                    elapsed = time.time() - start_time
                    if elapsed < 0.03: time.sleep(0.03 - elapsed)
                        
                except Exception as e:
                    self.log_signal.emit(f"Hata: {e}")
                    time.sleep(1)

    def stop(self):
        self.running = False
        self.wait()

# --- HEDEF KARTI WIDGET'I (LİSTEDEKİ HER BİR ELEMAN) ---
class TargetWidget(QFrame):
    delete_requested = pyqtSignal(object) # Kendini silmesi için sinyal

    def __init__(self, cv_image, score, timestamp):
        super().__init__()
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet("background-color: #222; border: 1px solid #444; border-radius: 8px;")
        self.cv_image = cv_image # Orijinal cv2 resmi (kaydetmek için)
        self.timestamp = timestamp
        self.score = score
        
        layout = QHBoxLayout(self)
        
        # 1. Küçük Resim (Thumbnail)
        # CV2 (BGR) -> QPixmap (RGB)
        img_rgb = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
        h, w, ch = img_rgb.shape
        bytes_per_line = ch * w
        qimg = QImage(img_rgb.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(qimg).scaled(160, 90, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        
        lbl_img = QLabel()
        lbl_img.setPixmap(pixmap)
        lbl_img.setStyleSheet("border: 1px solid #00ff00;")
        layout.addWidget(lbl_img)
        
        # 2. Bilgi
        info_layout = QVBoxLayout()
        time_str = time.strftime("%H:%M:%S", time.localtime(timestamp))
        lbl_info = QLabel(f"ZAMAN: {time_str}\nSKOR: %{int(score*100)}\nDURUM: TESPİT EDİLDİ")
        lbl_info.setStyleSheet("color: #00ff00; font-weight: bold; font-family: Consolas; border: none;")
        
        self.lbl_timer = QLabel(f"Bellek Süresi: {MEMORY_DURATION}sn")
        self.lbl_timer.setStyleSheet("color: #aaa; font-size: 10px; border: none;")
        
        info_layout.addWidget(lbl_info)
        info_layout.addWidget(self.lbl_timer)
        layout.addLayout(info_layout)
        
        # 3. Butonlar
        btn_layout = QVBoxLayout()
        
        btn_save = QPushButton("💾 KAYDET")
        btn_save.setStyleSheet("""
            QPushButton { background-color: #0078d7; color: white; border: none; padding: 5px; }
            QPushButton:hover { background-color: #0099ff; }
        """)
        btn_save.clicked.connect(self.save_image)
        
        btn_del = QPushButton("❌ SİL")
        btn_del.setStyleSheet("""
            QPushButton { background-color: #d70000; color: white; border: none; padding: 5px; }
            QPushButton:hover { background-color: #ff3333; }
        """)
        btn_del.clicked.connect(lambda: self.delete_requested.emit(self))
        
        btn_layout.addWidget(btn_save)
        btn_layout.addWidget(btn_del)
        layout.addLayout(btn_layout)

    def save_image(self):
        ts = time.strftime("%Y%m%d_%H%M%S", time.localtime(self.timestamp))
        default_name = f"captured/TARGET_{ts}_MATCH{int(self.score*100)}.jpg"
        
        file_path, _ = QFileDialog.getSaveFileName(self, "Resmi Kaydet", default_name, "Images (*.jpg *.png)")
        if file_path:
            cv2.imwrite(file_path, self.cv_image)
            
    def update_timer(self):
        elapsed = time.time() - self.timestamp
        remaining = int(MEMORY_DURATION - elapsed)
        self.lbl_timer.setText(f"Bellek Silimine: {remaining}sn")
        return remaining <= 0 # Süre bittiyse True döner

# --- ANA PENCERE ---
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ScreenFaceSearch")
        self.setGeometry(100, 100, 1100, 800)
        self.setStyleSheet("""
            QMainWindow, QTabWidget::pane { background-color: #121212; }
            QTabBar::tab {
                background: #222; color: #aaa; padding: 10px 30px; border-top-left-radius: 4px; border-top-right-radius: 4px;
            }
            QTabBar::tab:selected { background: #333; color: #00ff00; border-bottom: 2px solid #00ff00; }
            QLabel { color: white; }
        """)
        
        # Değişkenler
        self.model = None
        self.index = None
        self.worker = None
        self.total_targets = 0
        self.target_widgets = [] # Bellekteki widget listesi

        # Ses Efekti
        self.sound_effect = QSoundEffect()
        self.sound_effect.setSource(QUrl.fromLocalFile(os.path.abspath("alert_sound.wav")))
        self.sound_effect.setVolume(1.0)
        
        # Temizlik Zamanlayıcısı (Her saniye çalışır)
        self.cleaner_timer = QTimer()
        self.cleaner_timer.timeout.connect(self.check_memory_expiry)
        self.cleaner_timer.start(1000)

        self.init_ui()
        self.init_model()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # Sekme Yapısı
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        
        # --- TAB 1: CANLI İZLEME ---
        self.tab_live = QWidget()
        self.setup_live_tab()
        self.tabs.addTab(self.tab_live, "📡 CANLI İZLEME")
        
        # --- TAB 2: YAKALANANLAR ---
        self.tab_captured = QWidget()
        self.setup_captured_tab()
        self.tabs.addTab(self.tab_captured, "🎯 YAKALANAN HEDEFLER")

        # --- LOG PANELİ (ALTTA) ---
        self.log_box = QTextEdit()
        self.log_box.setMaximumHeight(100)
        self.log_box.setReadOnly(True)
        self.log_box.setStyleSheet("background-color: #000; color: #0f0; font-family: Consolas; border: 1px solid #333;")
        main_layout.addWidget(self.log_box)

    def setup_live_tab(self):
        layout = QHBoxLayout(self.tab_live)
        
        # Video Alanı
        vid_frame = QFrame()
        vid_frame.setStyleSheet("background-color: black; border: 2px solid #333;")
        vid_layout = QVBoxLayout(vid_frame)
        
        self.video_label = QLabel("SİSTEM HAZIR BEKLİYOR...")
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setStyleSheet("color: #555; font-size: 20px;")
        vid_layout.addWidget(self.video_label)
        
        layout.addWidget(vid_frame, stretch=3)
        
        # Kontrol Paneli
        ctrl_panel = QFrame()
        ctrl_panel.setStyleSheet("background-color: #1a1a1a; border-radius: 10px;")
        ctrl_layout = QVBoxLayout(ctrl_panel)
        
        lbl_title = QLabel("KONTROL MERKEZİ")
        lbl_title.setStyleSheet("font-weight: bold; font-size: 16px; color: #00ff00; margin-bottom: 10px;")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        btn_add = QPushButton("Hedef Ekle")
        btn_add.clicked.connect(self.add_target_files)
        btn_add.setStyleSheet("background-color: #333; padding: 10px; color: white;")
        
        self.btn_start = QPushButton("BAŞLAT")
        self.btn_start.clicked.connect(self.start_system)
        self.btn_start.setStyleSheet("background-color: #006400; padding: 15px; font-weight: bold; color: white;")
        
        self.btn_stop = QPushButton("DURDUR")
        self.btn_stop.clicked.connect(self.stop_system)
        self.btn_stop.setStyleSheet("background-color: #8b0000; padding: 15px; font-weight: bold; color: white;")
        self.btn_stop.setEnabled(False)
        
        self.lbl_stats = QLabel("Hedefler: 0")
        
        ctrl_layout.addWidget(lbl_title)
        ctrl_layout.addWidget(btn_add)
        ctrl_layout.addSpacing(10)
        ctrl_layout.addWidget(self.btn_start)
        ctrl_layout.addWidget(self.btn_stop)
        ctrl_layout.addSpacing(20)
        ctrl_layout.addWidget(self.lbl_stats)
        ctrl_layout.addStretch()
        
        layout.addWidget(ctrl_panel, stretch=1)

    def setup_captured_tab(self):
        layout = QVBoxLayout(self.tab_captured)
        
        info_lbl = QLabel("ⓘ Bu listedeki hedefler 400 saniye sonra otomatik silinir. Kalıcı olması için 'KAYDET' butonunu kullanın.")
        info_lbl.setStyleSheet("color: #888; font-style: italic;")
        layout.addWidget(info_lbl)
        
        # Scroll Area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background-color: #1a1a1a; border: none;")
        
        self.captured_container = QWidget()
        self.captured_layout = QVBoxLayout(self.captured_container)
        self.captured_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        scroll.setWidget(self.captured_container)
        layout.addWidget(scroll)

    def init_model(self):
        self.log("Sistem yükleniyor...")
        QApplication.processEvents()
        try:
            self.model = insightface.app.FaceAnalysis(name='antelopev2')
            self.model.prepare(ctx_id=0, det_size=(640, 640))
            self.index = faiss.IndexFlatIP(512)
            self.log("✅ Sistem Aktif. Hedef veritabanı boş.")
            if not os.path.exists("captured"): os.makedirs("captured")
        except Exception as e:
            self.log(f"❌ HATA: {e}")

    def log(self, msg):
        self.log_box.append(f"[{time.strftime('%H:%M:%S')}] {msg}")

    def add_target_files(self):
        files, _ = QFileDialog.getOpenFileNames(self, "Hedef Seç", "", "Images (*.jpg *.png)")
        if not files: return
        
        count = 0
        for f in files:
            img = cv2.imread(f)
            if img is None: continue
            faces = self.model.get(img)
            if faces:
                emb = faces[0].embedding.reshape(1, -1)
                normalize(emb, norm='l2', copy=False)
                self.index.add(emb)
                count += 1
        
        self.total_targets += count
        self.lbl_stats.setText(f"Hedefler: {self.total_targets}")
        self.log(f"{count} yeni hedef veritabanına eklendi.")

    def start_system(self):
        if self.total_targets == 0:
            self.log("⚠ Uyarı: Önce hedef yüz ekleyin!")
            return
        
        self.worker = FaceWorker(self.model, self.index)
        self.worker.frame_signal.connect(self.update_video)
        self.worker.capture_signal.connect(self.handle_new_capture)
        self.worker.log_signal.connect(self.log)
        self.worker.start()
        
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.log("▶ Tarama Başlatıldı.")

    def stop_system(self):
        if self.worker:
            self.worker.stop()
            self.worker = None
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.video_label.setText("SİSTEM DURDURULDU")
        self.log("⏹ Tarama Durduruldu.")

    def update_video(self, q_img):
        self.video_label.setPixmap(QPixmap.fromImage(q_img))

    def handle_new_capture(self, cv_img, score):
        # Ses çal
        self.sound_effect.play()
        
        # Yeni Widget oluştur
        timestamp = time.time()
        widget = TargetWidget(cv_img, score, timestamp)
        widget.delete_requested.connect(self.remove_capture_widget)
        
        # Listeye ve Ekrana ekle
        self.target_widgets.append(widget)
        self.captured_layout.insertWidget(0, widget) # En üste ekle
        
        # Tab ikonunu güncelle veya kullanıcıyı uyar
        self.tabs.setTabText(1, f"🎯 YAKALANANLAR ({len(self.target_widgets)})")
        
        self.log(f"🚨 HEDEF TESPİT EDİLDİ! Skor: %{int(score*100)}")

    def check_memory_expiry(self):
        # Listeyi tersten dön ki silerken indeks kaymasın
        for widget in reversed(self.target_widgets):
            should_delete = widget.update_timer()
            if should_delete:
                self.log("ℹ Bir kaydın bellek süresi doldu ve silindi.")
                self.remove_capture_widget(widget)

    def remove_capture_widget(self, widget):
        if widget in self.target_widgets:
            self.target_widgets.remove(widget)
            self.captured_layout.removeWidget(widget)
            widget.deleteLater()
            self.tabs.setTabText(1, f"🎯 YAKALANANLAR ({len(self.target_widgets)})")

    def closeEvent(self, event):
        self.stop_system()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())