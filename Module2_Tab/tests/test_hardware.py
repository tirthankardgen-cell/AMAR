"""Exercise the tab hardware drivers and ALSA discovery without a Raspberry Pi."""

from pathlib import Path
import struct
import sys
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import media
from instruments import BUZZER_GPIO, Buzzer, Hardware
from media import capture_cards, capture_device


class FakeSwitch:
    def __init__(self):
        self.ready = True
        self.writes = []
        self.closed = False

    def on(self):
        self.writes.append(True)
        return True

    def off(self):
        self.writes.append(False)
        return True

    def close(self):
        self.closed = True


class FakePwmSwitch(FakeSwitch):
    """A switch that reports PWM support and records duty calls."""

    def __init__(self):
        super().__init__()
        self.supports_pwm = True
        self.pwm_calls = []
        self.pwm_stops = 0
        self.pwm_works = True

    def pwm(self, frequency, duty):
        self.pwm_calls.append((frequency, duty))
        return self.pwm_works

    def pwm_off(self):
        self.pwm_stops += 1
        return True


class BuzzerTests(unittest.TestCase):
    def test_buzzer_uses_the_documented_pin(self):
        self.assertEqual(BUZZER_GPIO, 17)

    def test_one_beep_drives_the_switch_and_releases_it(self):
        switch = FakeSwitch()
        buzzer = Buzzer(switch=switch)
        self.assertTrue(buzzer.beep(1, on=0.02))
        deadline = time.monotonic() + 2
        while not switch.writes and time.monotonic() < deadline:
            time.sleep(0.01)
        while not (switch.writes and switch.writes[-1] is False) and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertEqual(switch.writes, [True, False, False])

    def test_named_play_drives_the_switch_and_finishes_silent(self):
        switch = FakeSwitch()
        buzzer = Buzzer(switch=switch)
        self.assertTrue(buzzer.play(((20, None), (20, None)), gap=0.01, duty=100))
        deadline = time.monotonic() + 2
        while len(switch.writes) < 5 and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertEqual(switch.writes, [True, False, True, False, False])

    def test_an_active_buzzer_is_chopped_for_a_minimal_cue(self):
        switch = FakePwmSwitch()
        buzzer = Buzzer(switch=switch)
        self.assertTrue(buzzer.play(((20, None),), gap=0.01, duty=50))
        deadline = time.monotonic() + 2
        while not switch.pwm_calls and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertEqual(switch.pwm_calls, [(Buzzer.PWM_HZ, 50.0)])
        self.assertFalse(any(switch.writes))

    def test_a_passive_buzzer_uses_the_cue_frequency(self):
        switch = FakePwmSwitch()
        buzzer = Buzzer(switch=switch, passive=True)
        self.assertTrue(buzzer.play(((20, 1000),), gap=0.01, duty=30))
        deadline = time.monotonic() + 2
        while not switch.pwm_calls and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertEqual(switch.pwm_calls, [(1000, 30.0)])

    def test_a_pwm_failure_falls_back_to_a_steady_tone(self):
        switch = FakePwmSwitch()
        switch.pwm_works = False
        buzzer = Buzzer(switch=switch)
        self.assertTrue(buzzer.play(((20, None),), gap=0.01, duty=50))
        deadline = time.monotonic() + 2
        while len(switch.writes) < 2 and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertEqual(switch.writes[:2], [True, False])

    def test_volume_duty_is_higher_for_essential_cues(self):
        buzzer = Buzzer(switch=FakeSwitch())
        self.assertEqual(buzzer.duty(True, "Low"), 100.0)
        self.assertEqual(buzzer.duty(False, "Low"), 30.0)
        self.assertGreater(buzzer.duty(False, "High"), buzzer.duty(False, "Low"))
        passive = Buzzer(switch=FakePwmSwitch(), passive=True)
        self.assertEqual(passive.duty(True, "Low"), 50.0)
        self.assertEqual(passive.duty(False, "Low"), 20.0)
        self.assertLessEqual(passive.duty(False, "High"), 50.0)

    def test_pattern_alternates_and_finishes_silent(self):
        switch = FakeSwitch()
        buzzer = Buzzer(switch=switch)
        self.assertTrue(buzzer.beep(3, on=0.01, gap=0.01))
        deadline = time.monotonic() + 2
        while len(switch.writes) < 6 and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertEqual(
            switch.writes, [True, False, True, False, True, False, False]
        )

    def test_unavailable_pin_refuses_to_beep(self):
        switch = FakeSwitch()
        switch.ready = False
        self.assertFalse(Buzzer(switch=switch).beep())

    def test_a_second_beep_is_refused_while_the_first_runs(self):
        switch = FakeSwitch()
        buzzer = Buzzer(switch=switch)
        self.assertTrue(buzzer.beep(1, on=0.3))
        self.assertFalse(buzzer.beep(1, on=0.3))
        buzzer.off()

    def test_close_leaves_the_pin_low_and_closes_the_switch(self):
        switch = FakeSwitch()
        buzzer = Buzzer(switch=switch)
        buzzer.close()
        self.assertTrue(switch.closed)
        self.assertFalse(switch.writes[-1])


class MicrophoneFormatTests(unittest.TestCase):
    """The I2S card returns 24-bit samples in a 32-bit slot, not split halves."""

    def test_32bit_frames_are_narrowed_instead_of_split(self):
        values = [1 << 20, -(1 << 20), 3 << 16, -(3 << 16)]
        narrowed = media.pcm16(struct.pack("<4i", *values), 4)
        self.assertEqual(struct.unpack("<4h", narrowed), (16, -16, 3, -3))

    def test_16bit_frames_pass_through_unchanged(self):
        data = struct.pack("<3h", 10, -10, 0)
        self.assertEqual(media.pcm16(data, 2), data)

    def test_levels_are_a_fraction_of_full_scale(self):
        frames = struct.pack("<4i", 0, 1 << 30, 0, -(1 << 30))
        original = media.record
        media.record = lambda device, seconds, rate=16000, channels=2: (frames, 4)
        try:
            result = media.mic_test("plughw:1,0", 1)
        finally:
            media.record = original
        left, right = result["levels"]
        self.assertEqual(left, dict(peak=0.0, rms=0.0))
        self.assertEqual(right, dict(peak=0.5, rms=0.5))


class AlsaDiscoveryTests(unittest.TestCase):
    LISTING = (
        "**** List of CAPTURE Hardware Devices ****\n"
        "card 0: Headphones [bcm2835 Headphones], device 0: bcm2835 Headphones [bcm2835 Headphones]\n"
        "card 1: adau7002 [adau7002], device 0: adau7002-hifi adau7002-hifi-0 [adau7002-hifi adau7002-hifi-0]\n"
        "  Subdevices: 1/1\n"
    )

    def test_capture_cards_parse_card_ids(self):
        cards = capture_cards(self.LISTING)
        self.assertEqual([c["card"] for c in cards], [0, 1])
        self.assertEqual(cards[1]["id"], "adau7002")

    def test_configured_device_is_kept(self):
        self.assertEqual(capture_device("plughw:2,0", cards=[]), "plughw:2,0")

    def test_i2s_card_is_preferred_and_uses_plughw(self):
        self.assertEqual(
            capture_device("default", cards=capture_cards(self.LISTING)),
            "plughw:1,0",
        )

    def test_no_capture_card_falls_back_to_default(self):
        self.assertEqual(capture_device("default", cards=[]), "default")


class CameraDetectionTests(unittest.TestCase):
    def test_libcamera_listing_marks_camera_present(self):
        listing = (
            "Available cameras\n"
            "-----------------\n"
            "0 : ov5647 [2592x1944 10-bit GBRG] "
            "(/base/soc/i2c0mux/i2c@1/ov5647@36)\n"
            "    Modes: 'SGBRG10_CSI2P' : 640x480 [62.50 fps]\n"
        )
        with patch("instruments.output", return_value=listing):
            self.assertTrue(Hardware().camera_present())

    def test_no_cameras_message_marks_camera_absent(self):
        with patch("instruments.output", return_value="No cameras available!\n"):
            self.assertFalse(Hardware().camera_present())

    def test_missing_rpicam_tool_marks_camera_absent(self):
        with patch("instruments.output", return_value=""):
            self.assertFalse(Hardware().camera_present())


if __name__ == "__main__":
    unittest.main()
