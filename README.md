# Hand Gesture Mouse Controller

A Python-based application that allows you to control your computer's mouse using hand gestures captured by your webcam. It uses **MediaPipe** for robust hand tracking and **PyAutoGUI** for simulating mouse events.

## Features

- **Move Cursor:** Point with your index finger.
- **Drag & Drop:** 
  - **Drag:** Join your index and middle fingers together.
  - **Drop:** Separate your index and middle fingers (V-sign).
- **Double Click:** Open your hand completely (all fingers extended).
- **Right Click:** Extend your thumb and pinky (Shaka sign).
- **Scroll:** Pinch with your thumb and index finger, then move your hand up/down.
- **Zoom:** Make a fist and move your hand up/down (simulates `Ctrl + Scroll`).

## Requirements

Ensure you have Python 3.x installed. Then install the required dependencies:

```bash
pip install -r requirements.txt
```

### Dependencies
- `opencv-python`
- `mediapipe` (< 1.0.0)
- `pyautogui`
- `numpy`

## Usage

1. Make sure your webcam is connected.
2. Run the main script:
   ```bash
   python main.py
   ```
3. A window will open showing your camera feed. Keep your hand within the "Active Area" box for best tracking.
4. Perform the gestures to control the mouse.
5. Press `q` to quit the application.

## Files

- `main.py`: The entry point that captures video, reads gestures, and sends mouse commands.
- `gesture_detector.py`: Uses MediaPipe to detect hand landmarks and interpret gestures.
- `mouse_controller.py`: Uses PyAutoGUI to move the mouse, click, drag, scroll, and zoom smoothly.
- `hand_landmarker.task`: The MediaPipe pre-trained model file used for hand tracking.

## Disclaimer

The program takes control of your mouse cursor. If you lose control or the program glitches, move your real mouse to the corner of your screen (PyAutoGUI failsafe, if enabled) or stop the script from your terminal.
