
from winrt.windows.devices.radios import (
    Radio,
    RadioKind,
    RadioState
)


class WiFiController:

    def __init__(self):
        self.radio = None

    async def initialize(self):
        radios = await Radio.get_radios_async()

        for radio in radios:
            if radio.kind == RadioKind.WI_FI:
                self.radio = radio
                return True

        return False

    async def enable(self):
        if self.radio is None:
            return False

        access = await Radio.request_access_async()

        if access != 0:
            return False

        result = await self.radio.set_state_async(
            RadioState.ON
        )

        return result == 0

    async def disable(self):
        if self.radio is None:
            return False

        access = await Radio.request_access_async()

        if access != 0:
            return False

        result = await self.radio.set_state_async(
            RadioState.OFF
        )

        return result == 0

    def get_status(self):
        if self.radio is None:
            return None

        return self.radio.state == RadioState.ON


async def main():
    wifi = WiFiController()

    if await wifi.initialize():
        print("Current:", wifi.get_status())

        await wifi.disable()
        print("WiFi disabled")

        await wifi.enable()
        print("WiFi enabled")
