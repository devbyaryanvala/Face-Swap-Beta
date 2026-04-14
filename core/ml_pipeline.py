import cv2
import numpy as np
import insightface
from insightface.app import FaceAnalysis

class AdaptiveFaceSwapPipeline:
    def __init__(self, swap_model_path, target_img_path, providers=['CPUExecutionProvider']):
        
        # 1. Extract Target Face Embedding perfectly ONCE using full pipeline
        print("[AI] Extracting target face embedding...")
        full_app = FaceAnalysis(name='buffalo_l', providers=providers)
        full_app.prepare(ctx_id=0, det_size=(640, 640))
        img = cv2.imread(target_img_path)
        if img is None:
            raise ValueError(f"Could not load target image at {target_img_path}")
        faces = full_app.get(img)
        if not faces:
            raise ValueError("No face detected in target image.")
        self.target_face = faces[0]
        
        # Free memory of the heavy feature extractor models
        del full_app 
        
        # 2. Setup FAST Detection-only Pipeline for Live Feed
        print("[AI] Warming up fast live detector...")
        self.live_app = FaceAnalysis(name='buffalo_l', allowed_modules=['detection'], providers=providers)
        # 320x320 is extremely fast and robust for SCRFD
        self.live_app_prepared_size = None 
        
        # 3. Load Swapper
        self.swapper = insightface.model_zoo.get_model(swap_model_path, providers=providers)
        
    def process_frame(self, frame, mode):
        original_h, original_w = frame.shape[:2]
        
        # Adaptive Scaling logic
        if mode == "Lite":
            scale_w, scale_h = 320, 240
            det_size = 320
        elif mode == "Balanced":
            scale_w, scale_h = 480, 270
            det_size = 320 # Keep det_size small for performance
        elif mode == "High":
            scale_w, scale_h = 720, 480
            det_size = 640
        elif mode == "Ultra":
            scale_w, scale_h = 1280, 720
            det_size = 640
        else:
            scale_w, scale_h = original_w, original_h
            det_size = 640

        # Optimization: Prepare app size dynamically ONLY when it changes
        expected_det_size = (det_size, det_size)
        if self.live_app_prepared_size != expected_det_size:
            self.live_app.prepare(ctx_id=0, det_size=expected_det_size)
            self.live_app_prepared_size = expected_det_size

        # Downscale visual frame if needed
        if (scale_w, scale_h) != (original_w, original_h):
            process_frame = cv2.resize(frame, (scale_w, scale_h))
        else:
            process_frame = frame.copy()

        # Extremely fast detection (no heavy embeddings extracted)
        faces = self.live_app.get(process_frame)
        if not faces:
            return frame
            
        # Swap using the single target face
        result_scaled = self.swapper.get(process_frame, faces[0], self.target_face, paste_back=True)
        
        # Upscale back to original viewport size
        if (scale_w, scale_h) != (original_w, original_h):
            result = cv2.resize(result_scaled, (original_w, original_h))
            return result
        
        return result_scaled
