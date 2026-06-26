#
# This module contains wake-word functionality with Porcupine API
#
# Made by Minkx1
#

import asyncio
import inspect
import json
import os
from typing import Callable

from livekit.wakeword import WakeWordListener, WakeWordModel


class WakeWordDetection:
    PATH: str = "data/models/WakeWord/"  # path to configuration and models of OWW
    WAKEWORDS: dict[str, str] = {}
    FRAME: int = 1280  # audio frame size
    THRESHOLD: float = 0.7

    with open(os.path.join(PATH, "config.json"), "r") as f:
        WAKEWORDS = json.load(f)["wakewords"]  # Loading wakewords models path

    def __init__(self, wakeword: str = "Hey Livekit") -> None:
        self.wakeword = wakeword
        self.model_path: str | None = WakeWordDetection.WAKEWORDS.get(
            self.wakeword, None
        )
        if self.model_path is None:
            raise ValueError(
                f"[WakeWordDetection] Wakeword {self.wakeword} is not in wakewords list. Please check file {os.path.join(WakeWordDetection.PATH, 'wakewords.json')}"
            )

        full_path = os.path.join(WakeWordDetection.PATH, self.model_path)
        self.oww_name = os.path.splitext(self.model_path)[0]

        print(f"[WakeWord] Loading SINGLE model: '{self.oww_name}'")
        self.model = WakeWordModel(models=[full_path])

        self.listener = None

    async def listen(self) -> bool:
        """
        Returns `True` if wakeword was said.
        """
        async with WakeWordListener(
            self.model, threshold=WakeWordDetection.THRESHOLD, debounce=2.0
        ) as listener:
            while True:
                detection = await listener.wait_for_detection()

                print(
                    f"\n[WakeWord] Triggered! Detected: {detection.name} (Confidence: {detection.confidence:.2f})"
                )
                return True

    async def _main(self, call_back: Callable):
        try:
            while True:
                if await self.listen():
                    # Here we do smth
                    if inspect.iscoroutinefunction(call_back):
                        await call_back()
                    else:
                        call_back()

                    # await asyncio.sleep(1)

        except KeyboardInterrupt:
            print("\n[WakeWord] Shutting down...")

    def main_loop(self, call_back: Callable):
        try:
            asyncio.run(self._main(call_back))
        except KeyboardInterrupt:
            pass
