# Göz Kırpma İletişim Asistanı

Konuşamayan ve ellerini kullanamayan bireylerin, yalnızca göz kırpma ile ihtiyaçlarını seçip sesli olarak ifade edebilmesini sağlayan bir Python uygulaması. Python dersi final projesidir.

## Nasıl Çalışır?

- Ekrandaki 6 kart (Su, Ağrım var, Yardım, Evet, Hayır, Yemek) sırayla vurgulanır.
- Kullanıcı gözünü yaklaşık 0.6 saniye kapalı tutarsa vurgulanan kart seçilir.
- Seçilen ifade Türkçe olarak sesli okunur.
- Göz kapalılığı, MediaPipe ile bulunan göz noktalarından hesaplanan EAR (göz açıklık oranı) ile ölçülür.

## Kurulum

```bash
pip install opencv-python mediapipe==0.10.21 numpy
```

Python 3.11 ve Windows ile test edilmiştir.

## Kullanım

```bash
python goz_kirpma.py
```

- Açılışta 3 saniye gözlerinizi açık tutun (kalibrasyon).
- `Esc`: çıkış, `k`: yeniden kalibrasyon
