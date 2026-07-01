import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from movement_trackers.arm_movement_tracker import ArmMovementTracker
from movement_trackers.head_movement_tracker import HeadMovementTracker
from get_models import get_models, hand_model_path, pose_model_path
from movement_trackers.hand_movement_tracker import draw_hand, HandMovementTracker
from movement_trackers.legs_movement_tracker import LegsMovementTracker

import keyboard

get_models()


hand_options = vision.HandLandmarkerOptions(base_options=python.BaseOptions(model_asset_path=hand_model_path), num_hands=2,min_hand_detection_confidence=0.3,min_hand_presence_confidence=0.3)
pose_options = vision.PoseLandmarkerOptions(base_options=python.BaseOptions(model_asset_path=pose_model_path))

arm_tracker=ArmMovementTracker()
head_tracker=HeadMovementTracker()
hand_tracker=HandMovementTracker()
legs_tracker=LegsMovementTracker()

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
action_status = ""
color=(255, 255, 255)  
window_centered = False
display_window=True
def toggle_display_window():
    global display_window
    display_window=not display_window
    if display_window:
        print("WINDOW ON")
    else:
        print("WINDOW OFF")
keyboard.add_hotkey('f10', toggle_display_window)

with vision.HandLandmarker.create_from_options(hand_options) as hand_detector, \
     vision.PoseLandmarker.create_from_options(pose_options) as pose_detector:
     
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            continue

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        action_status = ""
        color = (255, 255, 255)
        right_hand_lms = None

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)

        hand_result = hand_detector.detect(mp_image)
        pose_result = pose_detector.detect(mp_image)

        if hand_result.hand_landmarks:
            for i, hand_landmarks in enumerate(hand_result.hand_landmarks):
                detected_side = hand_result.handedness[i][0].category_name

                if detected_side == "Right":
                    action_status, color = hand_tracker.process_left_hand_close(
                        action_status, color, hand_landmarks
                    )
                    action_status, color = hand_tracker.process_left_ily(
                        action_status, color, hand_landmarks
                    )
                    action_status, color = hand_tracker.process_left_fingers_dpad(
                        action_status, color, hand_landmarks
                    )
                    """
                        action_status, color = hand_tracker.process_left_index_finger(
                            action_status, color, hand_landmarks
                        )
                    """
                    
                if detected_side == "Left":
                    action_status, color = hand_tracker.process_right_hand_close(
                        action_status, color, hand_landmarks
                    )
                    action_status, color = hand_tracker.process_right_ily(
                        action_status, color, hand_landmarks
                    )
                    action_status, color = hand_tracker.process_right_fingers(
                        action_status, color, hand_landmarks
                    )
                    right_hand_lms = hand_landmarks
            if display_window:
                draw_hand(hand_result, frame, w, h)


        if pose_result.pose_landmarks:
            for pose_landmarks in pose_result.pose_landmarks:
                
                def get_pt(idx):
                    lm = pose_landmarks[idx]
                    return int(lm.x * w), int(lm.y * h)

                nose = pose_landmarks[0]
                left_ear = pose_landmarks[7]
                right_ear = pose_landmarks[8]

                left_shoulder = pose_landmarks[12]
                left_wrist = pose_landmarks[16]
                left_elbow = pose_landmarks[14]
                
                right_shoulder = pose_landmarks[11]
                right_wrist = pose_landmarks[15]
                right_elbow = pose_landmarks[13]

                left_hip = pose_landmarks[24]
                left_knee = pose_landmarks[26]
                left_ankle = pose_landmarks[28]

                right_hip = pose_landmarks[23]
                right_knee = pose_landmarks[25]
                right_ankle = pose_landmarks[27]

                l_hip, l_knee, l_ankle = get_pt(23), get_pt(25), get_pt(27)
                r_hip, r_knee, r_ankle = get_pt(24), get_pt(26), get_pt(28)
                l_sh, l_el, l_wr = get_pt(11), get_pt(13), get_pt(15)
                r_sh, r_el, r_wr = get_pt(12), get_pt(14), get_pt(16)

                shoulder_center_x = (left_shoulder.x + right_shoulder.x) / 2
                shoulder_width = abs(right_shoulder.x - left_shoulder.x)
                lean_threshold = shoulder_width * 0.21
                
                left_bound_x = shoulder_center_x - lean_threshold
                right_bound_x = shoulder_center_x + lean_threshold

                pixel_left_bound = int(left_bound_x * w)
                pixel_right_bound = int(right_bound_x * w)
                pixel_center = int(shoulder_center_x * w)
                
                action_status, color = head_tracker.process_head_lean(action_status,color,nose,left_ear,right_ear,left_bound_x,right_bound_x)

                action_status, color = arm_tracker.process_right_arm_swing(action_status, color, right_wrist, right_shoulder, right_elbow)
                #action_status, color = arm_tracker.process_left_arm_swing(action_status, color, left_wrist, left_shoulder, left_elbow)
                action_status, color= arm_tracker.process_left_arm_parry(action_status, color, left_wrist, left_shoulder, left_elbow)
                action_status, color= arm_tracker.process_left_arm_shield(action_status, color, left_wrist, left_shoulder, left_elbow)
                action_status, color= arm_tracker.process_right_arm_shield(action_status, color, right_wrist, right_shoulder, right_elbow)

                action_status, color= legs_tracker.process_moving_forward(action_status, color, pose_landmarks)
                action_status, color= legs_tracker.process_moving_left(action_status, color, pose_landmarks)
                action_status, color= legs_tracker.process_moving_right(action_status, color, pose_landmarks)
                action_status, color= legs_tracker.process_jump(action_status, color, pose_landmarks)

                action_status, color = hand_tracker.process_hand_covering_mouth(action_status, color, right_hand_lms, pose_landmarks)
                
                if display_window:
                    cv2.line(frame, l_sh, l_el, (255, 0, 0), 2)
                    cv2.line(frame, l_el, l_wr, (255, 0, 0), 2)
                    cv2.line(frame, r_sh, r_el, (0, 0, 255), 2)
                    cv2.line(frame, r_el, r_wr, (0, 0, 255), 2)

                    
                    cv2.line(frame, l_hip, l_knee, (255, 0, 255), 2) 
                    cv2.line(frame, l_knee, l_ankle, (255, 0, 255), 2)
                    cv2.line(frame, r_hip, r_knee, (0, 165, 255), 2) 
                    cv2.line(frame, r_knee, r_ankle, (0, 165, 255), 2)
                    
                    
                    cv2.circle(frame, (int(nose.x * w), int(nose.y * h)), 7, color, -1)
                    for pt in [l_sh, r_sh, l_hip, r_hip, l_knee, r_knee, l_ankle, r_ankle]:
                        cv2.circle(frame, pt, 5, (255, 255, 255), -1)

        if display_window:        
            if action_status.startswith(" | "):
                action_status = action_status[3:]
            
            cv2.putText(frame, action_status, (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
            window_name = 'DS1 BODY TRACKER'
            cv2.imshow(window_name, frame)

            
            if not window_centered:
                import tkinter as tk
                root = tk.Tk()
                screen_w = root.winfo_screenwidth()
                screen_h = root.winfo_screenheight()
                root.destroy()  
                win_x = (screen_w - w) // 2
                win_y = (screen_h - h) // 2
            
                cv2.moveWindow(window_name, win_x, win_y)
                window_centered=True
        if cv2.waitKey(1) & 0xFF == ord('q') or cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:
            break
cap.release()
cv2.destroyAllWindows()