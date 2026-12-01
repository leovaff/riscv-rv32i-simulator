from bus import IO_START, Bus

TIMER_ADDRESS = IO_START
KEYBOARD_ADDRESS = IO_START + 4


class Timer:
    def __init__(self, bus: Bus):
        self.bus = bus
        self.interval = 0
        self.counter = 0

    def read(self) -> int:
        return self.interval

    def write(self, value: int) -> None:
        self.interval = value
        self.counter = 0

    def tick(self) -> None:
        if self.interval == 0:
            return

        self.counter += 1
        if self.counter >= self.interval:
            self.counter = 0
            self.bus.request_interrupt()


class Keyboard:
    def __init__(self, bus: Bus):
        self.bus = bus
        self.keys = []

    def press(self, key: str) -> None:
        if key == "\r":
            key = "\n"
        if len(key) != 1 or not (32 <= ord(key) < 127 or key == "\n"):
            return
        self.keys.append(ord(key))
        self.bus.request_interrupt()

    def read(self) -> int:
        if not self.keys:
            return 0
        return self.keys.pop(0)

    def write(self, value: int) -> None:
        self.keys.clear()
