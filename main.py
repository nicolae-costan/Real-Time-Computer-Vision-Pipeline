import cv2
import numpy as np
import mediapipe as mp
import pydirectinput

pydirectinput.FAILSAFE = False

mp_pose = mp.solutions.pose
pose = mp_pose.Pose(
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6,
    model_complexity=0,
    smooth_landmarks=False,
    enable_segmentation=False,
    smooth_segmentation=False
)
mp_drawing = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 30)

COOLDOWN_FRAMES = 15
PUNCH_THRESHOLD = -0.05
MIN_VELOCITY = 0.02
MAX_COCKED_FRAMES = 30
EXTENSION_ANGLE_THRESHOLD = 160
VISIBILITY_THRESHOLD = 0.5
ARM_CLOSE_THRESHOLD = 0.15

previous_wrist_z = 0
punch_cooldown = 0
punch_state = "ready"
cocked_frames = 0
is_holding = False


def calculate_angle(a, b, c):
    a = np.array([a.x, a.y])
    b = np.array([b.x, b.y])
    c = np.array([c.x, c.y])
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    return 360 - angle if angle > 180.0 else angle


def is_landmark_visible(landmark, threshold=VISIBILITY_THRESHOLD):
    return landmark.visibility > threshold


def is_arm_close_to_body(wrist, shoulder, threshold=ARM_CLOSE_THRESHOLD):
    return (abs(wrist.x - shoulder.x) + abs(wrist.y - shoulder.y)) < threshold


print("Starting Geometry Dash controller...")
print("Press 'q' to quit")

while True:
    success, frame = cap.read()
    if not success:
        continue

    frame = cv2.resize(frame, (320, 240))
    image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(image_rgb)

    if results.pose_landmarks:
        mp_drawing.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
        landmarks = results.pose_landmarks.landmark

        right_wrist = landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value]
        right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
        right_elbow = landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value]
        left_wrist = landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value]
        left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
        left_elbow = landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value]

        all_right_visible = all(is_landmark_visible(lm) for lm in [right_wrist, right_shoulder, right_elbow])

        if all_right_visible:
            right_angle = calculate_angle(right_shoulder, right_elbow, right_wrist)
            left_angle = calculate_angle(left_shoulder, left_elbow, left_wrist)

            both_arms_extended = (right_angle > EXTENSION_ANGLE_THRESHOLD and left_angle > EXTENSION_ANGLE_THRESHOLD)
            arms_close_to_body = (
                is_arm_close_to_body(right_wrist, right_shoulder) and
                is_arm_close_to_body(left_wrist, left_shoulder)
            )

            if both_arms_extended:
                if not is_holding:
                    print("BOTH ARMS EXTENDED -> HOLD")
                    pydirectinput.keyDown('space')
                    is_holding = True
                punch_state = "ready"
                cocked_frames = 0
            else:
                if is_holding:
                    print("ARMS NOT BOTH EXTENDED -> RELEASE")
                    pydirectinput.keyUp('space')
                    is_holding = False

            if not is_holding and not arms_close_to_body:
                current_wrist_z = right_wrist.z
                velocity_z = current_wrist_z - previous_wrist_z
                arm_bent = right_angle < 120

                if punch_state == "ready" and arm_bent and velocity_z > 0.01:
                    punch_state = "cocked"
                    cocked_frames = 0
                    print("Punch cocked...")

                elif punch_state == "cocked":
                    cocked_frames += 1
                    if velocity_z < PUNCH_THRESHOLD and abs(velocity_z) > MIN_VELOCITY and punch_cooldown == 0:
                        print("FULL PUNCH! -> JUMP")
                        pydirectinput.press('space')
                        punch_cooldown = COOLDOWN_FRAMES
                        punch_state = "ready"
                        cocked_frames = 0
                    elif cocked_frames > MAX_COCKED_FRAMES or not arm_bent:
                        punch_state = "ready"
                        cocked_frames = 0

                previous_wrist_z = current_wrist_z
            else:
                if arms_close_to_body and punch_state != "ready":
                    print("STANDING - Arms close to body")
                    punch_state = "ready"
                    cocked_frames = 0
                elif is_holding:
                    punch_state = "ready"
                    cocked_frames = 0
                previous_wrist_z = 0

        else:
            if is_holding:
                print("Landmarks not visible -> RELEASE")
                pydirectinput.keyUp('space')
                is_holding = False
            punch_state = "ready"
            cocked_frames = 0
            previous_wrist_z = 0

    if punch_cooldown > 0:
        punch_cooldown -= 1

    cv2.imshow('Geometry Dash Controller', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

