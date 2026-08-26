import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision 
import os
import urllib.request
import serial
import time

# ====================== MEDIAPIPE ======================
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='hand_landmarker.task'),
    running_mode=VisionRunningMode.IMAGE,
    num_hands=1,
    min_hand_detection_confidence=0.8,      # dinaikkan
    min_hand_presence_confidence=0.8
)

if not os.path.exists('hand_landmarker.task'):
    print("Downloading model...")
    urllib.request.urlretrieve(
        'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task',
        'hand_landmarker.task'
    )
    print("Download selesai!")

detector = HandLandmarker.create_from_options(options)

# ====================== ARDUINO ======================
try:
    arduino = serial.Serial('COM7', 9600, timeout=1)
    time.sleep(2)
    print("✅ Arduino terhubung")
except:
    print("❌ Arduino tidak terhubung")
    arduino = None

# ====================== VIDEO ======================
video_path = r"C:\Users\khair\Documents\Ngodih\GestureDetech\HidupJokowi.mp4"
cap_video = None

# ====================== WEBCAM ======================
cap = cv2.VideoCapture(0)
cap.set(3, 900)
cap.set(4, 680)

print("Sistem di-improve - False Fist dikurangi")

finger_history = []
fist_counter = 0
FIST_THRESHOLD = 8   # Harus ngepal minimal 8 frame berturut-turut baru play video

while True:
    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

    result = detector.detect(mp_image)

    finger_count = 0

    if result.hand_landmarks:
        landmarks = result.hand_landmarks[0]
        
        for lm in landmarks:
            h, w, _ = frame.shape
            cx, cy = int(lm.x * w), int(lm.y * h)
            cv2.circle(frame, (cx, cy), 6, (0, 255, 0), -1)

        # Hitung jari
        thumb_up = landmarks[4].x < landmarks[3].x
        index_up = landmarks[8].y < landmarks[6].y
        middle_up = landmarks[12].y < landmarks[10].y
        ring_up = landmarks[16].y < landmarks[14].y
        pinky_up = landmarks[20].y < landmarks[18].y

        finger_count = sum([thumb_up, index_up, middle_up, ring_up, pinky_up])

        # Smoothing
        finger_history.append(finger_count)
        if len(finger_history) > 7:
            finger_history.pop(0)
        finger_count = max(set(finger_history), key=finger_history.count)

    # ================== ANTI FALSE FIST ==================
    if finger_count == 0:
        fist_counter += 1
    else:
        fist_counter = 0
        if cap_video is not None:
            cap_video.release()
            cap_video = None

    # Kirim ke Arduino
    if arduino and arduino.is_open:
        try:
            arduino.write(f"{finger_count}\n".encode('utf-8'))
            arduino.flush()
        except:
            pass

    # Play Video hanya kalau benar-benar ngepal cukup lama
    if fist_counter >= FIST_THRESHOLD:
        if cap_video is None or not cap_video.isOpened():
            if os.path.exists(video_path):
                cap_video = cv2.VideoCapture(video_path)
                print("gesture fist terdeteksi")
    else:
        if fist_counter == 0 and cap_video is not None:
            cap_video.release()
            cap_video = None

    # Update video
    if fist_counter >= FIST_THRESHOLD and cap_video is not None:
        ret, video_frame = cap_video.read()
        if ret:
            video_frame = cv2.resize(video_frame, (900, 500))
            cv2.imshow("Video Player", video_frame)
        else:
            cap_video.set(cv2.CAP_PROP_POS_FRAMES, 0)

    # Tampilan
    status = "MENGEPAL" if fist_counter >= FIST_THRESHOLD else f'Jari: {finger_count}'
    color = (0, 0, 255) if fist_counter > 0 else (0, 255, 0)
    
    cv2.putText(frame, status, (30, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 2.2, color, 4)

    cv2.imshow("Gesture Control", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
if arduino:
    arduino.close()
if cap_video:
    cap_video.release()
cap.release()
cv2.destroyAllWindows()