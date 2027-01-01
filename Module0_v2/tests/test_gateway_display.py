"""Module 0 optional 0.96-inch OLED status display and touch/button pages.

All tests use synthetic gateway snapshots, fake I2C/GPIO/display hardware and
fake Linux procfs/sysfs trees. No OLED, Pi, radio or Firebase project is used.
"""
import copy
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Module0_v2'))
import gateway_display as display
import main

FIXED_NOW = datetime(2026, 12, 30, 14, 12, tzinfo=timezone(timedelta(hours=5, minutes=30)))


def sample_system():
    return {
        'board_c': 48.2,
        'cpu_percent': 23.4,
        'ram_percent': 46.0,
        'ram_used_mb': 1843.0,
        'ram_total_mb': 4000.0,
        'net_rx_bps': 9200.0,
        'net_tx_bps': 3100.0,
        'eth_speed_mbps': 1000,
        'eth_up': True,
        'interface': 'eth0',
    }


def sample_snapshot():
    return {
        'schema_version': 1,
        'timestamp': '2026-12-30T08:15:00+00:00',
        'receiver': {
            'radio_status': 'Listening',
            'state': 'receiving',
            'capture_age_seconds': 0.4,
            'delivery_latency_ms': {'median': 180},
            'rejected_snapshots': 0,
            'snapshots_received': 123,
            'receiver_address': '0013A200408DF0CE',
            'sender_address': '0013A200408DF0F0',
            'frames_received': 4821,
            'completed_messages': 402,
            'invalid_frames': 3,
            'duplicate_frames': 7,
            'reconnects': 1,
            'expired_assemblies': 2,
            'incomplete_assemblies': 0,
        },
        'cloud': {
            'status': 'Connected to Firebase',
            'last_error': None,
            'last_uploaded_at': '2026-12-30T08:15:00+00:00',
            'project_id': 'immortals-3',
            'uploaded_count': 398,
            'unsaved_count': 0,
            'patient_count': 12,
            'device_count': 3,
            'directory_seq': 31,
            'conflicts': 0,
            'pending_patients': 0,
            'pending_images': 0,
            'media_pending': 0,
            'uploaded_patients': 12,
            'queue': {'uploaded': 398, 'pending': 2, 'rejected': 0},
        },
        'gateway_api': {'enabled': False, 'state': 'disabled',
                        'requests': 0, 'rejected': 0},
    }


def sample_context():
    return dict(hostname='module0', http_port=8080, hint='TOUCH',
                uptime_seconds=135840, now=FIXED_NOW, system=sample_system())


def bit(frame, x, y):
    return bool((frame[x + (y // 8) * 128] >> (y % 8)) & 1)


def wait_for(predicate, timeout=2.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.01)
    return predicate()


def _commands(calls):
    return [payload for _, register, payload in calls if register == 0x00]


class FakeBus:
    def __init__(self):
        self.calls = []
        self.closed = False

    def write_i2c_block_data(self, address, register, values):
        self.calls.append((address, register, list(values)))

    def close(self):
        self.closed = True


class ConfigTests(unittest.TestCase):
    def test_receiver_config_display_is_disabled_and_valid(self):
        config = main.configuration()
        block = config['display']
        self.assertFalse(block['enabled'])
        self.assertEqual(block['i2c_bus'], 1)
        self.assertEqual(block['i2c_address'], 0x3C)
        self.assertEqual(block['gpio_chip'], 0)
        self.assertTrue(block['animation'])
        self.assertEqual(block['inputs'][0]['gpio'], 17)
        self.assertTrue(block['inputs'][0]['active_high'])
        self.assertEqual(block['inputs'][0]['pull'], 'down')
        saved = main.json.loads((ROOT / 'Module0_v2' / 'receiver_config.json').read_text())
        self.assertFalse(saved['display']['enabled'])
        self.assertTrue(saved['display']['animation'])

    def test_missing_display_config_defaults_off(self):
        for raw in (None, {}):
            config = display.normalize_config(raw)
            self.assertFalse(config['enabled'])
            self.assertTrue(config['animation'])
            self.assertEqual(config['i2c_address'], 0x3C)
            self.assertEqual(config['inputs'][0]['gpio'], 17)

    def test_valid_hex_address_and_second_button(self):
        config = display.normalize_config({
            'enabled': True, 'i2c_address': '0x3d', 'gpio_chip': 4,
            'animation': False,
            'inputs': [
                {'gpio': 17, 'active_high': False, 'pull': 'up', 'action': 'next'},
                {'gpio': 27, 'active_high': False, 'action': 'previous'},
            ],
        })
        self.assertTrue(config['enabled'])
        self.assertFalse(config['animation'])
        self.assertEqual(config['i2c_address'], 0x3D)
        self.assertEqual(config['gpio_chip'], 4)
        self.assertEqual(config['inputs'][1]['gpio'], 27)
        self.assertEqual(config['inputs'][1]['pull'], 'up')

    def test_invalid_display_config_is_rejected(self):
        invalid = [
            'bad', {'enabled': 'yes'}, {'animation': 'yes'}, {'i2c_bus': 99},
            {'i2c_bus': True}, {'i2c_address': '0x80'}, {'i2c_address': 'not-hex'},
            {'contrast': 300}, {'gpio_chip': -1}, {'refresh_seconds': 0.1},
            {'debounce_seconds': 5}, {'inputs': 'none'}, {'inputs': [{}]},
            {'inputs': [{'gpio': 0}]}, {'inputs': [{'gpio': 2}]},
            {'inputs': [{'gpio': 3}]}, {'inputs': [{'gpio': 14}]},
            {'inputs': [{'gpio': 15}]}, {'inputs': [{'gpio': 17}, {'gpio': 17}]},
            {'inputs': [{'gpio': 28}]}, {'inputs': [{'gpio': 4, 'active_high': 1}]},
            {'inputs': [{'gpio': 4, 'pull': 'float'}]},
            {'inputs': [{'gpio': 4, 'action': 'jump'}]},
            {'inputs': [{'gpio': 4}] * 5},
        ]
        for raw in invalid:
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    display.normalize_config(raw)


class FontAndRenderTests(unittest.TestCase):
    def test_font_and_icon_geometry(self):
        for character, rows in display.FONT5.items():
            self.assertEqual(len(rows), 7, character)
            self.assertTrue(all(len(row) == 5 for row in rows), character)
        for character, rows in display.FONT4.items():
            self.assertEqual(len(rows), 5, character)
            self.assertTrue(all(len(row) == 4 for row in rows), character)
        for name, rows in display.ICONS.items():
            lengths = {len(row) for row in rows}
            self.assertEqual(len(lengths), 1, name)
        self.assertTrue(set('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.:-/_~+!?#<>=,%').issubset(display.FONT5))
        self.assertTrue(set('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.:-/_~+!?#<>=,%').issubset(display.FONT4))
        self.assertEqual(display.PAGE_NAMES,
                         ('home', 'gateway', 'radio', 'cloud', 'data', 'device', 'system'))
        self.assertNotIn('vitals', display.PAGE_NAMES)

    def test_every_page_renders_a_fixed_header_and_unique_frame(self):
        snapshot = sample_snapshot()
        context = sample_context()
        frames = [display.render_page(index, snapshot, context) for index in range(7)]
        for frame in frames:
            self.assertEqual(len(frame), display.FRAME_BYTES)
            self.assertTrue(any(frame))
            for x in range(128):
                self.assertTrue(bit(frame, x, display.HEADER_RULE_Y))
            for x in range(128):
                self.assertFalse(bit(frame, x, 63))
        self.assertEqual(len(set(frames)), 7)

    def test_page_indicator_marks_active_page(self):
        snapshot = sample_snapshot()
        context = sample_context()
        first = display.render_page(0, snapshot, context)
        second = display.render_page(1, snapshot, context)
        last = display.render_page(6, snapshot, context)
        # Active pill is 3x3 at x=92 + 5*page; other dots are 2x2.
        self.assertTrue(bit(first, 92, 2))
        self.assertFalse(bit(second, 92, 2))
        self.assertTrue(bit(second, 97, 2))
        self.assertFalse(bit(first, 97, 2))
        self.assertTrue(bit(last, 92 + 5 * 6, 2))

    def test_page_content_is_spacious_with_two_tiles_and_fit_text(self):
        snapshot = sample_snapshot()
        context = sample_context()
        for page in range(7):
            icon, headline, sub, tiles, active = display._page_content(page, snapshot, context)
            self.assertEqual(len(tiles), 2, page)
            self.assertLessEqual(len(sub), 21, (page, sub))
            self.assertNotIn('..', sub)
            self.assertTrue(icon and headline)
            self.assertIsInstance(active, bool)
            self.assertEqual(len(display.render_page(page, snapshot, context)), 1024)
        # A long error is still safely truncated by the renderer.
        broken = sample_snapshot()
        broken['cloud']['last_error'] = 'A VERY LONG FIREBASE PERMISSION ERROR MESSAGE'
        self.assertTrue(any(display.render_page(3, broken, context)))

    def test_home_page_formats_12_hour_clock_and_date(self):
        self.assertEqual(display._format_clock_time(FIXED_NOW), '02:12 PM')
        self.assertEqual(display._format_clock_date(FIXED_NOW), 'WED 30 DEC 2026')
        self.assertEqual(display._format_clock_time(datetime(2026, 1, 1, 0, 5)), '12:05 AM')
        self.assertEqual(display._format_clock_date(datetime(2026, 1, 1, 0, 5)), 'THU 01 JAN 2026')
        self.assertEqual(display._format_clock_time(datetime(2026, 7, 4, 12, 0)), '12:00 PM')
        self.assertEqual(display._format_clock_time(datetime(2026, 7, 4, 23, 59)), '11:59 PM')
        _, headline, sub, _, active = display._page_content(0, sample_snapshot(), sample_context())
        self.assertEqual(headline, '02:12 PM')
        self.assertEqual(sub, 'WED 30 DEC 2026')
        self.assertTrue(active)

    def test_home_shows_live_online_zigbee_eth_and_constant_data_flow(self):
        snapshot = sample_snapshot()
        context = sample_context()
        home = display._home_data(snapshot, context)
        self.assertEqual(home['time'], '02:12 PM')
        self.assertEqual(home['date'], 'WED 30 DEC 2026')
        self.assertEqual(home['live'], 'LIVE')
        self.assertEqual(home['online'], 'ONLINE')
        self.assertEqual(home['zigbee'], 'LISTEN')
        self.assertEqual(home['eth'], '1G')

        changed = sample_snapshot()
        changed['cloud']['status'] = 'Firebase unavailable - submissions saved locally'
        changed['receiver']['radio_status'] = 'Disconnected - retrying'
        changed_context = sample_context()
        changed_context['system'] = dict(sample_system(), eth_speed_mbps=100)
        home = display._home_data(changed, changed_context)
        self.assertEqual((home['online'], home['zigbee'], home['eth']),
                         ('OFFLINE', 'DOWN', '100M'))
        self.assertEqual(display._format_eth(dict(eth_up=True, eth_speed_mbps=2500)), '2.5G')
        self.assertEqual(display._format_eth(dict(eth_up=True, eth_speed_mbps=None)), 'UP')
        self.assertEqual(display._format_eth(dict(eth_up=False, eth_speed_mbps=1000)), 'DOWN')
        self.assertEqual(display._format_eth({}), '--')

        # Home data-flow animation changes every frame and is static if disabled.
        first = display.render_page(0, snapshot, context, tick=0)
        second = display.render_page(0, snapshot, context, tick=1)
        self.assertNotEqual(first, second)
        static_a = display.render_page(0, snapshot, context, tick=0, animate=False)
        static_b = display.render_page(0, snapshot, context, tick=9, animate=False)
        self.assertEqual(static_a, static_b)

    def test_home_data_flow_uses_distinct_incoming_and_outgoing_styles(self):
        self.assertEqual(len(display.INCOMING_FLOW), 5)
        self.assertEqual(len(display.OUTGOING_FLOW), 5)
        # Incoming: solid comet with trailing dots. Outgoing: hollow ring.
        self.assertEqual(display.INCOMING_FLOW[2], '#####.#.#')
        self.assertEqual(display.OUTGOING_FLOW[2], '#...#')
        canvas = display.Canvas()
        display._data_flow(canvas, tick=0, animate=False)
        incoming = sum(1 for y in range(display.INCOMING_FLOW_Y, display.INCOMING_FLOW_Y + 5)
                       for x in range(display.HOME_FLOW_LEFT, display.WIDTH)
                       if canvas.get(x, y))
        outgoing = sum(1 for y in range(display.OUTGOING_FLOW_Y, display.OUTGOING_FLOW_Y + 5)
                       for x in range(display.HOME_FLOW_LEFT, display.WIDTH)
                       if canvas.get(x, y))
        self.assertGreater(incoming, outgoing)
        self.assertGreater(outgoing, 0)
        # Incoming moves left; outgoing moves right on each animated tick.
        self.assertEqual(display._flow_phase(0, True), 0)
        self.assertEqual(display._flow_phase(1, True), 2)
        self.assertEqual(display._flow_phase(9, False), 0)
        incoming_before = display._flow_positions(
            display.INCOMING_FLOW_WIDTH, display.INCOMING_FLOW_SPACING, 4, 0, -1)
        incoming_after = display._flow_positions(
            display.INCOMING_FLOW_WIDTH, display.INCOMING_FLOW_SPACING, 4, 2, -1)
        self.assertEqual(incoming_after,
                         [(x - 2) % display.INCOMING_FLOW_WIDTH for x in incoming_before])
        outgoing_before = display._flow_positions(
            display.OUTGOING_FLOW_WIDTH, display.OUTGOING_FLOW_SPACING, 5, 0, 1, offset=7)
        outgoing_after = display._flow_positions(
            display.OUTGOING_FLOW_WIDTH, display.OUTGOING_FLOW_SPACING, 5, 2, 1, offset=7)
        self.assertEqual(outgoing_after,
                         [(x + 2) % display.OUTGOING_FLOW_WIDTH for x in outgoing_before])
        snapshot = sample_snapshot()
        context = sample_context()
        frame = display.render_page(0, snapshot, context, tick=1)
        for x in range(display.WIDTH):
            self.assertFalse(bit(frame, x, 62))
            self.assertFalse(bit(frame, x, 63))

    def test_cloud_page_surfaces_upload_problems_before_last_time(self):
        snapshot = sample_snapshot()
        context = sample_context()
        snapshot['cloud']['queue']['rejected'] = 2
        snapshot['cloud']['unsaved_count'] = 1
        _, _, sub, _, active = display._page_content(3, snapshot, context)
        self.assertIn('2 REJ / 1 UNSAVED', sub)
        self.assertTrue(active)
        snapshot['cloud']['last_error'] = 'permission denied on readings'
        _, _, sub, _, active = display._page_content(3, snapshot, context)
        self.assertTrue(sub.startswith('ERR '))
        snapshot['cloud']['status'] = 'Firebase unavailable - submissions saved locally'
        _, _, _, _, active = display._page_content(3, snapshot, context)
        self.assertFalse(active)

    def test_gateway_page_shows_device_and_patient_counts(self):
        snapshot = sample_snapshot()
        context = sample_context()
        icon, headline, sub, tiles, active = display._page_content(1, snapshot, context)
        self.assertEqual(icon, 'antenna')
        self.assertEqual(headline, 'LISTENING')
        self.assertEqual(sub, 'LIVE / 0.4S AGO')
        self.assertTrue(active)
        self.assertEqual([(label, value) for _, label, value in tiles],
                         [('DEVICES', '3'), ('PATIENTS', '12')])

    def test_transition_frames_slide_between_pages_and_match_endpoints(self):
        snapshot = sample_snapshot()
        context = sample_context()
        first = display.render_page(0, snapshot, context, tick=3)
        second = display.render_page(1, snapshot, context, tick=3)
        self.assertEqual(display.render_transition(0, 1, 0.0, snapshot, context, tick=3), first)
        self.assertEqual(display.render_transition(0, 1, 1.0, snapshot, context, tick=3), second)
        start = display.render_transition(0, 1, 0.2, snapshot, context, tick=3)
        middle = display.render_transition(0, 1, 0.5, snapshot, context, tick=3)
        end = display.render_transition(0, 1, 0.8, snapshot, context, tick=3)
        self.assertEqual(len({first, second, start, middle, end}), 5)
        reverse = display.render_transition(1, 0, 0.5, snapshot, context, tick=3)
        self.assertNotEqual(middle, reverse)
        wrap = display.render_transition(6, 0, 0.5, snapshot, context, tick=3)
        self.assertNotIn(wrap, (first, second))
        self.assertNotEqual(display.render_transition(6, 0, 0.5, snapshot, context, tick=3),
                            display.render_transition(0, 6, 0.5, snapshot, context, tick=3))

    def test_animations_change_frames_and_can_be_disabled(self):
        snapshot = sample_snapshot()
        context = sample_context()
        # Radio wave pulse, cloud upload notch, device chip core and server LED.
        self.assertNotEqual(display.render_page(1, snapshot, context, tick=0),
                            display.render_page(1, snapshot, context, tick=4))
        self.assertNotEqual(display.render_page(3, snapshot, context, tick=0),
                            display.render_page(3, snapshot, context, tick=4))
        self.assertNotEqual(display.render_page(5, snapshot, context, tick=0),
                            display.render_page(5, snapshot, context, tick=5))
        self.assertNotEqual(display.render_page(6, snapshot, context, tick=0),
                            display.render_page(6, snapshot, context, tick=5))
        # Static mode keeps every page stable across ticks.
        for page in range(7):
            static_a = display.render_page(page, snapshot, context, tick=0, animate=False)
            static_b = display.render_page(page, snapshot, context, tick=9, animate=False)
            self.assertEqual(static_a, static_b, page)

    def test_device_page_reads_only_gateway_device_stats(self):
        snapshot = sample_snapshot()
        context = sample_context()
        icon, headline, sub, tiles, active = display._page_content(5, snapshot, context)
        self.assertEqual(icon, 'chip')
        self.assertEqual(headline, 'CPU 23%')
        self.assertEqual(sub, 'NET 12K/S')
        self.assertTrue(active)
        self.assertEqual([(label, value) for _, label, value in tiles],
                         [('RAM', '46%'), ('BOARD', '48C')])
        _, headline, sub, tiles, active = display._device_page({
            'cpu_percent': float('nan'), 'ram_percent': float('inf'),
            'board_c': 'bad', 'net_rx_bps': None, 'net_tx_bps': 'bad'})
        self.assertEqual(headline, 'CPU --')
        self.assertEqual(sub, 'NET --')
        self.assertEqual([value for _, _, value in tiles], ['--', '--'])
        self.assertFalse(active)
        self.assertEqual(display._format_rate(999), '999B/S')
        self.assertEqual(display._format_rate(12000), '12K/S')
        self.assertEqual(display._format_rate(2_500_000), '2.5M/S')
        self.assertEqual(display._format_rate(None), '--')
        # Changing patient vitals or details must not change any page.
        plain = sample_snapshot()
        with_patient = copy.deepcopy(plain)
        with_patient['patients'] = [{'name': 'Asha Example', 'patient_id': 'IMM-TEST'}]
        with_patient['snapshot'] = {
            'patient': {'name': 'Asha Example'},
            'sensors': {
                'pulse': {'status': 'Fresh', 'values': {'heart_rate_bpm': 76, 'spo2_percent': 98}},
                'ecg': {'status': 'Fresh', 'values': {'candidate_bpm': 75}},
                'mlx': {'status': 'Fresh', 'values': {'object_c': 36.7}},
            },
            'waveforms': {'pulse': {'values': [1, 2, 3]}},
        }
        for page in range(7):
            self.assertEqual(display.render_page(page, plain, context, tick=2),
                             display.render_page(page, with_patient, context, tick=2))
        # Counts are allowed and do affect the count pages.
        counted = copy.deepcopy(plain)
        counted['cloud']['patient_count'] = 99
        counted['cloud']['device_count'] = 8
        self.assertNotEqual(display.render_page(1, plain, context),
                            display.render_page(1, counted, context))

    def test_missing_nonfinite_and_malformed_values_are_safe(self):
        for malformed in (None, [], 'bad',
                          {'receiver': 'x', 'cloud': [], 'snapshot': 3, 'gateway_api': []}):
            for page in range(7):
                frame = display.render_page(page, malformed, malformed)
                self.assertEqual(len(frame), display.FRAME_BYTES)
                self.assertTrue(any(frame))

    def test_cloud_and_zigbee_states_are_shortened(self):
        self.assertEqual(display._short_radio('Listening'), 'LISTENING')
        self.assertEqual(display._short_radio('Disconnected - retrying'), 'RADIO DOWN')
        self.assertEqual(display._short_cloud('Connected to Firebase'), 'CLOUD ONLINE')
        self.assertEqual(display._short_cloud('Firebase unavailable \u2014 submissions saved locally'),
                         'CLOUD OFFLINE')
        self.assertEqual(display._short_state('receiving'), 'LIVE')
        self.assertEqual(display._short_api('disabled'), 'OFF')
        self.assertEqual(display._short_online('Connected to Firebase'), 'ONLINE')
        self.assertEqual(display._short_online('Firebase unavailable'), 'OFFLINE')
        self.assertEqual(display._short_zigbee('Listening'), 'LISTEN')
        self.assertEqual(display._short_cloud_time('2026-12-30T08:15:00+00:00'), '08:15 UTC')
        self.assertEqual(display._format_uptime(135840), '1D13H')
        self.assertEqual(display._compact_number(4821), '4821')
        self.assertEqual(display._compact_number(12345), '12.3K')
        self.assertEqual(display._compact_number(None), '--')
        self.assertEqual(display._percent(46.4), '46%')
        self.assertEqual(display._percent(150), '100%')
        self.assertEqual(display._percent(None), '--')

    def test_long_text_is_truncated_to_the_column_width(self):
        canvas = display.Canvas()
        text = canvas.fit_text('A VERY LONG HOSTNAME THAT CANNOT FIT', False, 107)
        self.assertLessEqual(canvas.text_width(text, False), 107)
        tiny = canvas.fit_text('TOO MUCH SECONDARY STATUS TEXT', True, 107)
        self.assertLessEqual(canvas.text_width(tiny, True), 107)
        self.assertEqual(canvas.text_width_scaled('02:12 PM', 2), 94)


class SystemStatsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

    def test_reads_board_cpu_ram_network_speed_and_rates(self):
        self.write('sys/class/thermal/thermal_zone0/temp', '48200\n')
        self.write('proc/stat', 'cpu  100 0 50 850 0 0 0 0\ncpu0 1 2 3 4\n')
        self.write('proc/meminfo', 'MemTotal: 4096000 kB\nMemFree: 100000 kB\n'
                                   'MemAvailable: 2048000 kB\nBuffers: 1000 kB\nCached: 5000 kB\n')
        net = 'sys/class/net/eth0'
        self.write(net + '/statistics/rx_bytes', '1000\n')
        self.write(net + '/statistics/tx_bytes', '500\n')
        self.write(net + '/speed', '1000\n')
        self.write(net + '/operstate', 'up\n')

        clock = [10.0]
        stats = display.SystemStats(root=self.root, clock=lambda: clock[0])
        first = stats.sample()
        self.assertAlmostEqual(first['board_c'], 48.2)
        self.assertAlmostEqual(first['cpu_percent'], 15.0)
        self.assertAlmostEqual(first['ram_percent'], 50.0)
        self.assertAlmostEqual(first['ram_used_mb'], 2000.0)
        self.assertAlmostEqual(first['ram_total_mb'], 4000.0)
        self.assertEqual(first['interface'], 'eth0')
        self.assertEqual(first['eth_speed_mbps'], 1000)
        self.assertTrue(first['eth_up'])
        self.assertIsNone(first['net_rx_bps'])
        self.assertIsNone(first['net_tx_bps'])

        clock[0] = 12.0
        self.write('proc/stat', 'cpu  300 0 100 1600 0 0 0 0\n')
        self.write(net + '/statistics/rx_bytes', '3000\n')
        self.write(net + '/statistics/tx_bytes', '1500\n')
        second = stats.sample()
        self.assertAlmostEqual(second['cpu_percent'], 25.0)
        self.assertAlmostEqual(second['net_rx_bps'], 1000.0)
        self.assertAlmostEqual(second['net_tx_bps'], 500.0)

    def test_missing_or_bad_files_return_none_and_fallback_interface(self):
        empty = self.root / 'missing'
        stats = display.SystemStats(root=empty)
        result = stats.sample()
        self.assertTrue(all(result[key] is None for key in
                            ('board_c', 'cpu_percent', 'ram_percent', 'net_rx_bps',
                             'eth_speed_mbps', 'eth_up', 'interface')))
        self.write('proc/stat', 'not a cpu line\n')
        self.write('sys/class/net/enp1s0/operstate', 'down\n')
        self.write('sys/class/thermal/thermal_zone0/temp', 'not-a-number\n')
        stats = display.SystemStats(root=self.root)
        result = stats.sample()
        self.assertIsNone(result['cpu_percent'])
        self.assertIsNone(result['board_c'])
        self.assertEqual(result['interface'], 'enp1s0')
        self.assertFalse(result['eth_up'])
        self.assertIsNone(result['eth_speed_mbps'])


class DriverTests(unittest.TestCase):
    def test_ssd1306_initialises_and_writes_full_frame(self):
        bus = FakeBus()
        oled = display.Ssd1306Display(address=0x3C, contrast=0xCF, bus=bus)
        self.assertTrue(all(call[0] == 0x3C for call in bus.calls))
        commands = [cmd for _, register, cmd in bus.calls if register == 0x00]
        self.assertIn([0xAE], commands)
        self.assertIn([0x8D, 0x14], commands)  # Charge pump on.
        self.assertIn([0xA8, 0x3F], commands)  # 64-row multiplex.
        self.assertIn([0x81, 0xCF], commands)  # Contrast.
        self.assertIn([0x2E], commands)  # Scroll off.
        self.assertIn([0xAF], commands)  # Display on.
        self.assertEqual(commands[-2:], [[0x21, 0, 127], [0x22, 0, 7]])
        data = b''.join(bytes(payload) for _, register, payload in bus.calls
                        if register == 0x40)
        self.assertEqual(data, bytes(display.FRAME_BYTES))

        bus.calls.clear()
        frame = bytes(range(256)) * 4
        oled.show(frame)
        self.assertTrue(all(register == 0x40 and len(payload) == 16
                            for _, register, payload in bus.calls[2:]))
        self.assertEqual(b''.join(bytes(payload) for _, register, payload in bus.calls[2:]),
                         frame)
        with self.assertRaises(ValueError):
            oled.show(b'short')
        oled.close()
        self.assertEqual(bus.calls[-1][2], [0xAE])
        self.assertTrue(bus.closed)

    def test_ssd1306_partial_update_sends_only_changed_columns(self):
        bus = FakeBus()
        oled = display.Ssd1306Display(address=0x3C, bus=bus)
        base = bytes(range(256)) * 4
        bus.calls.clear()
        self.assertFalse(oled.update(base, base))
        self.assertEqual(bus.calls, [])
        changed = bytearray(base)
        changed[3] ^= 0xFF
        changed[2 * 128 + 5] ^= 0xFF
        self.assertTrue(oled.update(bytes(changed), base))
        self.assertEqual(_commands(bus.calls),
                         [[0x21, 3, 3], [0x22, 0, 0], [0x21, 5, 5], [0x22, 2, 2]])
        data = [payload for _, register, payload in bus.calls if register == 0x40]
        self.assertEqual([len(payload) for payload in data], [1, 1])
        self.assertEqual(data[0][0], changed[3])
        self.assertEqual(data[1][0], changed[2 * 128 + 5])

        bus.calls.clear()
        heavy = bytes(value ^ 0x55 for value in base)
        self.assertTrue(oled.update(heavy, base))
        self.assertEqual(_commands(bus.calls)[:2], [[0x21, 0, 127], [0x22, 0, 7]])
        with self.assertRaises(ValueError):
            oled.update(b'short', base)
        oled.close()

    def test_gpio_inputs_claim_pull_and_report_active_level(self):
        class FakeGpio:
            SET_PULL_UP = 32
            SET_PULL_DOWN = 64

            def __init__(self):
                self.opened = None
                self.claimed = []
                self.levels = {}
                self.closed = []

            def gpiochip_open(self, chip):
                self.opened = chip
                return 'handle'

            def gpio_claim_input(self, handle, gpio, flags=0):
                self.claimed.append((handle, gpio, flags))

            def gpio_read(self, handle, gpio):
                return self.levels.get(gpio, 0)

            def gpiochip_close(self, handle):
                self.closed.append(handle)

        fake = FakeGpio()
        inputs = display.GpioInputs(fake, 0, [
            {'gpio': 17, 'active_high': True, 'pull': 'down', 'action': 'next'},
            {'gpio': 27, 'active_high': False, 'pull': 'up', 'action': 'previous'},
            {'gpio': 5, 'active_high': True, 'pull': 'none', 'action': 'next'},
        ])
        self.assertEqual(fake.opened, 0)
        self.assertEqual(fake.claimed, [('handle', 17, 64), ('handle', 27, 32),
                                        ('handle', 5, 0)])
        self.assertEqual(inputs.read(), [False, True, False])
        fake.levels = {17: 1, 27: 0, 5: 1}
        self.assertEqual(inputs.read(), [True, True, True])
        inputs.close()
        inputs.close()
        self.assertEqual(fake.closed, ['handle'])

        failing = FakeGpio()

        def reject(*args):
            raise RuntimeError('busy GPIO')

        failing.gpio_claim_input = reject
        with self.assertRaises(RuntimeError):
            display.GpioInputs(failing, 0, [
                {'gpio': 17, 'active_high': True, 'pull': 'down', 'action': 'next'}])
        self.assertEqual(failing.closed, ['handle'])

    def test_input_tracker_debounces_and_reports_press_edges(self):
        tracker = display.InputTracker(('next', 'previous'), debounce_seconds=0.05)
        self.assertEqual(tracker.poll((False, False), 0.0), [])
        self.assertEqual(tracker.poll((True, False), 0.01), [])
        self.assertEqual(tracker.poll((False, False), 0.02), [])  # bounce
        self.assertEqual(tracker.poll((True, False), 0.03), [])
        self.assertEqual(tracker.poll((True, False), 0.07), [])
        self.assertEqual(tracker.poll((True, False), 0.08), ['next'])
        self.assertEqual(tracker.poll((True, False), 1.0), [])  # held, no repeat
        self.assertEqual(tracker.poll((False, False), 1.01), [])
        self.assertEqual(tracker.poll((False, True), 1.02), [])
        self.assertEqual(tracker.poll((False, True), 1.08), ['previous'])
        self.assertEqual(tracker.poll((False, False), 2.0), [])

    def test_input_tracker_ignores_short_glitches(self):
        tracker = display.InputTracker(('next',), debounce_seconds=0.05)
        self.assertEqual(tracker.poll((True,), 0.0), [])
        self.assertEqual(tracker.poll((False,), 0.03), [])
        self.assertEqual(tracker.poll((False,), 0.2), [])


class FakeDisplay:
    def __init__(self, fail_show=False):
        self.frames = []
        self.closed = False
        self.fail_show = fail_show
        self.updates = 0

    def show(self, frame):
        if self.fail_show:
            raise OSError('I2C NACK')
        self.frames.append(frame)

    def update(self, frame, previous=None):
        if self.fail_show:
            raise OSError('I2C NACK')
        self.updates += 1
        if frame != previous:
            self.frames.append(frame)
        return frame != previous

    def close(self):
        self.closed = True


class FakeInputs:
    def __init__(self, inputs, chip):
        self.chip = chip
        self.pressed = [False] * len(inputs)
        self.read_count = 0
        self.closed = False

    def read(self):
        self.read_count += 1
        return list(self.pressed)

    def close(self):
        self.closed = True


class FakeStats:
    def __init__(self, values=None):
        self.values = dict(values or sample_system())
        self.calls = 0

    def sample(self):
        self.calls += 1
        return dict(self.values)


class FakeReceiver:
    def __init__(self, snapshot=None):
        self.config = dict(http_port=8080)
        self.stop = threading.Event()
        self.snapshot_value = snapshot or sample_snapshot()

    def snapshot(self):
        return copy.deepcopy(self.snapshot_value)


class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.receiver = FakeReceiver()
        self.displays = []
        self.inputs = []
        self.stats = FakeStats()

        def display_factory(config):
            item = FakeDisplay()
            self.displays.append(item)
            return item

        def inputs_factory(inputs, chip):
            item = FakeInputs(inputs, chip)
            self.inputs.append(item)
            return item

        self.display_factory = display_factory
        self.inputs_factory = inputs_factory

    def tearDown(self):
        self.receiver.stop.set()

    def make(self, **overrides):
        config = dict(enabled=True, refresh_seconds=0.2, debounce_seconds=0.01,
                      animation=True,
                      inputs=[{'gpio': 17, 'active_high': True, 'pull': 'down',
                               'action': 'next'}])
        config.update(overrides)
        worker = display.GatewayDisplay(
            self.receiver, config,
            display_factory=self.display_factory,
            inputs_factory=self.inputs_factory,
            system_stats=self.stats)
        worker.RETRY_SECONDS = 0.03
        worker.ERROR_RETRY_SECONDS = 0.03
        worker.FRAME_SECONDS = 0.02
        worker.TRANSITION_SECONDS = 0.05
        return worker

    def test_disabled_worker_does_not_start(self):
        worker = display.GatewayDisplay(self.receiver, None,
                                        display_factory=self.display_factory,
                                        inputs_factory=self.inputs_factory,
                                        system_stats=self.stats)
        self.assertFalse(worker.enabled)
        self.assertFalse(worker.start())
        self.assertIsNone(worker.thread)
        self.assertEqual(self.displays, [])

    def test_worker_renders_and_cycles_pages_on_touch(self):
        worker = self.make()
        try:
            self.assertTrue(worker.start())
            self.assertTrue(wait_for(lambda: self.displays and self.displays[0].frames))
            self.assertEqual(worker.page, 0)
            self.assertEqual(self.inputs[0].chip, 0)
            before = len(self.displays[0].frames)
            self.inputs[0].pressed[0] = True
            self.assertTrue(wait_for(lambda: worker.page == 1))
            self.assertTrue(wait_for(lambda: len(self.displays[0].frames) > before))
            self.inputs[0].pressed[0] = False
            released = self.inputs[0].read_count
            self.assertTrue(wait_for(lambda: self.inputs[0].read_count >= released + 2))
            self.assertEqual(worker.page, 1)
            before = len(self.displays[0].frames)
            self.inputs[0].pressed[0] = True
            self.assertTrue(wait_for(lambda: worker.page == 2))
            self.assertTrue(wait_for(lambda: len(self.displays[0].frames) > before))
        finally:
            worker.stop()
        self.assertFalse(worker.thread)
        self.assertTrue(self.displays[0].closed)
        self.assertTrue(self.inputs[0].closed)

    def test_previous_action_wraps_to_last_page(self):
        worker = self.make(inputs=[{'gpio': 27, 'active_high': False, 'pull': 'up',
                                    'action': 'previous'}])
        worker.start()
        try:
            self.assertTrue(wait_for(lambda: self.displays and self.displays[0].frames))
            self.inputs[0].pressed[0] = True
            self.assertTrue(wait_for(lambda: worker.page == len(display.PAGE_NAMES) - 1))
            self.assertEqual(worker.page, 6)
        finally:
            worker.stop()

    def test_worker_plays_a_slide_transition_between_pages(self):
        worker = self.make()
        worker.FRAME_SECONDS = 0.02
        worker.TRANSITION_SECONDS = 0.5
        worker.start()
        try:
            self.assertTrue(wait_for(lambda: self.displays and self.displays[0].frames))
            self.inputs[0].pressed[0] = True
            self.assertTrue(wait_for(lambda: worker.page == 1 and worker.transition_from == 0))
            self.assertTrue(wait_for(lambda: worker.transition_progress > 0.0))
            self.assertTrue(wait_for(lambda: worker.transition_from is None, timeout=2.0))
            self.assertEqual(worker.transition_progress, 1.0)
        finally:
            worker.stop()

    def test_worker_home_data_flow_animates_without_new_snapshot(self):
        worker = self.make(refresh_seconds=60.0)
        calls = []
        original = self.receiver.snapshot

        def snapshot():
            calls.append(1)
            return original()

        self.receiver.snapshot = snapshot
        worker.start()
        try:
            self.assertTrue(wait_for(lambda: self.displays and self.displays[0].frames))
            count = len(self.displays[0].frames)
            self.assertTrue(wait_for(lambda: len(self.displays[0].frames) > count + 2))
            self.assertEqual(len(calls), 1)
        finally:
            worker.stop()

    def test_worker_animation_can_be_disabled(self):
        worker = self.make(animation=False, refresh_seconds=60.0)
        worker.start()
        try:
            self.assertTrue(wait_for(lambda: self.displays and self.displays[0].frames))
            count = len(self.displays[0].frames)
            time.sleep(0.15)
            self.assertEqual(len(self.displays[0].frames), count)
            self.assertEqual(worker.page, 0)
            self.inputs[0].pressed[0] = True
            self.assertTrue(wait_for(lambda: worker.page == 1))
            self.assertIsNone(worker.transition_from)
            self.assertTrue(wait_for(lambda: len(self.displays[0].frames) > count))
        finally:
            worker.stop()

    def test_missing_hardware_retries_without_stopping_worker(self):
        attempts = []
        created = []

        def factory(config):
            attempts.append(config)
            if len(attempts) == 1:
                raise OSError('no SSD1306 at 0x3C')
            item = FakeDisplay()
            created.append(item)
            return item

        worker = self.make()
        worker.display_factory = factory
        worker.start()
        try:
            self.assertTrue(wait_for(lambda: len(attempts) >= 2, timeout=2.0))
            self.assertTrue(wait_for(lambda: any(item.frames for item in created)))
            self.assertIsNotNone(worker.thread)
            self.assertTrue(worker.thread.is_alive())
        finally:
            worker.stop()
        self.assertTrue(attempts[0]['enabled'])
        self.assertTrue(created[-1].closed)

    def test_display_error_closes_hardware_and_recovers(self):
        made = []

        def factory(config):
            item = FakeDisplay(fail_show=not made)
            made.append(item)
            return item

        worker = self.make()
        worker.display_factory = factory
        worker.start()
        try:
            self.assertTrue(wait_for(lambda: len(made) >= 2, timeout=2.0))
            self.assertTrue(wait_for(lambda: made[1].frames))
            self.assertTrue(made[0].closed)
        finally:
            worker.stop()
        self.assertTrue(made[-1].closed)

    def test_snapshot_failure_does_not_kill_worker(self):
        calls = []

        def snapshot():
            calls.append(1)
            if len(calls) == 1:
                raise RuntimeError('database busy')
            return sample_snapshot()

        self.receiver.snapshot = snapshot
        worker = self.make()
        worker.start()
        try:
            self.assertTrue(wait_for(lambda: self.displays and self.displays[-1].frames))
            self.assertGreaterEqual(len(calls), 2)
        finally:
            worker.stop()

    def test_worker_stops_when_receiver_stops(self):
        worker = self.make(refresh_seconds=60)
        worker.start()
        self.assertTrue(wait_for(lambda: self.displays and self.displays[0].frames))
        self.receiver.stop.set()
        self.assertTrue(wait_for(lambda: worker.thread is not None and not worker.thread.is_alive()))
        self.assertTrue(self.displays[0].closed)
        self.assertTrue(self.inputs[0].closed)

    def test_context_hint_and_device_stats(self):
        self.receiver.config['http_port'] = 9090
        touch = display.GatewayDisplay(self.receiver, {'enabled': True}, system_stats=self.stats)
        context = touch.context()
        self.assertIsInstance(context['now'], datetime)
        self.assertEqual(context['system'], self.stats.values)
        self.assertEqual(context['hint'], 'TOUCH')
        button = display.GatewayDisplay(self.receiver, {
            'enabled': True, 'inputs': [{'gpio': 17, 'active_high': False}]},
            system_stats=self.stats)
        self.assertEqual(button.context()['hint'], 'BUTTON')
        none = display.GatewayDisplay(self.receiver, {
            'enabled': True, 'inputs': []}, system_stats=self.stats)
        self.assertEqual(none.context()['hint'], 'NO INPUT')
        self.assertEqual(none.context()['http_port'], 9090)


if __name__ == '__main__':
    unittest.main()
