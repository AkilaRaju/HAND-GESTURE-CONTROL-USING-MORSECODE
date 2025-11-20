import cv2
import mediapipe as mp
import serial
import time

# Initialize serial communication with Arduino
arduino = serial.Serial(port='COM14', baudrate=9600, timeout=1)
time.sleep(2)

# Initialize Mediapipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands()
mp_drawing = mp.solutions.drawing_utils

# Morse codes to send
MORSE_PATTERNS = {
    'MEDICAL': 1,
    'EMERGENCY': 2,
    'HELP': 3
}

# Emergency gesture patterns
EMERGENCY_GESTURES = {
    (1, 1, 1, 1, 1): 'MEDICAL',      # Four fingers up (no thumb)
    (0, 0, 0, 0, 0): 'EMERGENCY',    # Index + middle + ring
    (1, 0, 0, 0, 0): 'HELP'          # Only thumb up
}

def detect_fingers(hand_landmarks):
    tips = [8, 12, 16, 20]
    thumb_tip = 4
    finger_states = [0, 0, 0, 0, 0]

    if hand_landmarks.landmark[thumb_tip].x < hand_landmarks.landmark[thumb_tip - 1].x:
        finger_states[0] = 1

    for idx, tip in enumerate(tips):
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            finger_states[idx + 1] = 1

    return finger_states

def get_gesture(finger_states):
    return EMERGENCY_GESTURES.get(tuple(finger_states))

# Gesture detection control
last_gesture = None
gesture_start_time = None
HOLD_TIME = 2.0

cap = cv2.VideoCapture(0)
print("Gesture Recognition Started (MEDICAL, EMERGENCY, HELP only)")

while cap.isOpened():
    success, image = cap.read()
    if not success:
        break

    image = cv2.cvtColor(cv2.flip(image, 1), cv2.COLOR_BGR2RGB)
    results = hands.process(image)
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(image, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            finger_states = detect_fingers(hand_landmarks)
            gesture = get_gesture(finger_states)
            now = time.time()

            if gesture:
                if gesture != last_gesture:
                    last_gesture = gesture
                    gesture_start_time = now
                    print(f"Detected: {gesture} (hold to confirm)")

                elif gesture_start_time and (now - gesture_start_time) >= HOLD_TIME:
                    code = MORSE_PATTERNS[gesture]
                    print(f"Sending signal for {gesture} (code {code})")
                    arduino.write(bytes([code]))
                    gesture_start_time = None
                    time.sleep(1)

                cv2.putText(image, f"Detected: {gesture}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            else:
                last_gesture = None
                gesture_start_time = None
                cv2.putText(image, f"No emergency", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.imshow('Hand Gesture Detection', image)
    if cv2.waitKey(5) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
arduino.close()
print("System closed.")