import os
import cv2

os.makedirs("ciktilar", exist_ok=True)


def resim_isle(giris_yolu, cikis_yolu):
    img = cv2.imread(giris_yolu)
    if img is None:
        print(f"Hata: '{giris_yolu}' bulunamadi veya okunamadi.")
        return

    yukseklik, genislik, _ = img.shape

    cv2.rectangle(img, (50, 50), (250, 180), (0, 255, 0), 3)
    cv2.line(img, (50, 220), (350, 220), (255, 0, 0), 3)
    cv2.circle(img, (genislik // 2, yukseklik // 2), 60, (0, 0, 255), 3)
    cv2.putText(
        img,
        "NeuraVix Hafta 3",
        (50, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (0, 255, 255),
        2,
        cv2.LINE_AA,
    )

    cv2.imwrite(cikis_yolu, img)
    print(f"Resim kaydedildi: {cikis_yolu}")

    cv2.imshow("Isinma - Resim", img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    resim_isle("medya/ornek_resim.jpeg", "ciktilar/cizimli_resim.jpeg")