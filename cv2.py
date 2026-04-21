import cv2
import mediapipe as mp
import numpy as np

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.7)

cap = cv2.VideoCapture(0)

# Fallback dimensions if camera not available
w, h = 1280, 720

if not cap.isOpened():
    print("No webcam found. Please connect a camera and try again.")
    exit(1)

# Try to get actual frame dimensions
for _ in range(5):
    ret, frame = cap.read()
    if ret and frame is not None:
        h, w = frame.shape[:2]
        break
else:
    print("Camera opened but couldn't read frames. Check camera connection.")
    cap.release()
    exit(1)

canvas = np.zeros((h, w, 3), dtype=np.uint8)
prev_x, prev_y = None, None
draw_color = (0, 255, 0)
brush_size = 5

def fingers_up(lm, hand_label):
    tips = [4, 8, 12, 16, 20]
    fingers = []
    if hand_label == "Right":
        fingers.append(1 if lm[4].x < lm[3].x else 0)
    else:
        fingers.append(1 if lm[4].x > lm[3].x else 0)
    for tip in tips[1:]:
        fingers.append(1 if lm[tip].y < lm[tip - 2].y else 0)
    return fingers

while True:
    ret, frame = cap.read()
    if not ret or frame is None:
        print("Lost camera feed.")
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks and result.multi_handedness:
        for hand_lm, hand_info in zip(result.multi_hand_landmarks, result.multi_handedness):
            label = hand_info.classification[0].label
            lm = hand_lm.landmark
            up = fingers_up(lm, label)

            ix = int(lm[8].x * w)
            iy = int(lm[8].y * h)

            if all(f == 1 for f in up):
                canvas = np.zeros((h, w, 3), dtype=np.uint8)
                prev_x, prev_y = None, None
            elif up[1] == 1 and up[2] == 0:
                if prev_x is not None and prev_y is not None:
                    cv2.line(canvas, (prev_x, prev_y), (ix, iy), draw_color, brush_size)
                prev_x, prev_y = ix, iy
            else:
                prev_x, prev_y = None, None

            mp_draw.draw_landmarks(frame, hand_lm, mp_hands.HAND_CONNECTIONS)
            cv2.circle(frame, (ix, iy), 8, draw_color, -1)

    combined = cv2.addWeighted(frame, 0.6, canvas, 0.9, 0)
    cv2.putText(combined, "Index up: Draw | All up: Clear | Q: Quit", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    cv2.imshow("Air Drawing", combined)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()