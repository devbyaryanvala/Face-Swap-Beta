import cv2
import time
import os
import traceback

from core.virtual_cam import VirtualCamOutput

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

def passthrough():
    try:
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        vcam = VirtualCamOutput(width=1280, height=720, fps=30)
        
        if not vcam.is_active:
            print("[!] Virtual Camera not ready.")
            cap.release()
            return
            
        print("[*] Passthrough started. Normal camera feed routing to Virtual Camera.")
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            # Immediately send untouched frame to Discord/Zoom
            vcam.send_frame(frame)
            
        cap.release()
        vcam.close()
        
    except Exception as e:
        with open(os.path.join(ROOT_DIR, "passthrough_crash.log"), "w") as f:
            f.write(traceback.format_exc())

if __name__ == "__main__":
    passthrough()
