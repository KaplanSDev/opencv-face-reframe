# OpenCV Face-Tracking Auto Reframe

Yatay (`16:9`) videolarda **OpenCV Haar Cascade** yüz tespiti kullanarak konuşmacıyı/nesneyi merkezde tutan ve titreşimsiz şekilde dikey (`9:16`) kadraja dönüştüren Python görüntü işleme aracı.

## Özellikler

- **Yüz Tespiti & Odak Seçimi:** `haarcascade_frontalface_default.xml` ile kare bazlı yüz tespiti yapar ve en büyük yüz alanını ana hedef olarak seçer.
- **Ölü Bölge (Deadband) & Üstel Yumuşatma:** Küçük kafa hareketlerinde kameranın titremesini önlemek için deadband eşiği ve `alpha = 0.25` yumuşatma filtresi uygular.
- **Sahne Geçişi Algılama:** Ani konum değişimlerinde (`> %15` yatay sıçrama) gecikmesiz olarak yeni hedefe odaklanır.
- **Sınır Koruma (Boundary Clamping):** Kırpma penceresinin video kenarlarından taşmasını engeller.

## Kurulum ve Kullanım

```bash
pip install -r requirements.txt
python face_reframe.py ornek_video.mp4 -o cikti_9_16.mp4
```

### İsteğe Bağlı Parametreler
- `--smoothing`: Takip yumuşatma katsayısı (varsayılan: `0.25`)
- `--deadband`: Kamera titremesini engelleyen ölü bölge oranı (varsayılan: `0.15`)

## Lisans

[MIT](LICENSE)
