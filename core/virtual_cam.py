import pyvirtualcam
import cv2

class VirtualCamOutput:
    def __init__(self, width=1280, height=720, fps=30):
        self.width = width
        self.height = height
        self.fps = fps
        try:
            # BGR format is used widely by OpenCV, which pyvirtualcam supports explicitly
            self.cam = pyvirtualcam.Camera(width=width, height=height, fps=fps, fmt=pyvirtualcam.PixelFormat.BGR)
            self.is_active = True
            print(f"Virtual camera started: {self.cam.device} ({width}x{height} @ {fps}fps)")
        except Exception as e:
            print(f"\n[!] Virtual camera error: {e}")
            print("[!] Please ensure you have OBS Studio installed and have clicked 'Start Virtual Camera' at least once, or install Unity Virtual Cam.")
            self.is_active = False

    def send_frame(self, frame):
        if not self.is_active:
            return

        # Ensure frame matches Virtual Cam resolution to prevent crashes
        h, w = frame.shape[:2]
        if w != self.width or h != self.height:
            frame = cv2.resize(frame, (self.width, self.height))
            
        self.cam.send(frame)
        self.cam.sleep_until_next_frame()

    def close(self):
        if self.is_active:
            self.cam.close()
            self.is_active = False
