"""Test ECG signal qualification with simulated ADC data and no hardware access."""
from collections import deque
from contextlib import nullcontext
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
import threading
from types import ModuleType
import unittest
from unittest.mock import patch

try:
    import numpy as np
    import scipy.signal
except ModuleNotFoundError as exc:
    if exc.name not in ('numpy', 'scipy'):
        raise
    raise unittest.SkipTest('ECG processing tests require the Module 1 NumPy and SciPy dependencies') from exc

source = Path(__file__).resolve().parents[1] / 'main.py'
spec = spec_from_file_location('sender_ecg_test_app', source)
sender = module_from_spec(spec)
with patch.dict(sys.modules, {name: ModuleType(name) for name in ('fcntl', 'smbus2')}):
    spec.loader.exec_module(sender)


def reference_ecg(times):
    phase = times % .8
    components = ((.12, .030, .025), (.28, .013, -.055), (.31, .016, .30),
                  (.348, .016, -.080), (.50, .065, .065))
    return 1.65 + sum(scale * np.exp(-.5 * ((phase-center) / width)**2)
                      for center, width, scale in components)


class SimulatedClock:
    def __init__(self):
        self.now = 100.

    def monotonic(self):
        return self.now

    def is_set(self):
        return self.now >= 112.

    def wait(self, delay):
        self.now += delay


class ECGProcessingTests(unittest.TestCase):
    def setUp(self):
        self.times = np.arange(1126) / 125
        self.clean = reference_ecg(self.times)
        self.mains = np.sin(2 * np.pi * 50 * self.times)

    def estimate(self, signal):
        return sender.estimate_ecg(list(zip(self.times, signal)))

    def test_qualifies_75_bpm_under_strong_unclipped_mains_pickup(self):
        for frequency in (49.8, 50., 50.2):
            with self.subTest(frequency=frequency):
                noisy = self.clean + 1.08*np.sin(2*np.pi*frequency*self.times)
                self.assertGreater(np.std(noisy), .65)
                result = self.estimate(noisy)
                self.assertIsNotNone(result['heart_rate_bpm'], result['status'])
                self.assertAlmostEqual(result['heart_rate_bpm'], 75., delta=.5)
                hum_only = 1.65 + 1.08*np.sin(2*np.pi*frequency*self.times)
                self.assertIsNone(self.estimate(hum_only)['heart_rate_bpm'])

    def test_rejects_clipping_and_baseline_movement(self):
        clipped = self.estimate(np.clip(self.clean + 2.5*self.mains, 0, 3.3))
        movement = self.estimate(self.clean + 1.08*np.sin(2*np.pi*.35*self.times))
        self.assertIsNone(clipped['heart_rate_bpm'])
        self.assertTrue(clipped['status'].startswith('ECG clipping'))
        self.assertIsNone(movement['heart_rate_bpm'])
        self.assertTrue(movement['status'].startswith('Movement or noise'))

    def test_worker_publishes_filtered_rate_and_clears_it_on_lead_off(self):
        clock = SimulatedClock()
        monitor = sender.SensorMonitor.__new__(sender.SensorMonitor)
        monitor.stop = clock
        monitor.lock = threading.Lock()
        monitor.ecg_enabled = True
        monitor.ecg_trace = deque(maxlen=1200)
        monitor.states = {'ecg': dict(status='Starting', values={}, updated_mono=0.)}

        def read_sample(_bus, channel):
            if channel == 0:
                elapsed = clock.now - 100.
                return reference_ecg(elapsed) + 1.08*np.sin(2*np.pi*50*elapsed)
            return 3.3 if channel == 2 and 110. <= clock.now < 110.4 else 0.

        with (patch.object(sender, 'time', clock),
              patch.object(sender.smbus2, 'SMBus', return_value=nullcontext(), create=True),
              patch.object(sender, 'read_ecg_adc', side_effect=read_sample),
              patch.object(monitor, 'publish', wraps=monitor.publish) as published):
            monitor.ecg_worker()

        reports = published.call_args_list
        lead_off = next(i for i, report in enumerate(reports) if report.args[1] == 'Lead off: LO−')
        rates = [report.kwargs.get('heart_rate_bpm') for report in reports[:lead_off]]
        self.assertTrue(any(rate is not None and abs(rate-75.) <= .5 for rate in rates))
        self.assertTrue(all(report.kwargs.get('heart_rate_bpm') is None for report in reports[lead_off:]))
        self.assertTrue(monitor.ecg_trace and all(t >= 110.4 for t, _ in monitor.ecg_trace))


if __name__ == '__main__':
    unittest.main()

