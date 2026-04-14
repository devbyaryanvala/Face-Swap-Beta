import cv2
import insightface
from insightface.app import FaceAnalysis
import os
import time
import sys
import traceback

from core.virtual_cam import VirtualCamOutput

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

def plaster_mask():
    try:
        print("[*] Loading fast face detector...")
        app = FaceAnalysis(name='buffalo_l', allowed_modules=['detection'], providers=['CPUExecutionProvider'])
        app.prepare(ctx_id=0, det_size=(320, 320))
        
        png_path = os.path.join(ROOT_DIR, "assets", "modi.png")
        jpg_path = os.path.join(ROOT_DIR, "assets", "modi.jpg")
        
        img_path = png_path if os.path.exists(png_path) else jpg_path
            
        mask_img = cv2.imread(img_path, cv2.IMREAD_UNCHANGED)
        if mask_img is None:
            print(f"[!] Couldn't load {img_path}")
            return
            
        has_alpha = mask_img.shape[2] == 4 if len(mask_img.shape) > 2 else False
            
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        print("[*] Connecting to Virtual Camera...")
        vcam = VirtualCamOutput(width=1280, height=720, fps=30)
        
        if not vcam.is_active:
            print("[!] Virtual Camera not ready. Falling back to local preview Window.")
            preview = True
        else:
            print("[*] Routing perfectly to Virtual Camera!")
            preview = False

        fps_timer = time.time()
        frames_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            faces = app.get(frame)
            if faces:
                bbox = faces[0].bbox.astype(int)
                padding = 40
                
                x1, y1 = bbox[0] - padding, bbox[1] - (padding * 2) 
                x2, y2 = bbox[2] + padding, bbox[3] + padding
                
                h, w = frame.shape[:2]
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(w, x2), min(h, y2)
                
                face_w = x2 - x1
                face_h = y2 - y1
                
                if face_w > 0 and face_h > 0:
                    resized_mask = cv2.resize(mask_img, (face_w, face_h))
                    
                    if has_alpha:
                        alpha_mask = resized_mask[:, :, 3] / 255.0
                        alpha_inv = 1.0 - alpha_mask
                        mask_bgr = resized_mask[:, :, 0:3]
                        roi = frame[y1:y2, x1:x2]
                        for c in range(3):
                            roi[:, :, c] = (alpha_mask * mask_bgr[:, :, c] + alpha_inv * roi[:, :, c])
                    else:
                        frame[y1:y2, x1:x2] = resized_mask
                    
            if preview:
                cv2.imshow("Modi Plaster", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            else:
                vcam.send_frame(frame)
            
            frames_count += 1
            if time.time() - fps_timer >= 1.0:
                frames_count = 0
                fps_timer = time.time()
                
        cap.release()
        if not preview:
            vcam.close()
        cv2.destroyAllWindows()
        
    except Exception as e:
        with open(os.path.join(ROOT_DIR, "plaster_crash.log"), "w") as f:
            f.write(traceback.format_exc())

if __name__ == "__main__":
    plaster_mask()
