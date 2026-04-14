import time
import cv2
import threading
import os
import glob

# Add CUDA DLL directories from the local virtual environment so ONNX Runtime can find them
site_packages_nvidia = os.path.join(os.path.dirname(os.path.abspath(__file__)), "venv", "Lib", "site-packages", "nvidia")
if os.path.exists(site_packages_nvidia):
    nv_paths = glob.glob(os.path.join(site_packages_nvidia, "*", "bin"))
    for dirpath in nv_paths:
        os.add_dll_directory(dirpath)
    os.environ["PATH"] = os.pathsep.join(nv_paths) + os.pathsep + os.environ.get("PATH", "")

from core.camera import CameraCapture
from core.ml_pipeline import AdaptiveFaceSwapPipeline
from core.virtual_cam import VirtualCamOutput
from core.hardware import AdaptivePerformanceSystem

def main():
    print("====================================")
    print("   FaceCam - Adaptive Edition v4.0  ")
    print("====================================")
    
    # 1. Start Hardware Tracker
    perf = AdaptivePerformanceSystem()
    # perf.mode = "Lite" # Defaulting explicitly to Lite for stability on first launch
    perf.mode = "High" # Defaulting explicitly to Lite for stability on first launch
    # perf.mode = "Ultra" # Defaulting explicitly to Lite for stability on first launch
    
    # 2. Initialize Camera
    print("[*] Opening physical webcam...")
    cam = CameraCapture(0)
    cam.start()
    
    # 3. Initialize ML Pipeline
    print("[*] Loading AI Models (InsightFace + ONNX)...")
    try:
        pipeline = AdaptiveFaceSwapPipeline(swap_model_path="assets/inswapper_128.onnx", target_img_path="assets/elon.jpg", providers=['CUDAExecutionProvider', 'CPUExecutionProvider'])
    except Exception as e:
        print(f"[!] Error loading AI pipeline: {e}")
        cam.stop()
        return
        
    # 4. Initialize Virtual Cam
    print("[*] Connecting to Virtual Camera...")
    vcam = VirtualCamOutput(width=1280, height=720, fps=30)
    
    if not vcam.is_active:
        print("[!] Virtual Camera not detected. Falling back to local preview window.")
        print("[*] Press 'q' in the preview window to exit.")
        preview = True
    else:
        print("[*] Virtual Stream is active. You can select 'OBS Virtual Camera' in Discord/Zoom!")
        print("[*] Press Ctrl+C in this terminal to stop.")
        preview = False
        
    print("\n>>> Stream Running! <<<\n")
    
    fps_timer = time.time()
    frames_processed = 0

    try:
        while True:
            # Get latest frame
            frame = cam.get_latest_frame()
            if frame is None:
                time.sleep(0.01) # Small sleep to prevent CPU hogging while waiting for camera
                continue
                
            # Process Frame through ML Pipeline
            try:
                result = pipeline.process_frame(frame, perf.mode)
            except Exception as e:
                # If pipeline crashes for some reason, just pass original frame
                result = frame
            
            # Send to output
            if vcam.is_active:
                vcam.send_frame(result)
            
            cv2.imshow("FaceSwap Beta - Local Preview", result)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
            # Basic FPS Tracking logic to feed back to hardware logic
            frames_processed += 1
            if time.time() - fps_timer >= 1.0:
                current_fps = frames_processed
                perf.update_fps(current_fps)
                print(f"[Mode: {perf.mode} | HW: GPU] Current FPS: {current_fps}", end='\r')
                frames_processed = 0
                fps_timer = time.time()
                
    except KeyboardInterrupt:
        print("\n\n[*] Stopping FaceSwap Beta gracefully...")
    finally:
        cam.stop()
        if vcam.is_active:
            vcam.close()
        cv2.destroyAllWindows()
        print("[*] Shutdown complete.")

if __name__ == "__main__":
    main()
