import argparse
import os
import cv2
from moviepy.editor import VideoFileClip


def reframe_video(input_path: str, output_path: str, smoothing: float = 0.25, deadband_ratio: float = 0.15) -> None:
    """
    Yatay videoyu (16:9) OpenCV Haar Cascade yuz tespiti ile takip ederek
    dikey (9:16) kadraja dinamik olarak kirpar.
    """
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Girdi videosu bulunamadi: {input_path}")

    video = VideoFileClip(input_path)
    target_height = video.h
    target_width = int(target_height * 9 / 16)

    # Codec uyumlulugu icin genislik ve yuksekligi cift sayi yap
    if target_width % 2 != 0:
        target_width += 1
    if target_height % 2 != 0:
        target_height += 1

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    current_center_x = video.w / 2.0
    target_center_x = current_center_x
    prev_face_x = None

    def process_frame(get_frame, t):
        nonlocal current_center_x, target_center_x, prev_face_x
        frame = get_frame(t)

        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)

        if len(faces) > 0:
            # En buyuk alana sahip yuzu ana odak olarak sec
            x, y, w, h = max(faces, key=lambda rect: rect[2] * rect[3])
            face_center_x = x + (w / 2.0)

            if prev_face_x is not None:
                # Ani sahne degisiminde anlik sicrama, normal harekette deadband + yumusatma
                if abs(face_center_x - prev_face_x) > (video.w * deadband_ratio):
                    current_center_x = face_center_x
                    target_center_x = face_center_x
                else:
                    if abs(face_center_x - current_center_x) > (target_width * deadband_ratio):
                        target_center_x = face_center_x
                    current_center_x += (target_center_x - current_center_x) * smoothing
            else:
                current_center_x = face_center_x
                target_center_x = face_center_x

            prev_face_x = face_center_x

        half_w = target_width / 2.0
        x1 = int(current_center_x - half_w)
        x2 = int(current_center_x + half_w)

        # Kadraj sinirlarini video genisligi icinde tut (clamping)
        if x1 < 0:
            x1 = 0
            x2 = target_width
        elif x2 > video.w:
            x2 = video.w
            x1 = video.w - target_width

        return frame[:, x1:x2]

    try:
        processed = video.fl(process_frame)
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        processed.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac",
            preset="fast",
        )
    finally:
        video.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="OpenCV ile yuz takipli otomatik 9:16 kadrajlama")
    parser.add_argument("input", help="Kaynak video dosyasi yolu")
    parser.add_argument("-o", "--output", default="output_vertical.mp4", help="Cikti video dosyasi yolu")
    parser.add_argument("--smoothing", type=float, default=0.25, help="Kamera takip yumusatma katsayisi (0-1)")
    parser.add_argument("--deadband", type=float, default=0.15, help="Titremeyi onleyen olu bolge orani")
    args = parser.parse_args()

    reframe_video(args.input, args.output, smoothing=args.smoothing, deadband_ratio=args.deadband)
