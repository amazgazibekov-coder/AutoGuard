"""Учебный макет. Управление низковольтной индикацией, не автомобилем."""
from threading import RLock

class SimGPIO:
    def __init__(self):
        self.door = False
        self.outputs = (False, False, False)
    def read_door(self):
        return self.door
    def write(self, armed, alarm):
        self.outputs = (armed, alarm, alarm)
    def close(self):
        self.write(False, False)

class PiGPIO:
    def __init__(self):
        from gpiozero import Button, LED, OutputDevice
        self.devices = []
        try:
            self.door = Button(17, pull_up=True, bounce_time=0.05); self.devices.append(self.door)
            self.reset = Button(27, pull_up=True, bounce_time=0.05); self.devices.append(self.reset)
            self.green = LED(23, initial_value=False); self.devices.append(self.green)
            self.red = LED(24, initial_value=False); self.devices.append(self.red)
            self.buzzer = OutputDevice(22, initial_value=False); self.devices.append(self.buzzer)
        except Exception:
            self.close()
            raise
    def read_door(self):
        return self.door.is_pressed
    def write(self, armed, alarm):
        self.green.value = armed
        self.red.value = alarm
        self.buzzer.value = alarm
    def close(self):
        for device in reversed(self.devices):
            device.close()

class Alarm:
    def __init__(self, gpio):
        self.gpio = gpio
        self.lock = RLock()
        self.armed = False
        self.alarm = False
        self.door = False
        self.refresh()
    def refresh(self):
        with self.lock:
            self.door = bool(self.gpio.read_door())
            if self.armed and self.door:
                self.alarm = True
            self.gpio.write(self.armed, self.alarm)
            return self.snapshot()
    def snapshot(self):
        return {'armed': self.armed, 'door_open': self.door, 'alarm': self.alarm,
                'green': self.armed, 'red': self.alarm, 'buzzer': self.alarm,
                'mode': 'sim' if isinstance(self.gpio, SimGPIO) else 'gpio'}
    def arm(self):
        with self.lock:
            self.refresh()
            if self.door:
                raise ValueError('Закройте дверь перед постановкой на охрану.')
            self.armed = True
            return self.refresh()
    def disarm(self):
        with self.lock:
            self.armed = self.alarm = False
            return self.refresh()
    def reset(self):
        with self.lock:
            self.refresh()
            if self.door and self.armed:
                raise ValueError('Закройте дверь перед сбросом тревоги.')
            self.alarm = False
            return self.refresh()
    def simulate(self, door_open):
        with self.lock:
            if not isinstance(self.gpio, SimGPIO):
                raise PermissionError('Имитация доступна только в режиме sim.')
            self.gpio.door = door_open
            return self.refresh()
