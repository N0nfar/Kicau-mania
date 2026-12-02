#set up envi
import cv2
import mediapipe as mp
import math
import pygame
import numpy as np
import imageio
import random

#buat musik
pygame.mixer.init()
pygame.mixer.music.load("kicau.mp3")

#buat generate gif nya (ukuran besar 240x240)
gif1 = imageio.mimread("cat.gif")
gif1_frames = []
for frame in gif1:
    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    frame = cv2.resize(frame, (240, 240))
    gif1_frames.append(frame)

gif1_index = 0

#ini gif windah (ukuran besar 240x240)
gif2 = imageio.mimread("windah.gif")
gif2_frames = []
for frame in gif2:
    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    frame = cv2.resize(frame, (240, 240))
    gif2_frames.append(frame)

gif2_index = 0

#setup buat mediapipe nya
mp_hands = mp.solutions.hands
mp_face = mp.solutions.face_mesh

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

face_mesh = mp_face.FaceMesh(
    max_num_faces=1,
    refine_landmarks=False,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

#akses webcam
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# UKURAN SEDANG (SETENGAH LAYAR): Resolusi 960x540
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 960)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)

#efek biar lucu
triggered = False
frame_count = 0

# Titik koordinat hiasan love pink melayang di layar
pink_hearts = [
    (120, 350), (240, 420), (720, 380), (840, 340), (480, 80)
]

while True:
    success, img = cap.read()

    if not success:
        break

    #mirror webcam nya
    img = cv2.flip(img, 1)

    h, w, _ = img.shape

    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    hand_results = hands.process(rgb)
    face_results = face_mesh.process(rgb)

    nose_x, nose_y = None, None
    finger_x, finger_y = None, None
    forehead_x, forehead_y = None, None

    #detect face
    if face_results.multi_face_landmarks:
        for face_landmarks in face_results.multi_face_landmarks:
            #hidung
            nose = face_landmarks.landmark[1]
            nose_x = int(nose.x * w)
            nose_y = int(nose.y * h)

            #kening
            forehead = face_landmarks.landmark[10]
            forehead_x = int(forehead.x * w)
            forehead_y = int(forehead.y * h)

    #hand detect
    if hand_results.multi_hand_landmarks:
        for hand_landmarks in hand_results.multi_hand_landmarks:
            index_finger = hand_landmarks.landmark[8]
            finger_x = int(index_finger.x * w)
            finger_y = int(index_finger.y * h)

    #pegang hidung untuk memicu suara kicau & gif
    if (
        nose_x is not None and
        finger_x is not None
    ):
        distance = math.hypot(
            finger_x - nose_x,
            finger_y - nose_y
        )

        if distance < 25:
            if not triggered:
                triggered = True
                pygame.mixer.music.play(-1)
        else:
            triggered = False
            pygame.mixer.music.stop()

    if triggered:
        frame_count += 1
        glow = cv2.GaussianBlur(img, (0, 0), 12)
        img = cv2.addWeighted(
            img,
            1.0,
            glow,
            0.15,
            0
        )

        #kasih tone warna kehijauan/alam ala kicau mania
        nature_tone = np.full_like(img, (20, 40, 20))
        img = cv2.addWeighted(
            img,
            1.0,
            nature_tone,
            0.10,
            0
        )

        # Banner Teks Kicau Mania (Tanpa Emoji agar tidak jadi tanda tanya)
        cv2.rectangle(img, (w // 2 - 180, 20), (w // 2 + 180, 65), (10, 30, 10), -1)
        cv2.putText(img, "  KICAU MANIA BERGAUNG  ", (w // 2 - 165, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (180, 105, 255), 2, cv2.LINE_AA)

        # Floating GIF 1 (Cat) - Kanan (Ukuran 240x240)
        float_offset1 = int(10 * np.sin(frame_count * 0.1))
        x1 = w - 270
        y1 = 100 + float_offset1
        x2 = x1 + 240
        y2 = y1 + 240

        if y2 > h: y2 = h
        if x1 < 0: x1 = 0

        gif1_frame = gif1_frames[gif1_index]
        fh, fw, _ = gif1_frame.shape
        img[y1:y1+fh, x1:x1+fw] = gif1_frame[:h-y1, :w-x1]
        gif1_index = (gif1_index + 1) % len(gif1_frames)

        # Floating GIF 2 (Windah) - Kiri (Ukuran 240x240)
        float_offset2 = int(10 * np.sin(frame_count * 0.12 + 2))
        x3 = 30
        y3 = 100 + float_offset2
        x4 = x3 + 240
        y4 = y3 + 240

        if y4 > h: y4 = h
        if x4 > w: x4 = w

        gif2_frame = gif2_frames[gif2_index]
        gh, gw, _ = gif2_frame.shape
        img[y3:y3+gh, x3:x3+gw] = gif2_frame[:h-y3, :w-x3]
        gif2_index = (gif2_index + 1) % len(gif2_frames)

        # Hiasan Love-Love Pink Melayang di Layar
        for i, (hx, hy) in enumerate(pink_hearts):
            h_offset = int(8 * np.sin(frame_count * 0.1 + i))
            current_y = hy + h_offset
            
            cv2.circle(img, (hx - 8, current_y), 9, (180, 105, 255), -1)
            cv2.circle(img, (hx + 8, current_y), 9, (180, 105, 255), -1)
            
            heart_points = np.array([
                [hx - 17, current_y + 3],
                [hx + 17, current_y + 3],
                [hx, current_y + 22]
            ])
            cv2.fillPoly(img, [heart_points], (180, 105, 255))

        # 3 Hiasan Love Pink Berjajar di Atas Kepala/Kening
        if forehead_x is not None:
            love_offset = int(8 * np.sin(frame_count * 0.12))
            base_y = forehead_y - 50 + love_offset
            
            # Posisi 3 love: Kiri, Tengah, Kanan di atas kening
            offsets_x = [-35, 0, 35]
            
            for ox in offsets_x:
                lx = forehead_x + ox
                ly = base_y
                
                # Gambar bulatan kiri-kanan love
                cv2.circle(img, (lx - 8, ly), 9, (180, 105, 255), -1)
                cv2.circle(img, (lx + 8, ly), 9, (180, 105, 255), -1)

                # Gambar segitiga bawah love
                points = np.array([
                    [lx - 17, ly + 3],
                    [lx + 17, ly + 3],
                    [lx, ly + 22]
                ])
                cv2.fillPoly(img, [points], (180, 105, 255))

    # Tampilkan jendela ukuran sedang
    cv2.imshow("Kicau Mania Detector", img)
    
    key = cv2.waitKey(1)
    if key == ord('q'):
        break

# Clean up
pygame.mixer.music.stop()
cap.release()
cv2.destroyAllWindows()
