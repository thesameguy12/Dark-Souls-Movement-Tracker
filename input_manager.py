# D:\projects\ds irl movement\input_manager.py
import vgamepad as vg
from config import KEYBINDS,SENSITIVITY,WALK_SPEED
import time
gamepad = vg.VX360Gamepad()

def send_input(action_name, state="press"):
    if action_name in KEYBINDS:
        target_button = KEYBINDS[action_name]
        if target_button in ["RIGHT_TRIGGER", "LEFT_TRIGGER"]:

            trigger_val = 255 if state in ["down", "press"] else 0
            
            if target_button == "RIGHT_TRIGGER":
                gamepad.right_trigger(value=trigger_val)
            elif target_button == "LEFT_TRIGGER":
                gamepad.left_trigger(value=trigger_val)
            gamepad.update()
            
            if state == "press":
                time.sleep(0.03)
                if target_button == "RIGHT_TRIGGER":
                    gamepad.right_trigger(value=0)
                elif target_button == "LEFT_TRIGGER":
                    gamepad.left_trigger(value=0)
                gamepad.update()
        elif target_button is not None:
            button_int = int(target_button.value) if hasattr(target_button, 'value') else int(target_button)
            
            if state in ["down", "press"]:
                gamepad.press_button(button=button_int)
                gamepad.update()
                
            if state == "up":
                gamepad.release_button(button=button_int)
                gamepad.update()
                
            if state == "press":
                time.sleep(0.03)  
                gamepad.release_button(button=button_int)
                gamepad.update()

def aim_camera(direction="",x_value=0.0,y_value=0.0):
    turn_speed =SENSITIVITY
    if direction == "LEFT":
        gamepad.right_joystick_float(x_value_float=-turn_speed, y_value_float=0.0)
    elif direction == "RIGHT":
        gamepad.right_joystick_float(x_value_float=turn_speed, y_value_float=0.0)
    elif direction == "UP":
        gamepad.right_joystick_float(x_value_float=0.0, y_value_float=turn_speed)
    elif direction == "DOWN":
        gamepad.right_joystick_float(x_value_float=0.0, y_value_float=-turn_speed)
    elif direction == "CENTER":
        gamepad.right_joystick_float(x_value_float=0.0, y_value_float=0.0)
    else:
        gamepad.right_joystick_float(x_value_float=x_value, y_value_float=y_value)
    gamepad.update()

def move_character(direction):
    walk_speed=WALK_SPEED
    if direction == "FORWARD":
        gamepad.left_joystick_float(x_value_float=0.0, y_value_float=walk_speed)
    elif direction == "BACKWARD":
        gamepad.left_joystick_float(x_value_float=0.0, y_value_float=-walk_speed)
    elif direction == "LEFT":
        gamepad.left_joystick_float(x_value_float=-walk_speed, y_value_float=0.0)
    elif direction == "RIGHT":
        gamepad.left_joystick_float(x_value_float=walk_speed, y_value_float=0.0)
    elif direction == "STOP":
        gamepad.left_joystick_float(x_value_float=0.0, y_value_float=0.0)
        
    gamepad.update()