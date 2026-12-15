"""Exercise the aiming-laser driver without a Raspberry Pi or a real beam."""

from pathlib import Path
import sys
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from instruments import AIM_GPIO, Aim, Hardware


class AimControl(unittest.TestCase):
    def aim(self, max_on=None):
        device = Aim(openers=(lambda: False,), max_on=max_on)
        self.addCleanup(device.close)
        writes = []
        device.ready = True
        device.backend = "test"
        device._write = lambda high: writes.append(bool(high))
        return device, writes

    def test_no_backend_keeps_the_beam_dark(self):
        device = Aim(openers=(lambda: False,), max_on=90)
        self.addCleanup(device.close)
        self.assertFalse(device.ready)
        self.assertFalse(device.on())
        self.assertFalse(device.is_on)
        self.assertFalse(device.off())

    def test_on_and_off_drive_the_pin(self):
        device, writes = self.aim()
        self.assertTrue(device.on())
        self.assertTrue(device.is_on)
        self.assertTrue(device.off())
        self.assertFalse(device.is_on)
        self.assertEqual(writes, [True, False])

    def test_off_is_idempotent(self):
        device, writes = self.aim()
        device.off()
        device.off()
        self.assertEqual(writes, [False, False])

    def test_a_failed_write_marks_the_pin_unavailable(self):
        device, _ = self.aim()

        def broken(_high):
            raise OSError("gpio chip lost")

        device._write = broken
        self.assertFalse(device.on())
        self.assertFalse(device.ready)
        self.assertFalse(device.is_on)

    def lgpio(self):
        device, writes = self.aim()
        calls = []

        class Mod:
            @staticmethod
            def tx_pwm(handle, gpio, frequency, duty):
                calls.append((handle, gpio, frequency, duty))

        device.backend = "lgpio"
        device._handle = 7
        device._mod = Mod
        return device, writes, calls

    def test_pwm_drives_a_duty_and_stops_on_off(self):
        device, writes, calls = self.lgpio()
        self.assertTrue(device.supports_pwm)
        self.assertTrue(device.pwm(1000, 30))
        self.assertEqual(calls, [(7, AIM_GPIO, 1000, 30.0)])
        self.assertTrue(device.is_on)
        device.off()
        self.assertEqual(calls[-1], (7, AIM_GPIO, 0, 0))
        self.assertEqual(writes, [False])

    def test_a_failed_pwm_keeps_the_pin_usable_for_steady_tones(self):
        device, _, _ = self.lgpio()

        def broken(*_args):
            raise AttributeError("tx_pwm")

        device._mod = type("Mod", (), {"tx_pwm": staticmethod(broken)})
        self.assertFalse(device.pwm(1000, 30))
        self.assertFalse(device.supports_pwm)
        self.assertTrue(device.ready)
        self.assertTrue(device.on())
        self.assertTrue(device.is_on)

    def test_the_watchdog_releases_the_beam(self):
        device, writes = self.aim(max_on=0.01)
        self.assertTrue(device.on())
        deadline = time.monotonic() + 3
        while device.is_on and time.monotonic() < deadline:
            time.sleep(0.05)
        self.assertFalse(device.is_on)
        self.assertEqual(writes, [True, False])

    def test_repeated_on_refreshes_the_deadline(self):
        device, _ = self.aim(max_on=0.4)
        device.on()
        first = device.since
        time.sleep(0.2)
        device.on()
        self.assertGreater(device.since, first)
        self.assertTrue(device.is_on)

    def test_close_is_safe_twice(self):
        device, writes = self.aim()
        device.on()
        device.close()
        device.close()
        self.assertFalse(device.is_on)
        self.assertEqual(writes, [True, False])

    def test_a_late_backend_is_claimed_when_the_beam_is_asked_for(self):
        attempts = []

        def opener():
            attempts.append(True)
            return len(attempts) > 1

        device = Aim(openers=(opener,), max_on=90)
        self.addCleanup(device.close)
        self.assertFalse(device.ready)
        device.backend = "test"
        device._write = lambda high: None
        self.assertTrue(device.on())
        self.assertTrue(device.ready)
        self.assertTrue(device.is_on)

    def test_close_stops_reclaiming_the_pin(self):
        attempts = []

        def opener():
            attempts.append(True)
            return True

        device = Aim(openers=(opener,))
        device.close()
        before = len(attempts)
        self.assertFalse(device.on())
        self.assertEqual(len(attempts), before)

    def test_the_pin_is_the_documented_one(self):
        self.assertEqual(AIM_GPIO, 23)

    def test_hardware_owns_one_laser_that_starts_off(self):
        hw = Hardware()
        self.addCleanup(hw.aim.close)
        self.assertIsInstance(hw.aim, Aim)
        self.assertFalse(hw.aim.is_on)


if __name__ == "__main__":
    unittest.main()
