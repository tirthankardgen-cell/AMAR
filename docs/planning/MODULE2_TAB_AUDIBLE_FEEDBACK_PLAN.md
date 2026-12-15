# Module 2 tab audible feedback and buzzer tone plan

- **Status:** Implemented locally on 15 December 2026; the new cues are not
  verified on the tab. The cue engine, volume and per-function settings, and
  the event hooks are in the laptop source. No kiosk configuration or Pi
  deployment was changed. A one-beep bench check passed on the tab earlier on
  15 December, so the pin, switch and buzzer are known to sound; the new cue
  set, PWM volume and microphone bleed have not been tested on the hardware.
- **Scope:** the Module 2 Raspberry Pi Zero 2 W touchscreen tab and its 5 V
  buzzer on GPIO17 through the BC547 low-side switch.
- **Out of scope:** Module 1's separate buzzer (GPIO24), the Module 3 station,
  the receiver gateway, voice prompts and any use of the tab's speakers.
- **Governing material:** the master plan's requirement for *explicit
  recording/synchronization feedback* and the UI workflow's *sound and haptic
  feedback preferences where supported*. This plan adds audible feedback; it
  does not replace any visual state.

## 1. Current state

| Item | Today |
|---|---|
| Driver | [`Buzzer`](../../Module2_Tab/instruments.py) sounds `n` equal on/off pulses through the shared GPIO switch, with a 5 s watchdog and a silent close. |
| Hardware | [GPIO17 -> 1 kOhm -> BC547 base, 10 kOhm pull-down, buzzer between 5 V and the collector](../../docs/hardware/MODULE2_TAB_WIRING.md). The buzzer type (active or passive), polarity and current are still unidentified. |
| Use in the app | Only the **Tab Hardware** page: *Beep*, *Beep Twice*, *Silence*. No tap, save, error, recording, link or sync feedback. |
| Bench evidence | The hardware bench script toggles the buzzer and the wiring guide records a manual toggle check. No pattern has been accepted by an operator. |
| Documentation drift | The wiring guide still says the tab application does not drive GPIO17. The code and bench script already do. That sentence should be corrected during Phase 1. |

The master plan does not require a specific tone set. It does require that
recording and synchronization states be explicit, and the UI specification
requires a sound preference. This plan supplies both.

## 2. Hardware constraints that drive the design

1. **One GPIO, one sound at a time.** GPIO17 is a plain on/off switch. Two
   patterns cannot overlap, so every cue needs a priority and collision rule.
2. **The buzzer type is unknown.** An *active* buzzer has a fixed pitch and
   can only be encoded by rhythm. A *passive* buzzer can be driven with PWM
   for pitch. Therefore **rhythm must carry every meaning**; pitch is an
   enhancement, never the only difference.
3. **Loudness cannot be set reliably.** An active buzzer has no volume
   control. "Soft" mode must mean *fewer cues*, not *quieter cues*, unless a
   PWM test proves that duty-cycle chopping attenuates acceptably.
4. **The BC547 limits current.** The wiring guide keeps the load at or below
   about 50 mA and offers a TIP41C above that. The chosen buzzer must be
   measured before it is fitted.
5. **Boot and shutdown must stay silent.** The 10 kOhm pull-down holds the
   transistor off until the app claims the pin. The app must not sound
   anything before the home screen exists, and must release the pin low on
   close.
6. **The tab records conversation through the I2S microphones.** The buzzer is
   mounted in the same enclosure. Any tone played while `Audio` is recording
   will be captured and can reach a transcript. This is the single most
   important constraint in this plan.
7. **Existing safety stays.** `Buzzer.MAX_ON` and the switch watchdog must
   still cut a stuck tone. Every cue below is shorter than 1.2 s, far below
   the 5 s limit.

## 3. Design rules

1. **Rhythm first.** Pulse count, pulse length and gap length must identify a
   cue without relying on pitch.
2. **One meaning per pattern.** No two cues may share the same rhythmic
   signature. Patterns in the same family may share a *contour* (for example
   "short, short, long" for completion), but not a signature.
3. **Learnable families.**
   - Single pulse: a direct touch or a single reading.
   - Two short: something small was saved.
   - Three pulses: a link or a persistent warning.
   - Long low pulses: something failed.
   - Short-short-long: an encounter is permanently completed.
4. **Short and sparse.** Tap 20 ms; no cue longer than 1.2 s; no cue repeats
   unless a condition is still unresolved and the repeat interval is at least
   30 s.
5. **Never the only feedback.** Every tone has a visible counterpart. Tones
   must remain usable by an operator with hearing loss.
6. **Silence is a cue.** Disabled controls, keyboard typing, page changes,
   background retries and cloud polling get no sound.
7. **Never interrupt the patient recording.** Taps are muted while audio is
   recording or paused. Only the error cue may sound, because it signals a
   failed or unsafe action.
8. **The operator can switch it off.** Preference options and persistence are
   required before enablement.

## 4. Tone vocabulary

Durations are on-time in milliseconds. Gaps are silence between pulses.
The final silence after the last pulse is not listed.

| Name | Symbol | Rhythm | Total | Use |
|---|---|---|---|---|
| Tick | `T` | 20 ms | 20 ms | a touch was accepted |
| Chit | `S` | 60 ms | 60 ms | a short operation ended |
| Pip | `M` | 140 ms | 140 ms | one measurement was accepted |
| Long | `L` | 320 ms | 320 ms | a failure component |
| Gap | `g` | 60 ms / 90 ms / 120 ms | - | separates pulses |

For a passive buzzer only, the pitch contour is:

| Cue | Frequencies (Hz) |
|---|---|
| Tap | 2093 |
| Record start / stop | 1568 |
| Measurement | 1760 |
| Saved | 1047 -> 1319 |
| Sent | 1047 -> 1568 |
| Record complete | 880 -> 1047 -> 1319 |
| Error | 233 -> 185 (fallback 400 -> 300 if the buzzer does not reproduce low notes) |
| Warning | 523, 523, 523 |
| Link up | 1319 -> 1568 -> 2093 |
| Link lost | 1047 -> 523 |
| Removed | 1047 -> 880 -> 659 |

The exact centre frequency and usable range must be measured on the fitted
buzzer. A 5 V active buzzer is typically loudest around 2.3-4 kHz; a small
piezo may not reproduce 185 Hz at all. If the measured response is poor, keep
the rhythm and drop the low-pitch contour.

## 5. Cue catalogue

### 5.1 Tier 1 - build first, default on

| ID | Event | Where it fires (current code) | Rhythm | Priority | Cooldown | Notes |
|---|---|---|---|---|---|---|
| `tap` | Any enabled button or tile accepted | `App.button` / `App.act` wrapper | `T` | 20 | 100 ms | Not for insensitive controls; GTK does not emit a click for them. |
| `saved` | Small save confirmed: patient registration or edit, notes, transcript correction, settings, station calibration | `App.act` success path at each save function; `page_scale.mark` | `S g60 S` | 60 | 1 s | Generic "it is stored". |
| `complete` | Encounter finalized and the Saved screen opens | `EncounterScreens.page_review.save` after `store.finalize`, exactly once per finalize | `S g60 S g90 L` | 70 | 2 s | The only three-pulse cadence ending long. Never repeats on screen refresh. |
| `error` | An action failed: exception in `App.act`, media failure, scale command failure, camera failure | `App.act` exception handlers; `page_scale.scale_command.done(error=...)`; camera `failed()` | `L g120 L` | 90 | 1 s | The only cue allowed while recording. Preempts everything else. |
| `warning` | A required device or state is degraded: microphone unavailable, camera unavailable, IR sensor unavailable, station offline when an action needs it, calibration revoked | `page_audio.refresh` on record attempt; `page_camera.preview/snap`; `page_hardware.measure_temp`; `page_scale.refresh` | `M g90 M g90 M` | 70 | 15 s per condition | State warning, not a failed action. |
| `link_up` | Main unit becomes reachable after being offline, or first home screen shows it connected | `App.tick` link edge detector, after home is visible | `T g55 T g55 T` | 45 | 3 s | Debounced over two ticks. Offline-first: a link is optional, so no error tone. |
| `link_lost` | Main unit becomes unreachable | `App.tick` link edge detector | `L g120 S` | 65 | 3 s | Distinct mirror of `link_up`; patient work continues locally. |
| `measure` | One reading or capture accepted: body temperature, photo captured, scale reading approved | `page_hardware.measure_temp.finish`; `page_camera.deliver`; `page_scale.approve` | `M` | 50 | 800 ms | Single pulse; no "saved" double. |
| `record_start` | Conversation recording is about to open | `page_audio.record` immediately before `Audio.start`, with a 250 ms delay before capture opens | `T g50 T` | 40 | 2 s | Played outside the capture window so it is not recorded. |
| `record_stop` | Conversation recording closed and the file committed | `page_audio.stop` / `page_review.save` after `Audio.stop` and once `audio.flushing` is false | `S` | 40 | 1 s | No pause/resume tone; the persistent audio bar already shows that state. |
| `sent` | An explicit synchronization action was accepted: Send to Gateway, Sync All Saved Data | `page_saved.release`; `page_queue.release_all` | `M g100 M` | 55 | 1.5 s | Plays once per action, not once per record. Cloud acceptance stays visual. |

### 5.2 Tier 2 - optional, after bench acceptance

| ID | Event | Rhythm | Priority | Notes |
|---|---|---|---|---|
| `removed` | Encounter deleted after confirmation | `S g70 S g70 S` | 35 | Three short descending pitches. Only after the destructive confirmation succeeds. |
| `station_link_up` / `station_link_lost` | BLE weight/height station appears or disappears while the Weight & Height screen is open | same as `link_up` / `link_lost` | 45 / 65 | Deliberately reuses the link family; the screen names the link. A separate pattern was rejected as a near-miss. |

### 5.3 Tier 3 - deliberately silent

| State | Why no tone |
|---|---|
| Boot, shutdown, splash | Hardware rule: the buzzer must stay silent until the app owns the pin. One `link_up` may play after the home screen appears. |
| Page navigation | The screen change is visible; a tone on every navigation becomes noise. |
| Virtual keyboard | Tens of taps per field; unlearnable and disruptive. |
| Disabled control pressed | GTK does not fire it; when an action is refused, the visible notice explains why. |
| Background directory, history or cloud polling | Not operator actions. |
| Sync retry while offline | Repeating alarms train operators to ignore alarms. |
| Every individual record inside Sync All | One `sent` for the batch. |
| Battery low | This tab has no battery monitor fitted; do not invent a battery cue from an uncalibrated source. |
| Camera/microphone detected at startup | Detection is not an operator decision. Warn only when an action needs the device. |

## 6. Distinctness check

The Tier 1 signatures are:

```
tap            T
record_start   T T
link_up        T T T
record_stop    S
saved          S S
complete       S S L
measure        M
sent           M M
warning        M M M
error          L L
link_lost      L S
```

No two rows share a signature. Adjacent rows differ in pulse count or in
pulse length by at least 2x:

- `tap` / `record_start` / `link_up`: same pulse, 1 / 2 / 3 ticks.
- `saved` / `sent` / `warning`: same count, 60 / 140 ms pulses.
- `complete`: same opening as `saved`, but ends with a 320 ms long pulse and a
  wider gap.
- `error`: two longs; unmistakable and low.
- `link_lost`: a long followed by a short, the opposite order to `complete`.

Mnemonics for the operator card:

| Sound | Meaning |
|---|---|
| *tik* | touch accepted |
| *tik-tik* | recording is starting |
| *tik-tik-tik* | main unit is back |
| *chit* | recording stopped |
| *chit-chit* | saved |
| *chit-chit-chaa* | encounter complete |
| *pip* | reading captured |
| *pim-pim* | sent for sync |
| *pom-pom-pom* | check a device |
| *BZZT-BZZT* | failed - read the message |
| *BAAA-chit* | main unit lost; work continues |

## 7. Priority, collision and suppression rules

Priorities: `error` 90, `warning` 70, `complete` 70, `link_lost` 65,
`saved` 60, `sent` 55, `measure` 50, `link_up` 45, `record_start` 40,
`record_stop` 40, `removed` 35, `tap` 20.

1. Only one pattern runs at a time. The player owns the buzzer thread.
2. A new cue interrupts the current one only when its priority is at least
   10 higher, and always when the current cue is `tap`. Otherwise it is
   dropped; there is no unbounded queue.
3. `error` may interrupt any cue except another `error`.
4. A `tap` never interrupts anything, including another `tap` inside its
   100 ms cooldown.
5. The global minimum gap between patterns is 120 ms, so two cues cannot merge
   into a different rhythm.
6. **Recording guard:** while `Audio.state` is `recording` or `paused`, or
   `Audio.flushing` is true, drop every cue except `error`. `record_start`
   is emitted before capture opens; `record_stop` after it closes.
7. **Startup guard:** no cue before the first home screen. The first
   `link_up` is emitted after `after_start` resolves to home and only if the
   link is stable for two ticks.
8. **Preference guard:** `Sound` = `Off` drops everything; `Minimal` allows
   `saved`, `complete`, `error`, `warning`, `link_up`, `link_lost`;
   `Full` allows all Tier 1 cues. Default recommendation: `Full`, because the
   owner asked for tap feedback and the display is touch-first. `Minimal` is
   the recommended fallback for a quiet ward.
9. **Debounce:** a link state must persist across two 550 ms ticks (about
   1.1 s) before it sounds. This prevents flapping around the five-second
   `Workers.connected` window.
10. **Failure isolation:** a buzzer error is logged once and never raised into
    the GTK callback. Missing GPIO must not break a patient action.

## 8. Implementation shape (when approved)

### 8.1 New module `Module2_Tab/tones.py`

- `ToneSpec`: name, tuple of `(on_ms, freq_hz | None)`, gap_ms, priority,
  cooldown_s, tier, description, mnemonic.
- `TONES`: the immutable registry from section 5. Internal names stay English
  and are never translated.
- `Player`:
  - `play(name)` applies mute, recording guard, startup guard, cooldown,
    priority and global gap.
  - `signature(name)` returns the rhythm key used by the uniqueness test.
  - accepts `buzzer`, `preferences`, `audio_state`, `clock` and `logger`
    dependencies so it can be tested without GTK or a Pi.
- No tone text is shown to the operator except on the hardware test page.

### 8.2 `Module2_Tab/instruments.py`

- Keep `Buzzer.beep()` unchanged for the existing hardware page and tests.
- Add `Buzzer.play(segments, gap)` where `segments` is `(on_ms, freq)` pairs.
  Rhythm-only segments use the current GPIO switch path.
- Add optional PWM for a passive buzzer:
  - prefer `lgpio.tx_pwm(handle, gpio, freq, 50)`; verify the installed lgpio
    API on the Zero before relying on it;
  - a software PWM fallback thread must not fight the pattern thread;
  - if PWM is unavailable, fall back to rhythm and log once;
  - always stop PWM and drive the pin low in `finally`, and keep `MAX_ON`.
- Read `buzzer_type` (`active` default, `passive` optional) from
  `device.json`; the physical type must be measured, not guessed.
- Never hold the pin high between patterns.

### 8.3 `Module2_Tab/app.py` and `Module2_Tab/encounters.py`

- Create the player after `Hardware` is constructed; expose `App.tone(name)`.
- Hook only the sites listed in section 5. Do not auto-sound `notice()`:
  it carries both information and errors, so an automatic rule would double
  cues or misclassify them.
- Add `PagePreferences` -> **Sound feedback**: Off / Minimal / Full, persisted
  in `store.put("preferences", ...)`, defaulting to Full for a new install and
  preserved on upgrade.
- Add a **Test Tones** panel to **Tab Hardware** that lists each Tier 1 cue
  with its mnemonic and plays it on press, plus the existing Beep and Silence
  controls. This is how the installer verifies distinctness.
- Add a one-line install check to the hardware page showing the buzzer type
  and whether PWM is available.

### 8.4 Locales

New labels: `Sound feedback`, `Off`, `Minimal`, `Full`, `Test Tones`,
`Tap`, `Saved`, `Encounter complete`, `Warning`, `Main unit connected`,
`Main unit lost`, `Reading captured`, `Sent for sync`,
`Recording started`, `Recording stopped`, and the mnemonic lines.
Add them to `locales/en.json` and then to the 22 other catalogues. Missing
keys already fall back to English through `locale_ui.translate`, so an early
build is usable, but untranslated labels must be recorded as a gap.

### 8.5 Tests

- New `Module2_Tab/tests/test_tones.py` with a fake buzzer and fake clock:
  - every Tier 1 signature is unique and no cue exceeds 1.2 s;
  - priority and interrupt rules;
  - per-cue cooldown and the 120 ms global gap;
  - Off/Minimal/Full filtering;
  - recording guard: taps dropped, error allowed, start/stop outside capture;
  - startup guard and link debounce;
  - a missing/failed buzzer never raises.
- Extend `tests/test_hardware.py`:
  - `Buzzer.play()` produces the expected on/off sequence and ends silent;
  - a busy pattern is refused;
  - passive PWM calls the fake PWM entry point and stops it afterwards;
  - `close()` drives low and releases the pin;
  - a PWM failure falls back to plain on/off.
- `tests/kiosk_flow.py`: open Tab Hardware, run Test Tones for each cue, and
  confirm the page does not block or crash. Actual audition stays manual.
- Do not weaken the existing tests that assert `[True, False, False]` for a
  single beep; keep `beep()` semantics stable.

## 9. Bench validation before enablement

No cue is accepted from code inspection. The following must be recorded with
dates and evidence:

1. **Identify the buzzer.** Measure the fitted part with 5 V: active or
   passive, current at 5 V, polarity, magnetic or piezo, and sound level at
   0.5 m in the actual room.
2. **Measure the frequency response** of a passive part from 200 Hz to 4 kHz.
   Pick the centre frequency and drop pitches the part cannot reproduce.
3. **Drive GPIO17 with the final transistor circuit** for 60 s of mixed
   patterns. Check BC547 temperature, supply sag and that the pin is low when
   idle. Use the existing manual toggle procedure first.
4. **Record every pattern** with a phone at 30 cm and with the tab's own
   microphones. Confirm:
   - each pattern is audibly distinct;
   - total duration is within the plan;
   - the line is silent afterwards;
   - no pattern clips or stutters under load.
5. **Blind identification.** Three people who did not write the table hear
   the Tier 1 cues in random order, 10 trials each. Target: at least 90%
   correct for `error`, `complete`, `saved`, `warning`, `link_up` and
   `link_lost`. Revise durations once if not met; do not add more cues.
6. **Recording bleed test.** Start a conversation recording, play `tap`,
   `saved` and `error` at the patient position, and inspect the captured
   audio and the resulting transcript. Confirm the guard mutes everything but
   `error`, and record the bleed that remains for `error`.
7. **Boot and shutdown silence.** Ten power cycles with the app installed:
   no tone before the home screen and none during shutdown.
8. **Kiosk regression.** `python -B -m unittest discover -s tests` in
   `Module2_Tab`, `tools/project/run_checks.ps1 -Only tab`, a kiosk flow run
   on the panel, and `python -B tools/project/check_workspace.py`.

Only after steps 1-8 should the status move from *Not started / planned* to
*Implemented but not fully verified*. It becomes *Done and verified* only
after the cues are accepted on the tab in the real room and the preference is
shown to work across a restart.

## 10. Phased delivery

| Phase | Work | Exit condition |
|---|---|---|
| 0 | Review and approve this plan | Owner accepts the cue table and the silent list |
| 1 | Identify the buzzer; correct the wiring-guide sentence about GPIO17; PWM spike | Type, current and usable frequency range recorded |
| 2 | `tones.py`, `Buzzer.play`, unit tests, no UI hooks | Pattern tests pass on a fake, then on the Zero |
| 3 | Tier 1 hooks, preference, Test Tones panel, locales | Local tests and kiosk flow pass |
| 4 | Bench steps 4-7 | Blind identification and bleed results recorded |
| 5 | Deploy to the tab and run the acceptance in the real room | Evidence linked from the status document |
| 6 | Decide on Tier 2 cues and any translation work | Owner decision recorded; no default noise added |

### Implementation record, 15 December 2026

The local implementation built Phases 2 and 3 and part of Phase 6:

- `Module2_Tab/tones.py` holds the 12-cue registry and the player. Each cue
  declares its rhythm, priority, cooldown, function and full/minimal level.
- The master switch and ten function checkboxes replace the planned
  Off/Minimal/Full selector. All groups are on by default. `removed` was
  implemented as requested; the station reuses the link cues.
- Saves, encounter completion, sync actions and errors are the full-level
  cues; every other cue uses the minimal level.
- Volume Low/Normal/High sets the PWM duty. On an active buzzer the quiet
  cues are chopped at 3 kHz; full cues stay steady. On a passive buzzer the
  listed frequency is used and the duty stays at or below 50 percent. The
  settings page disables Volume when the GPIO backend has no PWM.
- `Buzzer.play()` interrupts a lower-priority cue; `Buzzer.beep()` keeps its
  old behaviour for the bench script. `Aim` gained `pwm`, `pwm_off` and
  `supports_pwm`; the existing watchdog still cuts a stuck tone.
- The recording guard, link debounce, station edge and storage warning run in
  `App.feedback_tick`. The audio stop cue is emitted only after the file
  finishes flushing.
- `device.json` accepts `"buzzer_type": "passive"`; the default is `active`.

Local checks: the tab suite passes 84 tests, including 14 tone-player tests, 18 hardware/ALSA tests and 13 aiming tests, and `run_checks.ps1 -Only tab` reports `passed`. An
earlier run had one failure in `test_tab.ScaleStationTests` while another
session's uncommitted `measurement_text` change was in flight; that work was
corrected before the final run. The Pi was not available for this session, but
a one-beep GPIO17 check had passed on the tab earlier on 15 December. The new
cues and PWM volume have not been auditioned on the hardware.

## 11. Risks and open questions

| Risk or question | Handling |
|---|---|
| Buzzer is active, so all pitch plans are unusable | Rhythm scheme is complete without pitch; pitch is a bonus. |
| Magnetic buzzer without a clamp | Fit the specified 1N5819 before any pattern testing. |
| Buzzer louder than the room expects | Offer `Off` and `Minimal`; choose a lower-current part if measured SPL is excessive. |
| Tones in the transcript | Recording guard; only `error` allowed; bleed measured and recorded as a known gap. |
| Operators ignore frequent cues | Only Tier 1, no repeating alarms, no keyboard or navigation sounds. |
| Patient anxiety in a quiet clinic | Short cues, default `Full` reviewed with the owner, easy `Minimal`. |
| Hearing-impaired operator | Every cue has a visual counterpart; tones are never the only signal. |
| GPIO or lgpio failure | Player degrades to silence; actions still work and the log says why. |
| `app.py` is already large | All policy lives in `tones.py`; app hooks are one line each. |
| New labels lack 22 translations | English fallback first, translation tracked as a gap. |
| The tab has no battery monitor | No battery cue; only storage and device availability are warned. |

Open decisions for the owner:

1. Which buzzer part is fitted, and is it active or passive?
2. Default preference: `Full` (recommended, matches the touch-first request)
   or `Minimal` for a quiet ward?
3. May `error` sound during a conversation recording, given that it will be
   captured in the audio?
4. Should deletion get the optional `removed` cue?
5. Should the BLE station use the shared link cues or a separate pair?

## 12. Rollback

This plan changes no code. If later phases are reverted:

- remove `Module2_Tab/tones.py` and its tests;
- revert the hook lines in `app.py` and `encounters.py`;
- keep `Buzzer.beep()` and the existing hardware page working;
- the `Sound` preference can stay in the store, because older code ignores
  unknown preference keys;
- no patient record, media file or sync state is affected by any cue.

## 13. Traceability

- Master requirement: *explicit recording/synchronization feedback*.
- UI workflow: *sound and haptic feedback preferences where supported*.
- Hardware: [Module 2 tab wiring](../../docs/hardware/MODULE2_TAB_WIRING.md),
  GPIO17 buzzer section and bench checklist.
- Current driver and bench script:
  [`instruments.py`](../../Module2_Tab/instruments.py),
  [`bench_hardware.py`](../../Module2_Tab/tests/bench_hardware.py).
- Status: [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md), Module 2
  section.
