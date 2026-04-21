import cv2
import numpy as np

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("No webcam found. Please connect a camera and try again.")
    exit(1)

# Read one frame to get proper dimensions
ret, frame = cap.read()
if not ret or frame is None:
    print("Camera opened but could not read frames.")
    cap.release()
    exit(1)

frame = cv2.flip(frame, 1)
h, w = frame.shape[:2]

canvas = np.zeros((h, w, 3), dtype=np.uint8)
prev_x, prev_y = None, None
smooth_x, smooth_y = None, None
draw_color = (0, 255, 0)
brush_size = 5
smooth_factor = 0.2
min_move_distance = 3

# HSV range for BLUE object
# You can change these later depending on your object color
lower_color = np.array([100, 150, 50])
upper_color = np.array([140, 255, 255])

while True:
    ret, frame = cap.read()
    if not ret or frame is None:
        print("Lost camera feed.")
        break

    frame = cv2.flip(frame, 1)

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Create mask for the colored object
    mask = cv2.inRange(hsv, lower_color, upper_color)

    # Clean up noise
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.erode(mask, kernel, iterations=1)
    mask = cv2.dilate(mask, kernel, iterations=2)
    mask = cv2.medianBlur(mask, 5)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if contours:
        largest = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(largest)

        # Only track if object is large enough
        if area > 500:
            x, y, cw, ch = cv2.boundingRect(largest)
            cx = x + cw // 2
            cy = y + ch // 2

            # Smooth the tracked point so it does not jump around on noise
            if smooth_x is None or smooth_y is None:
                smooth_x, smooth_y = float(cx), float(cy)
            else:
                smooth_x = (smooth_factor * cx) + ((1 - smooth_factor) * smooth_x)
                smooth_y = (smooth_factor * cy) + ((1 - smooth_factor) * smooth_y)

            sx, sy = int(smooth_x), int(smooth_y)

            # Draw tracking circle
            cv2.circle(frame, (sx, sy), 10, (0, 0, 255), -1)
            cv2.rectangle(frame, (x, y), (x + cw, y + ch), (255, 0, 0), 2)

            # Draw line on canvas
            if prev_x is not None and prev_y is not None:
                if abs(sx - prev_x) + abs(sy - prev_y) >= min_move_distance:
                    cv2.line(canvas, (prev_x, prev_y), (sx, sy), draw_color, brush_size)

            prev_x, prev_y = sx, sy
        else:
            prev_x, prev_y = None, None
            smooth_x, smooth_y = None, None
    else:
        prev_x, prev_y = None, None
        smooth_x, smooth_y = None, None

    combined = cv2.addWeighted(frame, 0.7, canvas, 1.0, 0)

    cv2.putText(combined, "Hold blue object to draw", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(combined, "Press C to clear | Q to quit", (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    cv2.imshow("Air Drawing - No MediaPipe", combined)
    cv2.imshow("Mask", mask)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('c'):
        canvas = np.zeros((h, w, 3), dtype=np.uint8)
    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
