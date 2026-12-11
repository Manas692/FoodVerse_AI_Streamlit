import cv2
import tempfile
import os
import base64
from io import BytesIO
from PIL import Image

def extract_video_frames(video_bytes, interval_seconds=3, max_frames=8):
    path = None
    frames = []
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as f:
            f.write(video_bytes)
            path = f.name
        cap = cv2.VideoCapture(path)
        if not cap.isOpened():
            return []
        fps = cap.get(cv2.CAP_PROP_FPS) or 25
        total = cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
        duration = total / fps if fps else 0
        if duration <= 0:
            cap.release()
            return []
        times = [i * interval_seconds for i in range(min(max_frames, int(duration // interval_seconds) + 1))]
        if not times:
            times = [0]
        for sec in times:
            cap.set(cv2.CAP_PROP_POS_MSEC, sec * 1000)
            ok, frame = cap.read()
            if ok:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h,w = frame.shape[:2]
                if max(h,w) > 1000:
                    scale = 1000/max(h,w)
                    frame = cv2.resize(frame, (int(w*scale), int(h*scale)))
                frames.append(Image.fromarray(frame))
        cap.release()
    except Exception:
        return []
    finally:
        if path and os.path.exists(path):
            os.remove(path)
    return frames

def image_to_data_url(image):
    buf = BytesIO()
    image.save(buf, format="JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
