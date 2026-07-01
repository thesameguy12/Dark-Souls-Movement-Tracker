<h1 style="text-align:center">DarkSouls movement tracker</h1>

DarkSouls movement tracker is a program that uses your camera to track your movement and translates it to controller input. It does not necessarily have to be used with just Dark Souls, because it runs separately from the game, wich in theory allows you to use this program on any other game. 

<h2>How to use</h2>

1. Make sure you have Python 3.x installed. You can check by running:

```bash
python --version
```

2. Install the requirements from **requirements.txt**:

```bash
pip install -r requirements.txt
```

3. Now you can execute the main script:

```bash
python main.py
```

4. After the program is running, **please make sure that at least your head and knees are visible on the camera**, for best experience. 

## Movements

This is a list of all the movements that are implemented and what they do.

### Right swing

Elbow and wrist are above the shoulder, and in the next 15 frames they should be under the shoulder. This clicks **R1 shoulder**.

### Right shield

Right arm goes in sheild position. After 0.5s in that position it clicks **Y Button**.

### Left shield

Left arm goes in sheild position. This holds down **L1 Shoulder**.

### Parry

After you swing your left arm outward from the sheild postion. This clicks **L2 Trigger**.

### Head lean

Based on the nose position. When the nose is getting closer to the shoulders, the camera moves left/right (depending on the shoulder you are going towards). Up/down is based on nose position relative to your ears. This is mapped to **Right Joystick**.

### Hand on mouth

Right hand covers mouth. After 0.5s it clicks **X Button**.

### Left hand close

All five fingers are above their respective knuckels. After they go under their respecive knuckels (the hand closes), the **R3 Button** is clicked.

### Right hand close

All five fingers are above their respective knuckels. After they go under their respecive knuckels (the hand closes), the **A Button** is clicked.

### Left hand ILY

Middle and ring fingers are down while the rest are up. This triggers **the caracter turning around**. 

### Right hand ILY

Middle and ring fingers are down while the rest are up. This triggers **the caracter doing a roll (B Button)**.

### Left fingers

Putting one of the four fingers down triggers a **DPAD** click.

- Pinky -> ↑  
- Ring -> →
- Middle -> ↓
- Index -> ← 

### Right fingers

- Index -> Menu
- Middle -> Gestures

### Jogging

Putting your knee above its hip, and putting it back down, makes **the caracter take one step forward**. Continuing to do this movement will then trigger **the caracter to sprint**.

### Jump

Boath knees go above their hips. **The caracter sprints a little bit and then does a jump**.

### Right leg kicking back

Kicking back the foot so that the ankle goes above the knee. This **moves the caracter right**.

### Left leg kicking back

Kicking back the foot so that the ankle goes above the knee. This **moves the caracter left**.