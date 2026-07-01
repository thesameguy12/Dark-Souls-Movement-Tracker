import time
from input_manager import move_character,send_input
from config import TIMINGS
class LegsMovementTracker:
    def __init__(self):
        
        self.left_knee_was_up = False
        self.right_knee_was_up = False
        
        
        self.last_step_time = 0.0
        self.step_interval = 1.0  
        
        self.right_ankle_was_up = False
        self.last_right_step_time = 0.0
        self.right_step_interval = 2.0
        self.is_moving_right = False
        self.last_right_active_time = 0.0

        self.left_ankle_was_up = False
        self.last_left_step_time = 0.0
        self.left_step_interval = 2.0
        self.is_moving_left = False
        self.last_left_active_time = 0.0
        
        self.is_moving = False
        self.last_active_time = 0.0
        self.stop_timeout = 0.8

        self.last_flip_time = 0.0
        self.flip_cooldown = TIMINGS["FLIP_COOLDOWN"]   

        self.current_forward_state = None  
        self.last_jump_time = 0.0
        self.jump_cooldown = TIMINGS["JUMP_COOLDOWN"]
        self.last_flip_legs_time = 0.0
        self.left_knee_up_time = 0.0
        self.right_knee_up_time = 0.0
        self.move_until_time = 0.0
        self.last_step_down_time = 0.0
    def is_body_upright(self,pose_landmarks):
        right_shoulder = pose_landmarks[11]
        left_shoulder = pose_landmarks[12]
        right_hip = pose_landmarks[23]
        left_hip = pose_landmarks[24]
        left_knee = pose_landmarks[26]
        left_ankle = pose_landmarks[28]

        return (right_shoulder.y < right_hip.y and left_shoulder.y < left_hip.y and
                      right_shoulder.y < pose_landmarks[25].y and left_shoulder.y < left_knee.y and
                      right_shoulder.y < pose_landmarks[27].y and left_shoulder.y < left_ankle.y)
    
    def process_moving_forward(self, action_status, current_color, pose_landmarks):
        if not pose_landmarks:
            return action_status, current_color

        current_time = time.time()
        if not self.is_body_upright(pose_landmarks):
            return action_status, current_color
        

        right_hip = pose_landmarks[23]
        right_knee = pose_landmarks[25]
        left_hip = pose_landmarks[24]
        left_knee = pose_landmarks[26]

        is_left_up = left_knee.y < (left_hip.y - 0.02)
        is_right_up = right_knee.y < (right_hip.y - 0.02)

        if is_left_up and is_right_up:
            return action_status, current_color


        if is_left_up and not self.left_knee_was_up:
            self.left_knee_up_time = current_time
            if current_time - self.last_step_down_time < 0.6:
                self.step_interval = 0.6
                self.move_until_time = current_time + 1.2 
            
        elif not is_left_up and self.left_knee_was_up:
            hold_duration = current_time - self.left_knee_up_time
            
            if self.last_step_down_time > 0:
                self.step_interval = current_time - self.last_step_down_time
            self.last_step_down_time = current_time

            if self.step_interval < 1.3:
                self.move_until_time = current_time + 1.2  
            else:
                self.move_until_time = current_time + min(hold_duration, 0.8)  

        
        if is_right_up and not self.right_knee_was_up:
            self.right_knee_up_time = current_time
            if current_time - self.last_step_down_time < 0.6:
                self.step_interval = 0.6
                self.move_until_time = current_time + 1.2
            
        elif not is_right_up and self.right_knee_was_up:
            hold_duration = current_time - self.right_knee_up_time
            
            if self.last_step_down_time > 0:
                self.step_interval = current_time - self.last_step_down_time
            self.last_step_down_time = current_time

            if self.step_interval < 1.3:
                self.move_until_time = current_time + 1.2
            else:
                self.move_until_time = current_time + min(hold_duration, 0.8)

        
        self.left_knee_was_up = is_left_up
        self.right_knee_was_up = is_right_up

        if current_time < self.move_until_time:
            if self.step_interval < 1.3:
                action_status += " | SPRINT FORWARD"
                send_input("ROLL", "down") 
                current_color = (0, 0, 255)  
            else:
                action_status += " | WALK FORWARD"
                send_input("ROLL", "up")
                current_color = (0, 255, 0)  
            
            move_character("FORWARD")
        else:
            send_input("ROLL", "up")
            move_character("STOP")
            
            if current_time - self.last_step_down_time > 1.5:
                self.step_interval = 2.0

        return action_status, current_color
    def process_moving_right(self, action_status, current_color, pose_landmarks):
        if not pose_landmarks:
            return action_status, current_color

        current_time = time.time()
        if not self.is_body_upright(pose_landmarks):
            return action_status, current_color
        
        right_knee = pose_landmarks[25]
        right_ankle = pose_landmarks[27]

       
        is_right_ankle_up = right_ankle.y < (right_knee.y - 0.02)

        
        new_step_detected = False
        if is_right_ankle_up and not self.right_ankle_was_up:
            new_step_detected = True

        
        if new_step_detected:
            if self.last_right_step_time > 0:
                self.right_step_interval = current_time - self.last_right_step_time
            self.last_right_step_time = current_time
            self.is_moving_right = True
            self.last_right_active_time = current_time

       
        self.right_ankle_was_up = is_right_ankle_up

       
        if is_right_ankle_up:
            self.last_right_active_time = current_time
            self.is_moving_right = True

        
        if current_time - self.last_right_active_time > self.stop_timeout:
            self.is_moving_right = False
            self.right_step_interval = 2.0

        
        if self.is_moving_right:
            if self.right_step_interval < 1.0:
                action_status += " | SPRINT RIGHT"
                current_color = (0, 0, 255)
            else:
                action_status += " | WALK RIGHT"
                current_color = (0, 255, 0)
            
            move_character("RIGHT")
        else:
            is_forward_active = current_time < getattr(self, 'move_until_time', 0)
            if not is_forward_active and not getattr(self, 'is_moving_left', False):
                move_character("STOP")
                
        
        return action_status, current_color
    
    def process_moving_left(self, action_status, current_color, pose_landmarks):
        if not pose_landmarks:
            return action_status, current_color

        current_time = time.time()
        if not self.is_body_upright(pose_landmarks):
            return action_status, current_color
        
        left_knee = pose_landmarks[26]
        left_ankle = pose_landmarks[28]

        
        is_left_ankle_up = left_ankle.y < (left_knee.y - 0.02)

        
        new_step_detected = False
        if is_left_ankle_up and not self.left_ankle_was_up:
            new_step_detected = True

        
        if new_step_detected:
            if self.last_left_step_time > 0:
                self.left_step_interval = current_time - self.last_left_step_time
            self.last_left_step_time = current_time
            self.is_moving_left = True
            self.last_left_active_time = current_time

        
        self.left_ankle_was_up = is_left_ankle_up

        
        if is_left_ankle_up:
            self.last_left_active_time = current_time
            self.is_moving_left = True

        
        if current_time - self.last_left_active_time > self.stop_timeout:
            self.is_moving_left = False
            self.left_step_interval = 2.0

        
        if self.is_moving_left:
            if self.left_step_interval < 1.0:
                action_status += " | SPRINT LEFT"
                current_color = (0, 0, 255)
            else:
                action_status += " | WALK LEFT"
                current_color = (0, 255, 0)
            
            move_character("LEFT")
        else:
            is_forward_active = current_time < getattr(self, 'move_until_time', 0)
            if not is_forward_active and not getattr(self, 'is_moving_right', False):
                move_character("STOP")

        return action_status, current_color
    def process_flip(self, action_status, current_color, pose_landmarks):
        if not pose_landmarks:
            return action_status, current_color

        current_time = time.time()

        right_shoulder = pose_landmarks[11]
        left_shoulder = pose_landmarks[12]
        right_ankle = pose_landmarks[27]
        left_ankle = pose_landmarks[28]

        
        is_right_above = right_ankle.y < right_shoulder.y
        is_left_above = left_ankle.y < left_shoulder.y

        if is_right_above and is_left_above:
            
            if current_time - self.last_flip_time > self.flip_cooldown:
                self.last_flip_time = current_time
                action_status += " | FLIP"
                print("FLIP")
                move_character("FORWARD")
                send_input("ROLL")
                move_character("STOP")
                current_color = (255, 0, 255)  

        return action_status, current_color
    
    def process_jump(self,action_status, current_color, pose_landmarks):
        if not pose_landmarks:
            return action_status, current_color

        current_time = time.time()
        if not self.is_body_upright(pose_landmarks):
            return action_status, current_color
        
        right_hip = pose_landmarks[23]
        left_hip = pose_landmarks[24]
        right_knee = pose_landmarks[25]
        left_knee = pose_landmarks[26]

        
        is_left_knee_up = left_knee.y < (left_hip.y - 0.02)
        is_right_knee_up = right_knee.y < (right_hip.y - 0.02)

        if is_left_knee_up and is_right_knee_up:
            if current_time - self.last_jump_time > self.jump_cooldown:
                self.last_jump_time = current_time
                action_status += " | JUMP"
                print("JUMP")
                move_character("FORWARD")
                send_input("ROLL","down")
                time.sleep(1)
                send_input("ROLL","up")
                time.sleep(0.03)
                send_input("ROLL")
                move_character("STOP")
                current_color = (0, 165, 255) 
                self.current_forward_state = None
        return action_status, current_color
    
    def process_flip_legs(self,action_status, current_color, pose_landmarks):
        if not pose_landmarks:
            return action_status, current_color

        current_time = time.time()
        if not self.is_body_upright(pose_landmarks):
            return action_status, current_color
        right_knee = pose_landmarks[25]
        left_knee = pose_landmarks[26]
        right_ankle = pose_landmarks[27]
        left_ankle = pose_landmarks[28]

        is_right_ankle_high = right_ankle.y < right_knee.y
        is_left_ankle_high = left_ankle.y < left_knee.y

        if is_right_ankle_high and is_left_ankle_high:
            if current_time - self.last_flip_legs_time > self.flip_cooldown:
                self.last_flip_legs_time = current_time
                action_status += " | FLIP"
                move_character("BACKWARD")
                time.sleep(0.03)
                move_character("STOP")
                current_color = (255, 0, 255)  
                self.current_forward_state = None
        return action_status, current_color