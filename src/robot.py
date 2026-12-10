import json, os, threading, time
import Jetson.GPIO as GPIO

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "robot_config.json")
DEFAULTS = {"left_sign": 1, "right_sign": 1, "turn_sign": 1,
            "duty": 60, "deg_per_sec": 60.0, "brake_s": 0.12}
MAX_SPIN_SECONDS = 4.0               # safety cap on any single spin

# Board pin numbers from the wiring table
LEFT  = {"en": 29, "a": 31, "b": 37}   # ENA, IN1, IN2  (motor on OUT1/OUT2)
RIGHT = {"en": 32, "a": 15, "b": 33}   # ENB, IN3, IN4  (motor on OUT3/OUT4)


class SoftPWM:
    """Software PWM on any output pin, using a background thread."""
    def __init__(self, pin, hz=100):
        self.pin, self.period, self.duty, self._run = pin, 1.0 / hz, 0.0, True
        self._t = threading.Thread(target=self._loop, daemon=True)
        self._t.start()

    def _loop(self):
        while self._run:
            d = self.duty
            if d <= 0:
                GPIO.output(self.pin, GPIO.LOW);  time.sleep(self.period)
            elif d >= 100:
                GPIO.output(self.pin, GPIO.HIGH); time.sleep(self.period)
            else:
                GPIO.output(self.pin, GPIO.HIGH); time.sleep(self.period * d / 100)
                GPIO.output(self.pin, GPIO.LOW);  time.sleep(self.period * (1 - d / 100))

    def stop(self):
        self._run = False
        self._t.join(1)
        GPIO.output(self.pin, GPIO.LOW)


class Drive:
    def __init__(self, cfg_path=CONFIG_PATH):
        self.cfg_path = cfg_path
        self.cfg = dict(DEFAULTS)
        if os.path.exists(cfg_path):
            self.cfg.update(json.load(open(cfg_path)))
        GPIO.setmode(GPIO.BOARD)
        GPIO.setup([LEFT["en"], LEFT["a"], LEFT["b"], RIGHT["en"], RIGHT["a"], RIGHT["b"]],
                   GPIO.OUT, initial=GPIO.LOW)
        self.pwm = {"L": SoftPWM(LEFT["en"]), "R": SoftPWM(RIGHT["en"])}
        self.stop()

    def save(self):
        json.dump(self.cfg, open(self.cfg_path, "w"), indent=2)

    def _set(self, side, direction, duty):
        """direction: +1 = forward, -1 = backward, 0 = off (coast)."""
        m = LEFT if side == "L" else RIGHT
        d = direction * (self.cfg["left_sign"] if side == "L" else self.cfg["right_sign"])
        GPIO.output(m["a"], GPIO.HIGH if d > 0 else GPIO.LOW)
        GPIO.output(m["b"], GPIO.HIGH if d < 0 else GPIO.LOW)
        self.pwm[side].duty = duty if d != 0 else 0

    def stop(self):
        for s in "LR":
            self._set(s, 0, 0)

    def _brake(self):
        """Short active brake (both inputs low, enable high) so it stops quickly."""
        try:
            for s in "LR":
                m = LEFT if s == "L" else RIGHT
                GPIO.output(m["a"], GPIO.LOW); GPIO.output(m["b"], GPIO.LOW)
                self.pwm[s].duty = 100
            time.sleep(self.cfg["brake_s"])
        finally:
            self.stop()

    def spin(self, direction, seconds, duty=None):
        """Spin in place for a time. +1 = clockwise (to the right), -1 = counter-clockwise."""
        duty = self.cfg["duty"] if duty is None else duty
        seconds = min(seconds, MAX_SPIN_SECONDS)
        d = direction * self.cfg["turn_sign"]
        self._set("L", d, duty)
        self._set("R", -d, duty)
        try:
            time.sleep(seconds)
        finally:
            self._brake()

    def turn(self, degrees):
        """Turn by an angle using the calibrated speed. Positive = clockwise (right)."""
        self.spin(1 if degrees > 0 else -1, abs(degrees) / self.cfg["deg_per_sec"])

    def close(self):
        self.stop()
        for p in self.pwm.values():
            p.stop()
        GPIO.cleanup()
