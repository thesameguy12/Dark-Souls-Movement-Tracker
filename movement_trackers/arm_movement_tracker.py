from input_manager import send_input

class ArmMovementTracker:
    def __init__(self):
        self.left_shield_active = False
        self.right_shield_active = True
        self.right_arm_swing_ready = 0
        self.left_arm_swing_ready = 0
        self.left_arm_parry_ready = 0

        self.right_swing_timer = 0
        self.right_sheild_timer=0
        self.left_swing_timer = 0
        self.left_parry_timer = 0

        self.max_swing_frames = 20
    def process_right_arm_swing(self, action_status, current_color, right_wrist, right_shoulder, right_elbow):
        x_tolerance = 0.2
        is_wrist_x_aligned = abs(right_wrist.x - right_shoulder.x) < x_tolerance
        is_right_arm_raised = (
            right_wrist.y < (right_shoulder.y - 0.15) and 
            right_elbow.y < (right_shoulder.y - 0.15) and
            is_wrist_x_aligned
        )
        
        is_right_arm_lowered = (
            right_wrist.y > (right_shoulder.y + 0.15) and 
            right_elbow.y > (right_shoulder.y + 0.15) and
            is_wrist_x_aligned
        )
        
        if is_right_arm_raised:
            self.right_arm_swing_ready = 1 
            self.right_swing_timer = 0
            
        elif self.right_arm_swing_ready == 1:
            self.right_swing_timer += 1
            if is_right_arm_lowered and self.right_swing_timer <= self.max_swing_frames:
                self.right_arm_swing_ready = 0
                self.right_swing_timer = 0
                action_status += " | RIGHT ARM SWING"
                current_color = (0, 255, 0)  
                send_input("LIGHT_ATTACK")
            elif self.right_swing_timer > self.max_swing_frames:
                self.right_arm_swing_ready = 0
                self.right_swing_timer = 0
        return action_status, current_color
    
    def process_left_arm_swing(self, action_status, current_color, left_wrist, left_shoulder, left_elbow):
        x_tolerance = 0.12
        is_wrist_x_aligned = abs(left_wrist.x - left_shoulder.x) < x_tolerance
        is_left_arm_raised = (
            left_wrist.y < (left_shoulder.y - 0.15) and 
            left_elbow.y < (left_shoulder.y - 0.15) and
            is_wrist_x_aligned
        )
        
        is_left_arm_lowered = (
            left_wrist.y > (left_shoulder.y + 0.15) and 
            left_elbow.y > (left_shoulder.y + 0.15) and
            is_wrist_x_aligned
        )
        
        if is_left_arm_raised:
            self.left_arm_swing_ready = 1 
            self.left_swing_timer = 0
            
        elif self.left_arm_swing_ready == 1:
            self.left_swing_timer += 1
            if is_left_arm_lowered and self.left_swing_timer <= self.max_swing_frames:
                self.left_arm_swing_ready = 0
                self.left_swing_timer = 0
                action_status += " | LEFT ARM SWING"
                current_color = (255, 0, 0)  
            elif self.left_swing_timer > self.max_swing_frames:
                self.left_arm_swing_ready = 0
                self.left_swing_timer = 0
        return action_status, current_color
    
    def process_left_arm_shield(self, action_status, current_color, left_wrist, left_shoulder, left_elbow):
        y_tolerance = 0.05 
        is_wrist_y_aligned = abs(left_elbow.y - left_wrist.y) < y_tolerance
        
        is_left_arm_shielding = (
            left_wrist.x > left_elbow.x and
            is_wrist_y_aligned
        )
        if is_left_arm_shielding:
            action_status += "| LEFT ARM SHIELD"
            current_color = (255, 0, 0)  
            
            if not self.left_shield_active:
                send_input("SHIELD", "down")
                self.left_shield_active = True
                
            self.left_arm_parry_ready = 1
        else:
            
            if self.left_shield_active:
                send_input("SHIELD", "up")
                self.left_shield_active = False
        return action_status, current_color
    
    def process_right_arm_shield(self, action_status, current_color, right_wrist, right_shoulder, right_elbow):
        y_tolerance = 0.05 
        is_wrist_y_aligned = abs(right_elbow.y - right_wrist.y) < y_tolerance
        
        is_right_arm_shielding = (
            right_wrist.x < (right_elbow.x-0.05) and
            is_wrist_y_aligned
        )
        if is_right_arm_shielding:
            action_status += "| RIGHT ARM SHIELD"
            if not self.right_shield_active:
                self.right_sheild_timer=0
                self.right_shield_active=True
            self.right_sheild_timer+=1
        if self.right_shield_active and self.right_sheild_timer>15:
            send_input("TWO_HAND")
            self.right_shield_active=False

        return action_status, current_color
    def process_left_arm_parry(self, action_status, current_color, left_wrist, left_shoulder, left_elbow):
        
        y_tolerance = 0.20 
        is_wrist_y_aligned = abs(left_elbow.y - left_wrist.y) < y_tolerance
        
        is_left_arm_out_left = (
            left_wrist.x < (left_shoulder.x - 0.15) and
            is_wrist_y_aligned
        )
        
        if self.left_arm_parry_ready == 1:
            self.left_parry_timer += 1
            
            if is_left_arm_out_left and self.left_parry_timer <= self.max_swing_frames:
                self.left_arm_parry_ready = 0
                self.left_parry_timer = 0  
                action_status += " | LEFT ARM PARRY"
                send_input("PARRY")
                current_color = (255, 0, 0)  
                
            elif self.left_parry_timer > self.max_swing_frames:
                self.left_arm_parry_ready = 0
                self.left_parry_timer = 0
            
        return action_status, current_color