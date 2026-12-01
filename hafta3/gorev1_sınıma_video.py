import os
import cv2

os.makedirs("ciktilar", exist_ok=True)


def video_isle(giris_yolu, cikis_yolu):
    cap = cv2.VideoCapture(giris_yolu)
    if not cap.isOpened():
        print(f"Hata: '{giris_yolu}' videosu acilamadi.")
        return

    genislik = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    yukseklik = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(cikis_yolu, fourcc, fps, (genislik, yukseklik))

    kare_no = 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        kare_no += 1

        cv2.rectangle(frame, (40, 80), (220, 200), (0, 255, 0), 2)
        cv2.line(frame, (40, 230), (300, 230), (255, 0, 0), 2)
        cv2.circle(frame, (genislik // 2, yukseklik // 2), 50, (0, 0, 255), 2)

        cv2.putText(
            frame,
            f"Kare: {kare_no}",
            (30, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

        out.write(frame)
        cv2.imshow("Isinma - Video (Cikis icin 'q')", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    out.release()
    cv2.destroyAllWindows()
    print(f"Video kaydedildi: {cikis_yolu} (Toplam {kare_no} kare)")


if __name__ == "__main__":
    video_isle("medya/ornek_video.mp4", "ciktilar/cizimli_video.mp4")