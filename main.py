import cv2
from gesture_detector import GestureDetector
from mouse_controller import MouseController

def main():
    detector = GestureDetector()
    mouse = MouseController(smoothing=7)

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    print("Hand Gesture Mouse Control Started.")
    print("Press 'q' to quit.")

    while True:
        success, frame = cap.read()
        if not success:
            print("Camera read failed. Exiting...")
            break

        # Mirror flip for natural feel
        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape

        results = detector.process_frame(frame)
        current_mode = "NONE"

        if results.hand_landmarks:
            gesture = detector.get_gesture(results.hand_landmarks)
            current_mode = f"{gesture} MODE"

            # We always track the index tip now, so transitions between MOVE, DRAG, DROP are perfectly smooth
            cx, cy = detector.get_tracking_point(results.hand_landmarks, w, h, gesture)

            if gesture == "MOVE":
                if mouse.is_dragging:
                    # Keep holding drag if middle finger accidentally dips slightly
                    mouse.drag(cx, cy, w, h)
                else:
                    # Normal absolute move
                    mouse.move(cx, cy, w, h)
                mouse.reset_open_gesture()
                mouse.reset_scroll()
                mouse.reset_right_click_gesture()
                mouse.reset_zoom()

            elif gesture == "DRAG":
                # Index + Middle joined together: grab and drag
                mouse.drag(cx, cy, w, h)
                mouse.reset_open_gesture()
                mouse.reset_scroll()
                mouse.reset_right_click_gesture()
                mouse.reset_zoom()

            elif gesture == "DROP":
                # Index + Middle separated (V-sign): release the drag
                mouse.release_drag()
                mouse.move(cx, cy, w, h) # Keep moving cursor while dropped
                mouse.reset_open_gesture()
                mouse.reset_scroll()
                mouse.reset_right_click_gesture()
                mouse.reset_zoom()

            elif gesture == "OPEN":
                # All 4 fingers up: double click (after debounce)
                mouse.process_open_gesture()
                mouse.force_stop_drag()
                mouse.reset_scroll()
                mouse.reset_right_click_gesture()
                mouse.reset_zoom()

            elif gesture == "SCROLL":
                # Pinch: scroll up/down based on hand Y movement
                hand_y = detector.get_hand_center_y(results.hand_landmarks, h)
                mouse.scroll(hand_y)
                mouse.force_stop_drag()
                mouse.reset_open_gesture()
                mouse.reset_right_click_gesture()
                mouse.reset_zoom()

            elif gesture == "ZOOM":
                # Pinch middle: zoom in/out based on hand Y movement
                hand_y = detector.get_hand_center_y(results.hand_landmarks, h)
                mouse.zoom(hand_y)
                mouse.force_stop_drag()
                mouse.reset_open_gesture()
                mouse.reset_right_click_gesture()
                mouse.reset_scroll()

            elif gesture == "RIGHT_CLICK":
                # Thumb and Pinky up (Shaka sign)
                mouse.process_right_click_gesture()
                mouse.force_stop_drag()
                mouse.reset_scroll()
                mouse.reset_open_gesture()
                mouse.reset_zoom()

            else:
                # NONE (transition state)
                if mouse.is_dragging:
                    # Don't drop instantly if hand gets confused for a frame
                    mouse.drag(cx, cy, w, h)
                else:
                    mouse.reset_open_gesture()
                mouse.reset_scroll()
                mouse.reset_right_click_gesture()
                mouse.reset_zoom()

            frame = detector.draw_landmarks(frame, results)

        else:
            # No hands: release everything
            mouse.force_stop_drag()
            mouse.reset_open_gesture()
            mouse.reset_scroll()
            mouse.reset_right_click_gesture()
            mouse.reset_zoom()

        # ── UI Overlay ────────────────────────────────────────────────────
        color = (0, 255, 0) if current_mode != "NONE MODE" and current_mode != "NONE" else (0, 0, 255)
        cv2.putText(frame, current_mode, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 3)

        # Active area rectangle
        mx = int(w * 0.15)
        my = int(h * 0.15)
        cv2.rectangle(frame, (mx, my), (w - mx, h - my), (255, 255, 0), 2)
        cv2.putText(frame, "Active Area", (mx, my - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)

        # Gesture guide (bottom of frame)
        guide = [
            "1-finger: MOVE       | Idx Pinch: SCROLL",
            "2-fingers JOIN: DRAG | 2-fingers SEPARATE: DROP",
            "Open Hand: DBL CLICK | Thumb+Pinky: R-CLICK",
            "Fist: ZOOM"
        ]
        for i, line in enumerate(guide):
            cv2.putText(frame, line, (10, h - 55 + i*25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)

        cv2.imshow("Hand Gesture Mouse Control", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
