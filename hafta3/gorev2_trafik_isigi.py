import cv2
import numpy as np


def trafik_isigi_rengi_bul(img, min_piksel=50):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # Kirmizi HSV'de iki ucta yer aldigi icin iki ayri aralik tanimlanir
    kirmizi_alt1 = np.array([0, 100, 100])
    kirmizi_ust1 = np.array([10, 255, 255])

    kirmizi_alt2 = np.array([170, 100, 100])
    kirmizi_ust2 = np.array([179, 255, 255])

    # Sari ve Yesil icin HSV alt/ust sinirlari
    sari_alt = np.array([15, 100, 100])
    sari_ust = np.array([35, 255, 255])

    yesil_alt = np.array([40, 70, 70])
    yesil_ust = np.array([90, 255, 255])

    # Maskelerin olusturulmasi
    maske_k1 = cv2.inRange(hsv, kirmizi_alt1, kirmizi_ust1)
    maske_k2 = cv2.inRange(hsv, kirmizi_alt2, kirmizi_ust2)
    maske_kirmizi = cv2.bitwise_or(maske_k1, maske_k2)

    maske_sari = cv2.inRange(hsv, sari_alt, sari_ust)
    maske_yesil = cv2.inRange(hsv, yesil_alt, yesil_ust)

    # Her maskedeki aktif (beyaz) piksel sayisinin hesaplanmasi
    piksel_sayilari = {
        "Kirmizi": cv2.countNonZero(maske_kirmizi),
        "Sari": cv2.countNonZero(maske_sari),
        "Yesil": cv2.countNonZero(maske_yesil),
    }

    en_baskin_renk = max(piksel_sayilari, key=piksel_sayilari.get)

    if piksel_sayilari[en_baskin_renk] < min_piksel:
        return "Bilinmiyor", piksel_sayilari

    return en_baskin_renk, piksel_sayilari


if __name__ == "__main__":
    test_dosyalari = [
        "Medya/kirmizi.jpg",
        "Medya/sari.jpg",
        "Medya/yesil.jpg",
    ]

    for yol in test_dosyalari:
        img = cv2.imread(yol)
        if img is None:
            print(f"Hata: '{yol}' bulunamadi veya okunamadi.")
            continue

        tespit_edilen_renk, sayilar = trafik_isigi_rengi_bul(img)
        print(f"Dosya: {yol} -> Piksel Sayilari: {sayilar} | Sonuc: {tespit_edilen_renk}")

        cv2.putText(
            img,
            f"Renk: {tespit_edilen_renk}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )
        cv2.imshow(f"Test - {yol}", img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()