"""Check the cue registry and the preference, priority and guard rules."""

import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tones


class FakeBuzzer:
    def __init__(self):
        self.calls = []
        self.duties = []

    def duty(self, essential, volume):
        self.duties.append((essential, volume))
        return 50.0 if essential else 30.0

    def play(self, segments, gap=0.09, duty=100.0):
        self.calls.append((segments, gap, duty))
        return True

    def off(self):
        self.calls.append(("off",))


class PlayerTests(unittest.TestCase):
    def setUp(self):
        self.buzzer = FakeBuzzer()
        self.now = [100.0]
        self.audio = ["off", False]
        self.pref = tones.defaults()
        self.player = tones.Player(
            self.buzzer,
            self.pref,
            audio_state=lambda: tuple(self.audio),
            clock=lambda: self.now[0],
        )

    def test_every_tier_one_cue_has_a_unique_rhythm(self):
        rhythms = [spec.rhythm for spec in tones.TONES.values()]
        self.assertEqual(len(rhythms), len(set(rhythms)))

    def test_no_cue_is_longer_than_the_watchdog_comfortably(self):
        for spec in tones.TONES.values():
            self.assertLessEqual(spec.duration_ms, 1200, spec.name)
            self.assertGreater(spec.duration_ms, 0, spec.name)

    def test_a_cue_plays_with_the_full_duty_when_essential(self):
        self.assertTrue(self.player.play("saved"))
        self.assertEqual(self.buzzer.duties, [(True, "Normal")])
        self.assertEqual(self.buzzer.calls[0][2], 50.0)

    def test_a_routine_cue_uses_the_minimal_duty(self):
        self.assertTrue(self.player.play("tap"))
        self.assertEqual(self.buzzer.duties, [(False, "Normal")])
        self.assertEqual(self.buzzer.calls[0][2], 30.0)

    def test_the_master_switch_and_group_switch_silence_cues(self):
        self.pref["sound"] = False
        self.assertFalse(self.player.play("error"))
        self.pref["sound"] = True
        self.pref["sound_functions"]["tap"] = False
        self.assertFalse(self.player.play("tap"))
        self.assertTrue(self.player.play("saved"))

    def test_cooldown_drops_a_repeated_tap(self):
        self.assertTrue(self.player.play("tap"))
        self.now[0] += 0.05
        self.assertFalse(self.player.play("tap"))
        self.now[0] += 0.20
        self.assertTrue(self.player.play("tap"))

    def test_a_low_priority_cue_does_not_interrupt_a_high_one(self):
        self.assertTrue(self.player.play("error"))
        self.now[0] += 0.10
        self.assertFalse(self.player.play("tap"))
        self.assertEqual(len(self.buzzer.calls), 1)

    def test_an_error_interrupts_a_running_tap(self):
        self.assertTrue(self.player.play("tap"))
        self.now[0] += 0.01
        self.assertTrue(self.player.play("error"))
        self.assertEqual(len(self.buzzer.calls), 2)

    def test_the_global_gap_keeps_two_cues_from_merging(self):
        self.assertTrue(self.player.play("tap"))
        self.now[0] += 0.03
        self.assertFalse(self.player.play("link_up"))
        self.now[0] += 0.20
        self.assertTrue(self.player.play("link_up"))

    def test_recording_blocks_routine_cues_but_not_an_error(self):
        self.audio[:] = ["recording", True]
        self.assertFalse(self.player.play("tap"))
        self.assertFalse(self.player.play("saved"))
        self.assertFalse(self.player.play("warning"))
        self.assertTrue(self.player.play("error"))
        self.assertEqual(len(self.buzzer.calls), 1)

    def test_the_start_and_stop_cues_are_outside_the_recording_window(self):
        self.audio[:] = ["off", False]
        self.assertTrue(self.player.play("record_start"))
        self.now[0] += 1.0
        self.assertTrue(self.player.play("record_stop"))
        self.audio[:] = ["recording", False]
        self.now[0] += 3.0
        self.assertFalse(self.player.play("record_stop"))

    def test_preview_repeats_the_same_cue_for_the_installer(self):
        self.assertTrue(self.player.play("saved"))
        self.now[0] += 0.10
        self.assertFalse(self.player.play("saved"))
        self.assertTrue(self.player.play("saved", preview=True))

    def test_an_unknown_cue_is_ignored(self):
        self.assertFalse(self.player.play("not-a-cue"))
        self.assertEqual(self.buzzer.calls, [])

    def test_defaults_are_all_on(self):
        defaults = tones.defaults()
        self.assertTrue(defaults["sound"])
        self.assertEqual(defaults["sound_volume"], "Normal")
        self.assertTrue(all(defaults["sound_functions"].values()))


if __name__ == "__main__":
    unittest.main()
