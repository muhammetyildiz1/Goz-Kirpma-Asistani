# Göz Kırpma İletişim Asistanı

Ellerini kullanamayan ve konuşamayan (ALS, ağır felç vb.) bireylerin, yalnızca **bilinçli göz kırpma** ile temel ihtiyaçlarını seçip sesli olarak ifade edebilmesini sağlayan bir Python uygulaması.

Python Programlama dersi final projesi olarak hazırlanmıştır.

## Nasıl Çalışır?

1. **Yüz ve göz tespiti:** MediaPipe Face Mesh, kamera görüntüsündeki yüzde 478 nokta bulur. Her gözden 6 nokta alınır.
2. **EAR (Göz Açıklık Oranı):** Bu noktalardan gözün yüksekliği / genişliği oranı hesaplanır. Göz açıkken bu değer yaklaşık 0.25–0.30, kapalıyken 0.05'in altındadır.
   `EAR = (|p2-p6| + |p3-p5|) / (2 * |p1-p4|)`
3. **Kalibrasyon:** Program açıldığında ilk 3 saniye kullanıcının açık gözü ölçülür, ortalamanın %70'i eşik değeri olarak belirlenir. Böylece farklı göz yapıları ve ışık koşullarına uyum sağlanır.
4. **Tarama:** Ekrandaki 6 kart (Su, Ağrım var, Yardım, Evet, Hayır, Yemek) üzerinde vurgu her 3 saniyede bir sonraki karta geçer.
5. **Seçim:** Kullanıcı gözünü **en az 0.6 saniye** kapalı tutarsa vurgulanan kart seçilir. Normal (refleks) göz kırpmaları bu süreden kısa olduğu için seçim sayılmaz.
6. **Sesli çıktı:** Seçilen ifade Windows'un Türkçe sesiyle (Microsoft Tolga) okunur.
7. **Acil durum:** "Yardım" kartı seçildiğinde ekranda yanıp sönen kırmızı uyarı çıkar ve alarm sesi çalar.

## Dosyalar

| Dosya | Açıklama |
|---|---|
| `goz_kirpma.py` | Ana program: kamera, EAR hesabı, kalibrasyon, tarama, seçim ve ekran |
| `ses.py` | Ses modülü: Türkçe seslendirme ve bip sesleri |

## Gereksinimler

- Windows 10 / 11
- Python 3.9 – 3.12 (3.11 ile test edildi)
- Webcam
- Windows'ta Türkçe konuşma paketi (Ayarlar > Zaman ve dil > Konuşma > Microsoft Tolga)

## Kurulum

```bash
pip install opencv-python mediapipe==0.10.21 numpy
```

> Not: `mp.solutions.face_mesh` yeni MediaPipe sürümlerinde (0.10.30 ve sonrası) kaldırıldığı için 0.10.21 sürümü kullanılmalıdır.

## Kullanım

```bash
python goz_kirpma.py
```

- Program açılınca **ilk 3 saniye gözlerinizi açık tutun** (kalibrasyon).
- Seçmek istediğiniz kart vurgulandığında gözünüzü kısa bir süre kapalı tutun.

| Tuş | İşlev |
|---|---|
| `Esc` | Programdan çıkış |
| `k` | Yeniden kalibrasyon |

## Kullanılan Kütüphaneler

- **OpenCV:** Kamera görüntüsü alma ve ekran çizimi
- **MediaPipe:** Yüz ve göz noktalarının tespiti
- **NumPy:** Mesafe hesabı ve ekran tuvali
- **winsound / PowerShell:** Bip sesleri ve Türkçe seslendirme

## Kaynak

EAR yöntemi: T. Soukupová, J. Čech, *"Real-Time Eye Blink Detection using Facial Landmarks"*, 2016.
