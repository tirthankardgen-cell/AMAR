"""Named buzzer cues for the Module 2 tab.

Every cue is identified by its rhythm, so it stays understandable on an
active buzzer that cannot change pitch. Pitch is only used when a passive
buzzer and PWM are available. The player applies the operator's sound
preferences, collision rules and the recording guard; the GTK screens only
name the event.
"""

from dataclasses import dataclass
import logging
import threading
import time

LOG = logging.getLogger(__name__)

# Feedback groups shown in App Settings. A group can be switched off without
# losing the visual state it accompanies.
FUNCTIONS = (
    ("tap", "Tap sounds"),
    ("saved", "Saves"),
    ("complete", "Encounter complete"),
    ("error", "Errors"),
    ("warning", "Warnings"),
    ("link", "Connection changes"),
    ("measure", "Measurements"),
    ("recording", "Recording start and stop"),
    ("sync", "Sync actions"),
    ("removed", "Deletion"),
)
FUNCTION_DEFAULTS = {key: True for key, _ in FUNCTIONS}
VOLUMES = ("Low", "Normal", "High")
DEFAULT_VOLUME = "Normal"
GLOBAL_GAP = 0.12


@dataclass(frozen=True)
class ToneSpec:
    """One cue. Pulses are (on_ms, frequency_hz); frequency is optional."""

    name: str
    pulses: tuple
    gap_ms: int
    priority: int
    cooldown: float
    function: str
    essential: bool
    mnemonic: str
    description: str

    @property
    def duration_ms(self):
        count = len(self.pulses)
        return sum(on for on, _ in self.pulses) + self.gap_ms * max(0, count - 1)

    @property
    def rhythm(self):
        """The part every buzzer reproduces, used by the uniqueness test."""
        return tuple(on for on, _ in self.pulses) + (self.gap_ms,)


TONES = {
    "tap": ToneSpec(
        "tap", ((20, 2093),), 50, 20, 0.10, "tap", False,
        "tik", "A touch was accepted.",
    ),
    "record_start": ToneSpec(
        "record_start", ((20, 1568), (20, 1568)), 50, 40, 2.0, "recording", False,
        "tik-tik", "Conversation recording is about to start.",
    ),
    "link_up": ToneSpec(
        "link_up", ((20, 1319), (20, 1568), (20, 2093)), 55, 45, 3.0, "link", False,
        "tik-tik-tik", "A link became reachable.",
    ),
    "record_stop": ToneSpec(
        "record_stop", ((60, 1568),), 60, 40, 1.0, "recording", False,
        "chit", "Conversation recording stopped and was stored.",
    ),
    "saved": ToneSpec(
        "saved", ((60, 1047), (60, 1319)), 60, 60, 1.0, "saved", True,
        "chit-chit", "A small save was confirmed.",
    ),
    "complete": ToneSpec(
        "complete", ((60, 880), (60, 1047), (320, 1319)), 60, 70, 2.0, "complete", True,
        "chit-chit-chaa", "An encounter was finalised.",
    ),
    "measure": ToneSpec(
        "measure", ((140, 1760),), 90, 50, 0.8, "measure", False,
        "pip", "One reading or capture was accepted.",
    ),
    "sent": ToneSpec(
        "sent", ((140, 1047), (140, 1568)), 100, 55, 1.5, "sync", True,
        "pim-pim", "Saved work was released for synchronization.",
    ),
    "warning": ToneSpec(
        "warning", ((140, 523), (140, 523), (140, 523)), 90, 70, 15.0, "warning", False,
        "pom-pom-pom", "A device or state needs attention.",
    ),
    "error": ToneSpec(
        "error", ((320, 233), (320, 185)), 120, 90, 1.0, "error", True,
        "BZZT-BZZT", "An action failed.",
    ),
    "link_lost": ToneSpec(
        "link_lost", ((320, 1047), (60, 523)), 120, 65, 3.0, "link", False,
        "BAAA-chit", "A link was lost; local work continues.",
    ),
    "removed": ToneSpec(
        "removed", ((60, 1047), (60, 880), (60, 659)), 70, 35, 2.0, "removed", False,
        "chit-chit-chit", "An encounter was deleted.",
    ),
}


class Player:
    """Plays cues on a Buzzer under the operator's preferences.

    Parameters are injectable so the rules can be tested without GTK or a Pi.
    """

    def __init__(self, buzzer, preferences=None, audio_state=None,
                 clock=time.monotonic):
        self.buzzer = buzzer
        self.preferences = preferences if preferences is not None else {}
        self.audio_state = audio_state
        self.clock = clock
        self._last = {}
        self._busy_until = 0.0
        self._priority = 0
        self._lock = threading.Lock()

    # -- preferences -------------------------------------------------------
    def set_preferences(self, preferences):
        self.preferences = preferences

    def enabled(self, spec):
        if not self.preferences.get("sound", True):
            return False
        functions = self.preferences.get("sound_functions") or {}
        return functions.get(spec.function, True)

    @property
    def volume(self):
        value = self.preferences.get("sound_volume", DEFAULT_VOLUME)
        return value if value in VOLUMES else DEFAULT_VOLUME

    # -- playback ----------------------------------------------------------
    def play(self, name, preview=False):
        """Play one cue. Returns True only when the buzzer accepted it."""
        spec = TONES.get(name)
        if spec is None or not self.enabled(spec):
            return False
        if self._recording_blocked(spec):
            return False
        now = self.clock()
        if not preview:
            last = self._last.get(name)
            if last is not None and now - last < spec.cooldown:
                return False
            with self._lock:
                if now < self._busy_until:
                    if spec.priority < self._priority + 10:
                        return False
                elif now - self._busy_until < GLOBAL_GAP:
                    return False
        duty = self.buzzer.duty(spec.essential, self.volume)
        try:
            started = self.buzzer.play(
                spec.pulses, spec.gap_ms / 1000.0, duty=duty
            )
        except Exception:
            LOG.exception("Buzzer cue %s failed", name)
            return False
        if not started:
            return False
        with self._lock:
            self._last[name] = now
            self._busy_until = now + spec.duration_ms / 1000.0
            self._priority = spec.priority
        return True

    def _recording_blocked(self, spec):
        """The microphones must not capture routine cues.

        The error cue stays available because it reports a failed or unsafe
        action. The recording start cue plays before capture opens and the
        stop cue waits until the audio file has been committed.
        """
        if spec.name == "error" or self.audio_state is None:
            return False
        try:
            state, flushing = self.audio_state()
        except Exception:
            return False
        return state in ("recording", "paused") or bool(flushing)

    def stop(self):
        try:
            self.buzzer.off()
        except Exception:
            LOG.exception("Buzzer could not be silenced")

    def close(self):
        self.stop()


def defaults():
    """Preferences used by a fresh install and by an upgrade."""
    return {
        "sound": True,
        "sound_volume": DEFAULT_VOLUME,
        "sound_functions": dict(FUNCTION_DEFAULTS),
    }
