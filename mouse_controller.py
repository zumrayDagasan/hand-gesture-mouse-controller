import pyautogui
import numpy as np

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0

class MouseController:
    def __init__(self, smoothing=5):
        self.screen_width, self.screen_height = pyautogui.size()

        # Moving average buffer
        self.smoothing = smoothing
        self.x_history = []
        self.y_history = []

        # ── DRAG ─────────────────────────────────────────────────────────
        self.is_dragging = False
        self.drag_start_screen = None
        self.drag_start_cam = None
        self.drop_frame_count = 0

        # ── OPEN (double click) ──────────────────────────────────────────
        self.open_frame_count = 0
        self.open_frames_threshold = 5

        # ── RIGHT CLICK ──────────────────────────────────────────────────
        self.right_click_frame_count = 0
        self.right_click_frames_threshold = 5

        # ── SCROLL ───────────────────────────────────────────────────────
        self.prev_scroll_y = None

        # ── ZOOM ─────────────────────────────────────────────────────────
        self.prev_zoom_y = None

    # ─────────────────────────────────────────────────────────────────────
    # MOVEMENT (absolute + smoothed)
    # ─────────────────────────────────────────────────────────────────────
    def map_coordinates(self, cam_x, cam_y, cam_width, cam_height):
        margin_x = int(cam_width  * 0.15)
        margin_y = int(cam_height * 0.15)
        usable_w = cam_width  - 2 * margin_x
        usable_h = cam_height - 2 * margin_y
        cam_x = max(margin_x, min(cam_x, cam_width  - margin_x))
        cam_y = max(margin_y, min(cam_y, cam_height - margin_y))
        nx = (cam_x - margin_x) / usable_w
        ny = (cam_y - margin_y) / usable_h
        return int(nx * self.screen_width), int(ny * self.screen_height)

    def smooth_coordinates(self, x, y):
        self.x_history.append(x)
        self.y_history.append(y)
        if len(self.x_history) > self.smoothing:
            self.x_history.pop(0)
            self.y_history.pop(0)
        return int(np.mean(self.x_history)), int(np.mean(self.y_history))

    def move(self, cam_x, cam_y, cam_width, cam_height):
        sx, sy = self.map_coordinates(cam_x, cam_y, cam_width, cam_height)
        sx, sy = self.smooth_coordinates(sx, sy)
        pyautogui.moveTo(sx, sy)

    # ─────────────────────────────────────────────────────────────────────
    # RELATIVE DRAG (FIST)
    # ─────────────────────────────────────────────────────────────────────
    def drag(self, cam_x, cam_y, cam_width, cam_height):
        self.drop_frame_count = 0  # actively dragging, reset drop counter
        if not self.is_dragging:
            # Sürükleme ilk başladığında, fare neredeyse orayı başlangıç kabul et
            self.drag_start_screen = pyautogui.position()
            self.drag_start_cam = (cam_x, cam_y)
            pyautogui.mouseDown()
            self.is_dragging = True
            
            # x_history ve y_history'i sıfırlamak yerine, şu anki konuma eşitle ki yumuşak geçsin
            self.x_history = [self.drag_start_screen[0]] * self.smoothing
            self.y_history = [self.drag_start_screen[1]] * self.smoothing
            return

        # Kameradaki el ne kadar kaydı?
        dx = cam_x - self.drag_start_cam[0]
        dy = cam_y - self.drag_start_cam[1]

        # Kamera koordinatlarındaki kaymayı, ekran pikseline çevir
        margin_x = int(cam_width * 0.15)
        margin_y = int(cam_height * 0.15)
        usable_w = cam_width - 2 * margin_x
        usable_h = cam_height - 2 * margin_y

        dx_screen = int((dx / usable_w) * self.screen_width)
        dy_screen = int((dy / usable_h) * self.screen_height)

        # Yeni hedef koordinat: (Fare ilk nerede tıklandıysa + Elin kayma miktarı)
        target_x = self.drag_start_screen[0] + dx_screen
        target_y = self.drag_start_screen[1] + dy_screen

        # Yumuşatma uygula
        sx, sy = self.smooth_coordinates(target_x, target_y)
        
        # Ekranın dışına çıkmasını engelle
        sx = max(0, min(sx, self.screen_width - 1))
        sy = max(0, min(sy, self.screen_height - 1))

        pyautogui.moveTo(sx, sy)

    def release_drag(self):
        """Release the drag."""
        if self.is_dragging:
            self.drop_frame_count += 1
            if self.drop_frame_count >= 3:
                pyautogui.mouseUp()
                self.is_dragging = False
                self.drop_frame_count = 0

    def force_stop_drag(self):
        """Immediately release drag for deliberate gesture switches."""
        if self.is_dragging:
            self.drop_frame_count += 1
            if self.drop_frame_count >= 3:
                pyautogui.mouseUp()
                self.is_dragging = False
                self.drop_frame_count = 0

    # ─────────────────────────────────────────────────────────────────────
    # OPEN  (double click)
    # ─────────────────────────────────────────────────────────────────────
    def process_open_gesture(self):
        self.open_frame_count += 1
        if self.open_frame_count >= self.open_frames_threshold:
            pyautogui.doubleClick()
            self.open_frame_count = -20   # cooldown

    def reset_open_gesture(self):
        if self.open_frame_count > 0:
            self.open_frame_count = 0
        elif self.open_frame_count < 0:
            self.open_frame_count += 1

    # ─────────────────────────────────────────────────────────────────────
    # RIGHT CLICK
    # ─────────────────────────────────────────────────────────────────────
    def process_right_click_gesture(self):
        self.right_click_frame_count += 1
        if self.right_click_frame_count >= self.right_click_frames_threshold:
            pyautogui.rightClick()
            self.right_click_frame_count = -20   # cooldown

    def reset_right_click_gesture(self):
        if self.right_click_frame_count > 0:
            self.right_click_frame_count = 0
        elif self.right_click_frame_count < 0:
            self.right_click_frame_count += 1

    # ─────────────────────────────────────────────────────────────────────
    # SCROLL
    # ─────────────────────────────────────────────────────────────────────
    def scroll(self, current_y):
        if self.prev_scroll_y is None:
            self.prev_scroll_y = current_y
            return
        dy = current_y - self.prev_scroll_y
        if abs(dy) > 10:
            pyautogui.scroll(-300 if dy > 0 else 300)
            self.prev_scroll_y = current_y

    def reset_scroll(self):
        self.prev_scroll_y = None

    # ─────────────────────────────────────────────────────────────────────
    # ZOOM
    # ─────────────────────────────────────────────────────────────────────
    def zoom(self, current_y):
        if self.prev_zoom_y is None:
            self.prev_zoom_y = current_y
            return
        dy = current_y - self.prev_zoom_y
        if abs(dy) > 10:
            pyautogui.keyDown('ctrl')
            pyautogui.scroll(-300 if dy > 0 else 300)
            pyautogui.keyUp('ctrl')
            self.prev_zoom_y = current_y

    def reset_zoom(self):
        self.prev_zoom_y = None
