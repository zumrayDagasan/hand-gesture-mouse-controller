import cv2
import math
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

class GestureDetector:
    def __init__(self, model_asset_path='hand_landmarker.task', min_detection_confidence=0.7, min_tracking_confidence=0.7):
        base_options = python.BaseOptions(model_asset_path=model_asset_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=1,
            min_hand_detection_confidence=min_detection_confidence,
            min_hand_presence_confidence=min_tracking_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.pinch_threshold = 0.05

    def process_frame(self, frame):
        rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_image)
        return self.detector.detect(mp_image)

    def draw_landmarks(self, frame, detection_result):
        if detection_result.hand_landmarks:
            for hand_landmarks in detection_result.hand_landmarks:
                h, w, c = frame.shape
                connections = [
                    (0, 1), (1, 2), (2, 3), (3, 4), # Thumb
                    (0, 5), (5, 6), (6, 7), (7, 8), # Index
                    (5, 9), (9, 10), (10, 11), (11, 12), # Middle
                    (9, 13), (13, 14), (14, 15), (15, 16), # Ring
                    (13, 17), (17, 18), (18, 19), (19, 20), (0, 17) # Pinky
                ]
                for connection in connections:
                    start_point = hand_landmarks[connection[0]]
                    end_point = hand_landmarks[connection[1]]
                    cx1, cy1 = int(start_point.x * w), int(start_point.y * h)
                    cx2, cy2 = int(end_point.x * w), int(end_point.y * h)
                    cv2.line(frame, (cx1, cy1), (cx2, cy2), (200, 200, 200), 2)
                for landmark in hand_landmarks:
                    cx, cy = int(landmark.x * w), int(landmark.y * h)
                    cv2.circle(frame, (cx, cy), 4, (0, 255, 0), -1)
        return frame

    def get_gesture(self, hand_landmarks_list):
        if not hand_landmarks_list:
            return "NONE"
            
        hand_landmarks = hand_landmarks_list[0]
        
        # Calculate if fingers are open
        fingers = []
        # Index, Middle, Ring, Pinky
        fingers.append(1 if hand_landmarks[8].y < hand_landmarks[6].y else 0)  # Use PIP joint (6) for robust open check
        fingers.append(1 if hand_landmarks[12].y < hand_landmarks[10].y else 0)
        fingers.append(1 if hand_landmarks[16].y < hand_landmarks[14].y else 0)
        fingers.append(1 if hand_landmarks[20].y < hand_landmarks[18].y else 0)

        # 1. ZOOM (Fist: All fingers closed)
        # Check this first so a fist isn't accidentally detected as a pinch
        if sum(fingers) == 0:
            return "ZOOM"

        thumb_tip = hand_landmarks[4]
        index_tip = hand_landmarks[8]

        # 2. DRAG and DROP (Index + Middle open)
        if fingers == [1, 1, 0, 0]:
            middle_tip = hand_landmarks[12]
            dist_fingers = math.hypot(index_tip.x - middle_tip.x, index_tip.y - middle_tip.y)
            
            # If index and middle are joined together closely
            if dist_fingers < 0.08:  
                return "DRAG"
            else:
                # If they are separated (V-sign)
                return "DROP"

        # 3. PINCH (SCROLL)
        dist_pinch = math.hypot(thumb_tip.x - index_tip.x, thumb_tip.y - index_tip.y)
        if dist_pinch < self.pinch_threshold:
            return "SCROLL"

        # 4. OPEN (DOUBLE CLICK)
        if sum(fingers) == 4:
            return "OPEN"

        # 5. MOVE (Only index open)
        if fingers == [1, 0, 0, 0]:
            return "MOVE"
            
        # 6. RIGHT CLICK (Thumb and Pinky open, others closed)
        if fingers == [0, 0, 0, 1]:
            # Basic check for thumb extended: distance from thumb tip to index base (MCP)
            index_base = hand_landmarks[5]
            dist_thumb = math.hypot(thumb_tip.x - index_base.x, thumb_tip.y - index_base.y)
            if dist_thumb > 0.1: # Thumb is extended
                return "RIGHT_CLICK"

        return "NONE"

    def get_tracking_point(self, hand_landmarks_list, img_width, img_height, gesture):
        """Returns the point to track. We always track the index tip for seamless transitions."""
        hand_landmarks = hand_landmarks_list[0]
        pt = hand_landmarks[8]  # Index Tip
        return int(pt.x * img_width), int(pt.y * img_height)

    def get_hand_center_y(self, hand_landmarks_list, img_height):
        hand_landmarks = hand_landmarks_list[0]
        mcp_y = (hand_landmarks[5].y + hand_landmarks[9].y + hand_landmarks[13].y) / 3
        return int(mcp_y * img_height)
