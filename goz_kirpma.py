import cv2
import mediapipe as mp
import numpy as np
import time
import ses

kartlar = [
    {"ekran": "Su", "ses": "Su istiyorum"},
    {"ekran": "Agrim var", "ses": "Ağrım var"},
    {"ekran": "Yardim", "ses": "Yardım çağırın"},
    {"ekran": "Evet", "ses": "Evet"},
    {"ekran": "Hayir", "ses": "Hayır"},
    {"ekran": "Yemek", "ses": "Yemek istiyorum"},
]
yardim_indeks = 2
kalibrasyon_suresi = 3    
refleks_suresi = 0.15   
bekleme_suresi = 1.5
acil_durum_suresi = 5
tarama_suresi = 3.0
secim_suresi = 0.6

#gozdeki 6 nokta
sol_goz = [33, 160, 158, 133, 153, 144]
sag_goz = [362, 385, 387, 263, 373, 380]

#Göz takibi ve ear hesabı
class GozTakip():
    def __init__(self):
        self.esik = 0.00 #baslangıç değer. sonrasında yeni eşik değer belirliyoruz.
        self.kalibrasyon_degerleri = []

    def mesafe(self, a, b): #iki nokta arasındaki uzaklık
        return np.linalg.norm(np.array(a) - np.array(b))

    def ear_hesapla(self, noktalar): #göz açıklık oranı (dikey açıklık/yatay genişlik)
        p1, p2, p3, p4, p5, p6 = noktalar #gözün noktaları
        dikey1 = self.mesafe(p2, p6)
        dikey2 = self.mesafe(p3, p5)
        yatay = self.mesafe(p1, p4)
        return (dikey1 + dikey2) / (2 * yatay)

    def kalibrasyon_ekle(self, ear):
        self.kalibrasyon_degerleri.append(ear)

    def kalibrasyonu_bitir(self): #değer varsa bu değerlerin ortalamasını alıp yeni eşik değeri olarak hesaplıyoruz.
        if len(self.kalibrasyon_degerleri) > 0:
            ortalama = sum(self.kalibrasyon_degerleri) / len(self.kalibrasyon_degerleri)
            self.esik = round(ortalama * 0.70, 2)
        return self.esik

    def kapali_mi(self, ear):
        return ear < self.esik

#değişkenler
pencere = "Goz Kirpma Iletisim Asistani"
goz = GozTakip()
ses.baslat()
kamera = cv2.VideoCapture(0)

kalibrasyon_basladi = time.time()
kalibrasyon_bitti = False
secili_indeks = 0
son_tarama_zamani = time.time()
goz_kapandi_zaman = None
son_secim_zamani = 0
secilen_kart = -1
acil_durum_baslangic = 0
son_alarm_zamani = 0

with mp.solutions.face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=True) as face_mesh:
    while True:
        ret, frame = kamera.read()
        if not ret:
            print("Kameradan görüntü alınamadı.")
            break

        frame = cv2.flip(frame, 1) #görüntüyü yatay çevirir, ayna görevi görür.
        h, w, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        sonuc = face_mesh.process(rgb)
        simdi = time.time()

        #ear hesaplama
        ear = None
        if sonuc.multi_face_landmarks: #yüz buldu mu?
            yuz = sonuc.multi_face_landmarks[0]
            sol_noktalar = []
            sag_noktalar = []
            for i in sol_goz: #gözdeki noktalarda gezinti
                lm = yuz.landmark[i]
                sol_noktalar.append((int(lm.x * w), int(lm.y * h)))
            for i in sag_goz:
                lm = yuz.landmark[i]
                sag_noktalar.append((int(lm.x * w), int(lm.y * h)))
            #İki gözden daha kapalı olanın değeri alınır
            ear = min(goz.ear_hesapla(sol_noktalar), goz.ear_hesapla(sag_noktalar))
            #Göz noktalarını kamera görüntüsünde çizdik
            for nokta in sol_noktalar + sag_noktalar:
                cv2.circle(frame, nokta, 2, (0, 200, 0), -1)

        #kalibrasyon işlemi
        if not kalibrasyon_bitti:
            if ear is not None:
                goz.kalibrasyon_ekle(ear)
            if simdi - kalibrasyon_basladi >= kalibrasyon_suresi:
                goz.kalibrasyonu_bitir()
                kalibrasyon_bitti = True
                son_tarama_zamani = simdi
                print("Kalibrasyon tamamlandı")

        #göz kırpma işlemi
        kapali = False
        kapali_sure = 0
        if kalibrasyon_bitti and ear is not None:
            kapali = goz.kapali_mi(ear)
            if kapali:
                if goz_kapandi_zaman is None:
                    goz_kapandi_zaman = simdi
                kapali_sure = simdi - goz_kapandi_zaman

                #Göz uzun kapalı kaldığında, bekleme süresi geçtiyse kapandıysa seçim olur.
                if kapali_sure >= secim_suresi and simdi - son_secim_zamani > bekleme_suresi and goz_kapandi_zaman > son_secim_zamani:
                    son_secim_zamani = simdi
                    secilen_kart = secili_indeks
                    metin = kartlar[secili_indeks]["ses"]
                    ses.bip_cal(1200, 120)
                    ses.sesli_oku(metin)
                    if secili_indeks == yardim_indeks:
                        acil_durum_baslangic = simdi
                        son_alarm_zamani = 0
            else:
                goz_kapandi_zaman = None

        #kartların üzerinde geçiş
        if kalibrasyon_bitti and not kapali:
            if simdi - son_tarama_zamani >= tarama_suresi:
                secili_indeks += 1
                if secili_indeks == len(kartlar):
                    secili_indeks = 0
                son_tarama_zamani = simdi

        #arka plan
        ekran = np.full((620, 1100, 3), (60, 35, 20), dtype=np.uint8) 

        #kartlar
        kart_genislik = 200
        kart_yukseklik = 140
        for i in range(len(kartlar)):
            satir = i // 3
            sutun = i % 3
            x1 = 30 + sutun * (kart_genislik + 20)
            y1 = 80 + satir * (kart_yukseklik + 20)
            x2 = x1 + kart_genislik
            y2 = y1 + kart_yukseklik

            #Kart ve yazı rengi
            renk = (110, 75, 45)
            yazi_renk = (255, 255, 255)
            if i == secili_indeks and kalibrasyon_bitti:
                renk = (245, 245, 245)   #taramanın üzerinde olduğu kart beyaz olur
                yazi_renk = (60, 35, 20) #beyaz kartta yazı koyu olur
            if i == secilen_kart and simdi - son_secim_zamani < 2:
                renk = (0, 200, 0)       #seçilen kart 2 saniye yeşil yanar
                yazi_renk = (255, 255, 255)
            cv2.rectangle(ekran, (x1, y1), (x2, y2), renk, -1)

            #yazıyı kartın ortasına yazma
            yazi = kartlar[i]["ekran"]
            boyut = cv2.getTextSize(yazi, cv2.FONT_HERSHEY_DUPLEX, 0.9, 2)[0]
            yazi_x = x1 + (kart_genislik - boyut[0]) // 2
            yazi_y = y1 + (kart_yukseklik + boyut[1]) // 2
            cv2.putText(ekran, yazi, (yazi_x, yazi_y), cv2.FONT_HERSHEY_DUPLEX, 0.9, yazi_renk, 2)

        #kameranın konumu
        kamera_boyut = cv2.resize(frame, (320, 240)) #küçülttük
        ekran[80:320, 750:1070] = kamera_boyut #sağ üste yerleştirdik

        #ekrandaki yazılar
        cv2.putText(ekran, "Goz Kirpma Iletisim Asistani", (30, 45),
                    cv2.FONT_HERSHEY_DUPLEX, 0.75, (255, 255, 255), 2)

        if ear is None:
            durum = "Kamera bekleniyor"
            durum_renk = (0, 0, 255)
        elif kapali:
            durum = "Goz kapali"
            durum_renk = (0, 0, 255)
        else:
            durum = "Goz acik"
            durum_renk = (0, 200, 0)
        cv2.putText(ekran, durum, (750, 360), cv2.FONT_HERSHEY_DUPLEX, 0.9, durum_renk, 2)

        #ilerleme çubuğu
        cv2.rectangle(ekran, (750, 380), (1070, 405), (255, 255, 255), 1)
        if kapali_sure > refleks_suresi:
            oran = min(kapali_sure / secim_suresi, 1)
            cv2.rectangle(ekran, (750, 380), (750 + int(320 * oran), 405), (0, 200, 0), -1)

        cv2.putText(ekran, "Esc: cikis   k: yeniden kalibrasyon", (30, 415),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

        #kalibrasyon mesajı
        if not kalibrasyon_bitti:
            kalan = kalibrasyon_suresi - (simdi - kalibrasyon_basladi)
            cv2.rectangle(ekran, (30, 500), (720, 600), (110, 75, 45), -1)
            cv2.putText(ekran, f"Kalibrasyon: Gozlerinizi acik tutun ({kalan:.1f})",
                        (45, 560), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)

        #acil durum uyarı
        if simdi - acil_durum_baslangic < acil_durum_suresi:
            if int(simdi * 4) % 2 == 0:
                cv2.rectangle(ekran, (0, 0), (1099, 619), (0, 0, 255), 20)
            cv2.rectangle(ekran, (30, 500), (720, 600), (0, 0, 255), -1)
            cv2.putText(ekran, "Acil Durum, hasta yardim istiyor.", (50, 562),
                        cv2.FONT_HERSHEY_DUPLEX, 0.9, (255, 255, 255), 2)
            if simdi - son_alarm_zamani > 2:
                ses.bip_cal(1500, 400, 3)
                son_alarm_zamani = simdi

        cv2.imshow(pencere, ekran)

        tus = cv2.waitKey(1) & 0xFF
        if tus == 27: 
            break
        elif tus == ord("k"):
            goz.kalibrasyon_degerleri = []
            kalibrasyon_basladi = time.time()
            kalibrasyon_bitti = False
        #Pencere x ile kapatılırsa da döngüden çık.
        if cv2.getWindowProperty(pencere, cv2.WND_PROP_VISIBLE) < 1:
            break
kamera.release()
cv2.destroyAllWindows()
