import argparse
import os
import cv2
import numpy as np


def bolge_maskesi_uygula(kenar_goruntusu):
    yukseklik, genislik = kenar_goruntusu.shape[:2]
    maske = np.zeros_like(kenar_goruntusu)

    yamuk = np.array(
        [
            [
                (int(genislik * 0.08), yukseklik),
                (int(genislik * 0.42), int(yukseklik * 0.60)),
                (int(genislik * 0.58), int(yukseklik * 0.60)),
                (int(genislik * 0.92), yukseklik),
            ]
        ],
        dtype=np.int32,
    )

    cv2.fillPoly(maske, yamuk, 255)
    maskelenmis = cv2.bitwise_and(kenar_goruntusu, maske)
    return maskelenmis, yamuk


def seritleri_ciz(frame, cizgiler):
    cizgi_katmani = np.zeros_like(frame)

    if cizgiler is not None:
        for x1, y1, x2, y2 in cizgiler.reshape(-1, 4):
            if x2 == x1:
                continue
            egim = abs((y2 - y1) / (x2 - x1))
            if egim < 0.35:
                continue
            cv2.line(cizgi_katmani, (x1, y1), (x2, y2), (0, 255, 0), 5)

    return cv2.addWeighted(frame, 0.85, cizgi_katmani, 1.0, 0)


def kare_serit_tespiti(frame, canny_alt=50, canny_ust=150):
    gri = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    bulanik = cv2.GaussianBlur(gri, (5, 5), 0)
    kenarlar = cv2.Canny(bulanik, canny_alt, canny_ust)
    maskelenmis, _ = bolge_maskesi_uygula(kenarlar)

    cizgiler = cv2.HoughLinesP(
        maskelenmis,
        rho=1,
        theta=np.pi / 180,
        threshold=40,
        minLineLength=40,
        maxLineGap=100,
    )

    sonuc = seritleri_ciz(frame, cizgiler)
    return sonuc, maskelenmis


def _bos_geri_cagirma(_deger):
    pass


def video_serit_tespiti(
    giris_yolu,
    cikis_yolu,
    canny_alt=50,
    canny_ust=150,
    goster=True,
):
    cikis_klasoru = os.path.dirname(cikis_yolu)
    if cikis_klasoru:
        os.makedirs(cikis_klasoru, exist_ok=True)

    cap = cv2.VideoCapture(giris_yolu)
    if not cap.isOpened():
        print(f"Hata: '{giris_yolu}' videosu acilamadi.")
        return

    genislik = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    yukseklik = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(cikis_yolu, fourcc, fps, (genislik, yukseklik))

    pencere_adi = "Serit Tespiti (Cikis icin 'q')"
    if goster:
        cv2.namedWindow(pencere_adi)
        cv2.createTrackbar("Canny Alt", pencere_adi, canny_alt, 255, _bos_geri_cagirma)
        cv2.createTrackbar("Canny Ust", pencere_adi, canny_ust, 255, _bos_geri_cagirma)

    kare_no = 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        kare_no += 1

        if goster:
            canny_alt = cv2.getTrackbarPos("Canny Alt", pencere_adi)
            canny_ust = cv2.getTrackbarPos("Canny Ust", pencere_adi)
            if canny_ust <= canny_alt:
                canny_ust = min(canny_alt + 1, 255)

        sonuc, _ = kare_serit_tespiti(frame, canny_alt=canny_alt, canny_ust=canny_ust)

        cv2.putText(
            sonuc,
            f"Canny: {canny_alt}-{canny_ust} | Kare: {kare_no}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

        out.write(sonuc)

        if goster:
            cv2.imshow(pencere_adi, sonuc)
            if cv2.waitKey(30) & 0xFF == ord("q"):
                break

    cap.release()
    out.release()
    if goster:
        cv2.destroyAllWindows()
    print(f"Seritli video kaydedildi: {cikis_yolu} (Toplam {kare_no} kare)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Hafta 3 - Serit Tespiti")
    parser.add_argument(
        "--giris",
        default="Medya/surus_videosu.mp4",
        help="Giris surus videosu yolu (varsayilan: Medya/surus_videosu.mp4)",
    )
    parser.add_argument(
        "--cikis",
        default="ciktilar/seritli_video.mp4",
        help="Cikis videosu yolu (varsayilan: ciktilar/seritli_video.mp4)",
    )
    parser.add_argument("--canny-alt", type=int, default=50, help="Canny alt esigi")
    parser.add_argument("--canny-ust", type=int, default=150, help="Canny ust esigi")
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Pencere acmadan videoyu isleyip kaydet",
    )
    args = parser.parse_args()

    video_serit_tespiti(
        args.giris,
        args.cikis,
        canny_alt=args.canny_alt,
        canny_ust=args.canny_ust,
        goster=not args.headless,
    )
