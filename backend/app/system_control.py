from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import os
import subprocess
from AppOpener import open as open_app_name

import webbrowser

class SystemControl:
    def __init__(self):
        self.web_aliases = {
            "youtube": "https://www.youtube.com",
            "google": "https://www.google.com",
            "gmail": "https://mail.google.com",
            "spotify": "https://open.spotify.com",
            "netflix": "https://www.netflix.com",
            "chatgpt": "https://chatgpt.com",
            "gemini": "https://gemini.google.com"
        }

    def set_volume(self, level: int):
        """
        Sets system volume to a specific percentage (0-100).
        """
        try:
            # Initialize COM library (needed for threading)
            import comtypes
            comtypes.CoInitialize()
            
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            
            # Map 0-100 to scalar (0.0 to 1.0)
            scalar = max(0.0, min(1.0, level / 100.0))
            volume.SetMasterVolumeLevelScalar(scalar, None)
            return True
        except Exception as e:
            print(f"Volume Error: {e}")
            return False

    def open_application(self, app_name: str):
        """
        Tries to open an application or website by name.
        """
        app_name = app_name.lower().strip()
        
        # 1. Check Web Aliases
        if app_name in self.web_aliases:
            try:
                webbrowser.open(self.web_aliases[app_name])
                return True
            except Exception as e:
                print(f"Web Error: {e}")
                return False

        # 2. Try AppOpener
        try:
            # First try AppOpener (smart matching)
            open_app_name(app_name, match_closest=True, throw_error=True)
            return True
        except:
             # 3. Fallback to simple subprocess
            try:
                subprocess.Popen(app_name, shell=True)
                return True
            except Exception as e:
                print(f"App Error: {e}")
                return False
