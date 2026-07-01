from input_manager import aim_camera
from config import MIN_SENSITIVITY,MAX_SENSITIVITY
class HeadMovementTracker:
    
    def process_head_lean(self, action_status, current_color,nose,left_ear, right_ear, left_bound_x, right_bound_x):
        min_sens =  MIN_SENSITIVITY 
        max_sens = MAX_SENSITIVITY
               
        max_lean_dist_x = 0.12  
        max_deflect_dist_y = 0.50 

        joystick_x = 0.0
        joystick_y = 0.0
        
        if nose.x < left_bound_x:
            action_status += " LEANING LEFT"
            current_color = (255, 255, 0)
            
            deflection = left_bound_x - nose.x
            pct = min(deflection / max_lean_dist_x, 1.0)
            
            joystick_x = -(min_sens + pct * (max_sens - min_sens))

        elif nose.x > right_bound_x:
            action_status += " LEANING RIGHT"
            current_color = (0, 255, 255)
            
            deflection = nose.x - right_bound_x
            pct = min(deflection / max_lean_dist_x, 1.0)
            joystick_x = min_sens + pct * (max_sens - min_sens)

        ear_dist = abs(right_ear.x - left_ear.x)
        if ear_dist == 0: 
            ear_dist = 0.01 
            
        ear_center_y = (left_ear.y + right_ear.y) / 2
        vertical_offset = (nose.y - ear_center_y) / ear_dist

        look_up_threshold = -0.1
        look_down_threshold = 0.8

        if vertical_offset < look_up_threshold:
            action_status += " | LOOKING UP"
            current_color = (0, 255, 0)
            
            deflection = look_up_threshold - vertical_offset
            pct = min(deflection / max_deflect_dist_y, 1.0)
            joystick_y = min_sens + pct * (max_sens - min_sens)

        elif vertical_offset > look_down_threshold:
            action_status += " | LOOKING DOWN"
            current_color = (0, 0, 255)
            
            deflection = vertical_offset - look_down_threshold
            pct = min(deflection / max_deflect_dist_y, 1.0)
            joystick_y = -(min_sens + pct * (max_sens - min_sens))        
        aim_camera(x_value=joystick_x, y_value=joystick_y)
        return action_status, current_color
    """
        if nose.x < left_bound_x:

            action_status += " LEANING LEFT"

            current_color = (255, 255, 0)  

            aim_camera("LEFT")

        elif nose.x > right_bound_x:

            action_status += " LEANING RIGHT"

            current_color = (0, 255, 255)  

            aim_camera("RIGHT")

        else:

            horizontal_neutral = True

        ear_dist = abs(right_ear.x - left_ear.x)

        if ear_dist == 0:

            ear_dist = 0.01

           

        ear_center_y = (left_ear.y + right_ear.y) / 2

       

       

        vertical_offset = (nose.y - ear_center_y) / ear_dist



        look_up_threshold = -0.1

        look_down_threshold = 0.8



        if vertical_offset < look_up_threshold:

            action_status += " | LOOKING UP"

            current_color = (0, 255, 0)  

            aim_camera("UP")

        elif vertical_offset > look_down_threshold:

            action_status += " | LOOKING DOWN"

            current_color = (0, 0, 255)  

            aim_camera("DOWN")

        else:

            vertical_neutral = True

        if 'horizontal_neutral' in locals() and 'vertical_neutral' in locals():

            aim_camera("CENTER")

        return action_status, current_color
    """