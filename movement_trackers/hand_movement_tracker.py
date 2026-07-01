import cv2
import time
import math
from input_manager import send_input,move_character
def draw_hand(hand_result, frame, w, h):
    if hand_result.hand_landmarks:
            for hand_landmarks in hand_result.hand_landmarks:
                for landmark in hand_landmarks:
                    cv2.circle(frame, (int(landmark.x * w), int(landmark.y * h)), 4, (0, 255, 0), -1)

class HandMovementTracker:
    def __init__(self):
        self.left_hand_close_ready = 0
        self.right_hand_close_ready=0

        self.left_hand_close_timer = 0
        self.right_hand_close_timer=0
        self.max_close_frames = 20

        self.left_direction_held = None
        self.left_direction_last_trigger = 0.0
        self.trigger_interval = 1.0

        self.mouth_cover_held = False
        self.mouth_cover_last_trigger = 0.0

        self.finger_down_timer=0.0

        self.dpad_timers = {"INDEX": 0, "MIDDLE": 0, "RING": 0, "PINKY": 0}
        self.dpad_triggered = {"INDEX": False, "MIDDLE": False, "RING": False, "PINKY": False}
    def process_left_hand_close(self, action_status, current_color,hand_landmarks):
        # the finger tip is < than the knuckle, meaning it is above it
        is_thumb_open  = hand_landmarks[4].x  > hand_landmarks[5].x
        is_index_open  = hand_landmarks[8].y  < hand_landmarks[5].y
        is_middle_open = hand_landmarks[12].y < hand_landmarks[9].y
        is_ring_open   = hand_landmarks[16].y < hand_landmarks[13].y
        is_pinky_open  = hand_landmarks[20].y < hand_landmarks[17].y

        is_hand_open = is_thumb_open and is_index_open and is_middle_open and is_ring_open and is_pinky_open

        is_hand_fist = (not is_thumb_open) and (not is_index_open) and (not is_middle_open) and (not is_ring_open) and (not is_pinky_open)
        
        
        if self.left_hand_close_ready==0:
            if is_hand_open:
                self.left_hand_close_ready=1
                self.left_hand_close_timer=0
        elif self.left_hand_close_ready==1:
            self.left_hand_close_timer+=1
            if is_hand_fist:
                if self.left_hand_close_timer <= self.max_close_frames:
                    action_status += " | LEFT HAND CLOSE"
                    current_color = (0, 0, 255)  
                    send_input("LOCK_ON")

                self.left_hand_close_ready = 0
                self.left_hand_close_timer = 0
            elif self.left_hand_close_timer > self.max_close_frames:
                self.left_hand_close_ready = 0
                self.left_hand_close_timer = 0
        return action_status, current_color
    def process_right_hand_close(self, action_status, current_color,hand_landmarks):
        # the finger tip is < than the knuckle, meaning it is above it
        is_thumb_open  = hand_landmarks[4].x  < hand_landmarks[5].x
        is_index_open  = hand_landmarks[8].y  < hand_landmarks[5].y
        is_middle_open = hand_landmarks[12].y < hand_landmarks[9].y
        is_ring_open   = hand_landmarks[16].y < hand_landmarks[13].y
        is_pinky_open  = hand_landmarks[20].y < hand_landmarks[17].y

        is_hand_open = is_thumb_open and is_index_open and is_middle_open and is_ring_open and is_pinky_open

        is_hand_fist = (not is_thumb_open) and (not is_index_open) and (not is_middle_open) and (not is_ring_open) and (not is_pinky_open)
        
        
        if self.right_hand_close_ready==0:
            if is_hand_open:
                self.right_hand_close_ready=1
                self.right_hand_close_timer=0
        elif self.right_hand_close_ready==1:
            self.right_hand_close_timer+=1
            if is_hand_fist:
                if self.right_hand_close_timer <= self.max_close_frames:
                    action_status += " | RIGHT HAND CLOSE"
                    current_color = (0, 0, 255)  
                    send_input("INTERACT")
                self.right_hand_close_ready = 0
                self.right_hand_close_timer = 0
            elif self.right_hand_close_timer > self.max_close_frames:
                self.right_hand_close_ready = 0
                self.right_hand_close_timer = 0
        return action_status, current_color
     
    def process_left_index_finger(self,action_status, current_color,hand_landmarks):
        is_middle_closed = hand_landmarks[12].y >= hand_landmarks[9].y
        is_ring_closed   = hand_landmarks[16].y >= hand_landmarks[13].y
        is_pinky_closed  = hand_landmarks[20].y >= hand_landmarks[17].y
        
        
        if not (is_middle_closed and is_ring_closed and is_pinky_closed):
            self.left_direction_held = None  
            return action_status, current_color
        scale_dx = hand_landmarks[5].x - hand_landmarks[0].x
        scale_dy = hand_landmarks[5].y - hand_landmarks[0].y
        hand_scale = math.sqrt(scale_dx**2 + scale_dy**2)

        
        min_stretch_threshold = hand_scale * 0.5
        knuckle = hand_landmarks[5]
        tip = hand_landmarks[8]
        
        delta_x = tip.x - knuckle.x
        delta_y = tip.y - knuckle.y
        
        
        distance = math.sqrt(delta_x**2 + delta_y**2)
        
        
        if distance < min_stretch_threshold:
            self.left_direction_held = None  
            return action_status, current_color
            
        
        if abs(delta_x) > abs(delta_y):
            detected_direction = "RIGHT" if delta_x > 0 else "LEFT"
        else:
            detected_direction = "DOWN" if delta_y > 0 else "UP"
            
        
        current_time = time.time()
        
        
        if detected_direction != self.left_direction_held:
            self.left_direction_held = detected_direction
            self.left_direction_last_trigger = current_time
            
            action_status += f" | CLICK {detected_direction}"
            current_color = (0, 255, 255)  
            
        
        elif current_time - self.left_direction_last_trigger >= self.trigger_interval:
            self.left_direction_last_trigger = current_time
            
            action_status += f" | HOLD {detected_direction}"
            current_color = (0, 255, 100)  
            
        return action_status, current_color
    
    def process_hand_covering_mouth(self, action_status, current_color, hand_landmarks, pose_landmarks):
        
        if not hand_landmarks or not pose_landmarks:
            self.mouth_cover_held = False
            return action_status, current_color

        mouth_x = (pose_landmarks[9].x + pose_landmarks[10].x) / 2
        mouth_y = (pose_landmarks[9].y + pose_landmarks[10].y) / 2

        hand_center = hand_landmarks[9]

        dist_x = hand_center.x - mouth_x
        dist_y = hand_center.y - mouth_y
        hand_to_mouth_dist = math.sqrt(dist_x**2 + dist_y**2)

        shoulder_dx = pose_landmarks[11].x - pose_landmarks[12].x
        shoulder_dy = pose_landmarks[11].y - pose_landmarks[12].y
        shoulder_width = math.sqrt(shoulder_dx**2 + shoulder_dy**2)
        
        is_covering = hand_to_mouth_dist < (shoulder_width * 0.35)

        current_time = time.time()

        if is_covering:
            if not self.mouth_cover_held:
                self.mouth_cover_held = True
                self.mouth_cover_last_trigger = current_time
                action_status += " | MOUTH COVER CLICK"
                current_color = (255, 0, 100)
            
            elif current_time - self.mouth_cover_last_trigger >= 0.5:
                self.mouth_cover_last_trigger = current_time
                action_status += " | MOUTH COVER HOLD"
                current_color = (255, 50, 150)
                send_input("CONSUME")
        else:
            # Reset state when hand moves away
            self.mouth_cover_held = False

        return action_status, current_color
    
    def process_left_ily(self,action_status, current_color,hand_landmarks):
        is_thumb_open  = hand_landmarks[4].x  > hand_landmarks[5].x
        is_index_open  = hand_landmarks[8].y  < hand_landmarks[5].y
        is_middle_open = hand_landmarks[12].y < hand_landmarks[9].y
        is_ring_open   = hand_landmarks[16].y < hand_landmarks[13].y
        is_pinky_open  = hand_landmarks[20].y < hand_landmarks[17].y

        is_hand_open = is_thumb_open and is_index_open and is_middle_open and is_ring_open and is_pinky_open

        is_hand_ily = (is_thumb_open) and (is_index_open) and (not is_middle_open) and (not is_ring_open) and (is_pinky_open)
        
        
        if self.left_hand_close_ready==0:
            if is_hand_open:
                self.left_hand_close_ready=1
                self.left_hand_close_timer=0
        elif self.left_hand_close_ready==1:
            self.left_hand_close_timer+=1
            if is_hand_ily:
                if self.left_hand_close_timer <= self.max_close_frames:
                    action_status += " | LEFT HAND ILY"
                    current_color = (0, 0, 255)  
                    move_character("BACKWARD")
                    time.sleep(0.03)
                    move_character("STOP")
                self.left_hand_close_ready = 0
                self.left_hand_close_timer = 0
            elif self.left_hand_close_timer > self.max_close_frames:
                self.left_hand_close_ready = 0
                self.left_hand_close_timer = 0
        return action_status, current_color
    
    def process_right_ily(self,action_status, current_color,hand_landmarks):
        is_thumb_open  = hand_landmarks[4].x  < hand_landmarks[5].x
        is_index_open  = hand_landmarks[8].y  < hand_landmarks[5].y
        is_middle_open = hand_landmarks[12].y < hand_landmarks[9].y
        is_ring_open   = hand_landmarks[16].y < hand_landmarks[13].y
        is_pinky_open  = hand_landmarks[20].y < hand_landmarks[17].y

        is_hand_open = is_thumb_open and is_index_open and is_middle_open and is_ring_open and is_pinky_open

        is_hand_ily = (is_thumb_open) and (is_index_open) and (not is_middle_open) and (not is_ring_open) and (is_pinky_open)
        
        
        if self.right_hand_close_ready==0:
            if is_hand_open:
                self.right_hand_close_ready=1
                self.right_hand_close_timer=0
        elif self.right_hand_close_ready==1:
            self.right_hand_close_timer+=1
            if is_hand_ily:
                if self.right_hand_close_timer <= self.max_close_frames:
                    action_status += " | RIGHT HAND ILY"
                    current_color = (0, 0, 255)  
                    move_character("FORWARD")
                    send_input("ROLL")
                    time.sleep(0.05)
                    move_character("STOP")
                self.right_hand_close_ready = 0
                self.right_hand_close_timer = 0
            elif self.right_hand_close_timer > self.max_close_frames:
                self.right_hand_close_ready = 0
                self.right_hand_close_timer = 0
        return action_status, current_color
    
    def process_left_fingers_dpad(self,action_status, current_color,hand_landmarks):
        finger_states = {
            "INDEX":  hand_landmarks[8].y  >= hand_landmarks[5].y,
            "MIDDLE": hand_landmarks[12].y >= hand_landmarks[9].y,
            "RING":   hand_landmarks[16].y >= hand_landmarks[13].y,
            "PINKY":  hand_landmarks[20].y >= hand_landmarks[17].y
        }
        finger_actions = {
            "INDEX":  "LEFT",
            "MIDDLE": "DOWN",
            "RING":   "RIGHT",
            "PINKY":  "UP"
        }

        down_fingers = [finger for finger, is_down in finger_states.items() if is_down]

        if len(down_fingers) == 1:
            active_finger = down_fingers[0]
            action_key = finger_actions[active_finger]

            for finger in finger_states:
                if finger != active_finger:
                    self.dpad_timers[finger] = 0
                    self.dpad_triggered[finger] = False

            if not self.dpad_triggered[active_finger]:
                self.dpad_timers[active_finger] += 1

                if self.dpad_timers[active_finger] > 10:
                    action_status += f" | D-PAD {action_key}"
                    current_color = (255, 255, 0) 
                    send_input(action_key)
                    self.dpad_triggered[active_finger] = True 

        else:
            for finger in finger_states:
                self.dpad_timers[finger] = 0
                self.dpad_triggered[finger] = False

        return action_status, current_color
    def process_right_fingers(self,action_status, current_color,hand_landmarks):
        finger_states = {
            "INDEX":  hand_landmarks[8].y  >= hand_landmarks[5].y,
            "MIDDLE": hand_landmarks[12].y >= hand_landmarks[9].y,
            #"RING":   hand_landmarks[16].y >= hand_landmarks[13].y,
            #"PINKY":  hand_landmarks[20].y >= hand_landmarks[17].y
        }
        finger_actions = {
            "INDEX":  "MENU",
            "MIDDLE": "GESTURES"
        }

        down_fingers = [finger for finger, is_down in finger_states.items() if is_down]

        if len(down_fingers) == 1:
            active_finger = down_fingers[0]
            action_key = finger_actions[active_finger]

            for finger in finger_states:
                if finger != active_finger:
                    self.dpad_timers[finger] = 0
                    self.dpad_triggered[finger] = False

            if not self.dpad_triggered[active_finger]:
                self.dpad_timers[active_finger] += 1

                if self.dpad_timers[active_finger] > 10:
                    action_status += f" | {action_key}"
                    current_color = (255, 255, 0) 
                    send_input(action_key)
                    self.dpad_triggered[active_finger] = True 

        else:
            for finger in finger_states:
                self.dpad_timers[finger] = 0
                self.dpad_triggered[finger] = False

        return action_status, current_color