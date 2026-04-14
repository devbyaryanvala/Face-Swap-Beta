import pystray
from PIL import Image, ImageDraw
import subprocess
import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

class TrayController:
    def __init__(self):
        self.active_process = None
        
        self.icon_image = self._create_icon_image()
        
        self.menu = pystray.Menu(
            pystray.MenuItem("🎭 Turn ON FaceSwap", self.start_plaster),
            pystray.MenuItem("👩 Turn OFF (Normal Camera)", self.stop_plaster),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("💻 Add to Windows Startup", self.add_to_startup),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("❌ Exit App Completely", self.exit_app)
        )
        
        self.icon = pystray.Icon("FaceSwap Beta", self.icon_image, "FaceSwap Beta Tray", self.menu)

    def _create_icon_image(self):
        img = Image.new('RGB', (64, 64), color='blue')
        d = ImageDraw.Draw(img)
        d.ellipse([16, 16, 48, 48], fill='yellow')
        return img

    def _kill_process(self):
        if self.active_process and self.active_process.poll() is None:
            self.active_process.terminate()
            self.active_process = None

    def start_plaster(self, icon, item):
        self._kill_process()
        python_exe = os.path.join(ROOT_DIR, "venv", "Scripts", "python.exe")
        target_script = os.path.join(ROOT_DIR, "plaster.py")
        
        from subprocess import CREATE_NO_WINDOW
        self.active_process = subprocess.Popen([python_exe, target_script], creationflags=CREATE_NO_WINDOW, cwd=ROOT_DIR)

    def stop_plaster(self, icon, item):
        self._kill_process()
        python_exe = os.path.join(ROOT_DIR, "venv", "Scripts", "python.exe")
        target_script = os.path.join(ROOT_DIR, "passthrough.py")
        
        from subprocess import CREATE_NO_WINDOW
        self.active_process = subprocess.Popen([python_exe, target_script], creationflags=CREATE_NO_WINDOW, cwd=ROOT_DIR)

    def add_to_startup(self, icon, item):
        startup_dir = os.path.join(os.environ["APPDATA"], "Microsoft", "Windows", "Start Menu", "Programs", "Startup")
        vbs_path = os.path.join(startup_dir, "FaceSwapBetaTray.vbs")
        
        pythonw_exe = os.path.join(ROOT_DIR, "venv", "Scripts", "pythonw.exe")
        tray_script = os.path.abspath(__file__)
        
        vbs_script = f'''Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "{ROOT_DIR}"
WshShell.Run """{pythonw_exe}"" ""{tray_script}""", 0, False
'''
        with open(vbs_path, "w") as f:
            f.write(vbs_script)

    def exit_app(self, icon, item):
        self._kill_process()
        self.icon.stop()

if __name__ == "__main__":
    app = TrayController()
    app.icon.run()
