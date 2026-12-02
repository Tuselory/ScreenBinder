
from ctypes import POINTER, cast
from comtypes import CLSCTX_ALL, CoInitialize
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

class VolumeController:
    def __init__(self):
        CoInitialize()

        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(
            IAudioEndpointVolume._iid_,
            CLSCTX_ALL,
            None
        )

        self.volume = cast(
            interface,
            POINTER(IAudioEndpointVolume)
        )

    def set_volume(self, value: int):
        value = max(0, min(100, value))
        self.volume.SetMasterVolumeLevelScalar(value / 100, None)

    def get_volume(self):
        return round(
            self.volume.GetMasterVolumeLevelScalar() * 100
        )

    def increase(self, value=10):
        self.set_volume(self.get_volume() + value)

    def decrease(self, value=10):
        self.set_volume(self.get_volume() - value)

    def mute(self):
        self.volume.SetMute(1, None)

    def unmute(self):
        self.volume.SetMute(0, None)
