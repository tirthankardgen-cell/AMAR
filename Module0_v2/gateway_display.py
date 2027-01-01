"""Module 0 gateway OLED status display and touch/button page cycling.

Optional independent worker for a 0.96-inch 128x64 SSD1306 I2C OLED and one
TTP223 touch sensor or momentary push button on a Raspberry Pi GPIO. Seven
icon-led pages cover the home clock/data flow, gateway link and counts, Zigbee,
cloud/queue, patient directory counts, gateway device health (board, CPU, RAM,
network) and system status. No patient vitals, names or patient details are
rendered. Display or input failures are logged and retried without affecting
radio reception, durable storage, cloud upload or the LAN dashboard.
"""
from __future__ import annotations

from datetime import datetime
import logging
import math
from pathlib import Path
import socket
import threading
import time

WIDTH = 128
HEIGHT = 64
FRAME_BYTES = WIDTH * HEIGHT // 8
PAGE_NAMES = ('home', 'gateway', 'radio', 'cloud', 'data', 'device', 'system')
PAGE_TITLES = ('HOME', 'GATEWAY', 'ZIGBEE', 'CLOUD', 'DATA', 'DEVICE', 'SYSTEM')
HEADER_RULE_Y = 9
CONTENT_TOP = 11
HEADER_DOTS_X = 92
HEADER_DOTS_STEP = 5
WEEKDAYS = ('MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN')
MONTHS = ('JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN',
          'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC')

DEFAULTS = dict(
    enabled=False,
    i2c_bus=1,
    i2c_address=0x3C,
    contrast=0xCF,
    gpio_chip=0,
    refresh_seconds=1.0,
    debounce_seconds=0.05,
    animation=True,
    inputs=[dict(gpio=17, active_high=True, pull='down', action='next')],
)

# The OLED sits on I2C1 (GPIO2/3), the gateway radio owns GPIO14/15, and
# GPIO0/1 are the HAT ID EEPROM pins (physical pins 27/28). Reject all of
# them for key/touch inputs; GPIO17 (pin 11) and GPIO27 (pin 13) are free.
RESERVED_INPUT_GPIOS = frozenset({0, 1, 2, 3, 14, 15})

# 5x7 font for values, titles and primary status text (row-major, '#' pixels).
FONT5 = {
    ' ': ('.....',) * 7,
    'A': ('.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'),
    'B': ('####.', '#...#', '#...#', '####.', '#...#', '#...#', '####.'),
    'C': ('.###.', '#...#', '#....', '#....', '#....', '#...#', '.###.'),
    'D': ('####.', '#...#', '#...#', '#...#', '#...#', '#...#', '####.'),
    'E': ('#####', '#....', '#....', '####.', '#....', '#....', '#####'),
    'F': ('#####', '#....', '#....', '####.', '#....', '#....', '#....'),
    'G': ('.###.', '#...#', '#....', '#.###', '#...#', '#...#', '.###.'),
    'H': ('#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'),
    'I': ('.###.', '..#..', '..#..', '..#..', '..#..', '..#..', '.###.'),
    'J': ('..###', '...#.', '...#.', '...#.', '...#.', '#..#.', '.##..'),
    'K': ('#...#', '#..#.', '#.#..', '##...', '#.#..', '#..#.', '#...#'),
    'L': ('#....', '#....', '#....', '#....', '#....', '#....', '#####'),
    'M': ('#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'),
    'N': ('#...#', '##..#', '#.#.#', '#..##', '#...#', '#...#', '#...#'),
    'O': ('.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'),
    'P': ('####.', '#...#', '#...#', '####.', '#....', '#....', '#....'),
    'Q': ('.###.', '#...#', '#...#', '#...#', '#.#.#', '#..#.', '.##.#'),
    'R': ('####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'),
    'S': ('.####', '#....', '#....', '.###.', '....#', '....#', '####.'),
    'T': ('#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'),
    'U': ('#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'),
    'V': ('#...#', '#...#', '#...#', '#...#', '#...#', '.#.#.', '..#..'),
    'W': ('#...#', '#...#', '#...#', '#.#.#', '#.#.#', '##.##', '#...#'),
    'X': ('#...#', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '#...#'),
    'Y': ('#...#', '#...#', '.#.#.', '..#..', '..#..', '..#..', '..#..'),
    'Z': ('#####', '....#', '...#.', '..#..', '.#...', '#....', '#####'),
    '0': ('.###.', '#...#', '#..##', '#.#.#', '##..#', '#...#', '.###.'),
    '1': ('..#..', '.##..', '..#..', '..#..', '..#..', '..#..', '.###.'),
    '2': ('.###.', '#...#', '....#', '...#.', '..#..', '.#...', '#####'),
    '3': ('#####', '...#.', '..#..', '...#.', '....#', '#...#', '.###.'),
    '4': ('...#.', '..##.', '.#.#.', '#..#.', '#####', '...#.', '...#.'),
    '5': ('#####', '#....', '####.', '....#', '....#', '#...#', '.###.'),
    '6': ('..##.', '.#...', '#....', '####.', '#...#', '#...#', '.###.'),
    '7': ('#####', '....#', '...#.', '..#..', '.#...', '.#...', '.#...'),
    '8': ('.###.', '#...#', '#...#', '.###.', '#...#', '#...#', '.###.'),
    '9': ('.###.', '#...#', '#...#', '.####', '....#', '...#.', '.##..'),
    '.': ('.....', '.....', '.....', '.....', '.....', '..##.', '..##.'),
    ':': ('.....', '..##.', '..##.', '.....', '..##.', '..##.', '.....'),
    '-': ('.....', '.....', '.....', '#####', '.....', '.....', '.....'),
    '_': ('.....', '.....', '.....', '.....', '.....', '.....', '#####'),
    '/': ('....#', '...#.', '...#.', '..#..', '.#...', '.#...', '#....'),
    '%': ('##..#', '##.#.', '...#.', '..#..', '.#...', '.#.##', '#..##'),
    '+': ('.....', '..#..', '..#..', '#####', '..#..', '..#..', '.....'),
    '~': ('.....', '.....', '.#...', '#.#.#', '...#.', '.....', '.....'),
    '?': ('.###.', '#...#', '....#', '...#.', '..#..', '.....', '..#..'),
    '!': ('..#..', '..#..', '..#..', '..#..', '..#..', '.....', '..#..'),
    '#': ('.#.#.', '.#.#.', '#####', '.#.#.', '#####', '.#.#.', '.#.#.'),
    '<': ('...#.', '..#..', '.#...', '#....', '.#...', '..#..', '...#.'),
    '>': ('.#...', '..#..', '...#.', '....#', '...#.', '..#..', '.#...'),
    '=': ('.....', '.....', '#####', '.....', '#####', '.....', '.....'),
    ',': ('.....', '.....', '.....', '.....', '..##.', '..#..', '.#...'),
}

# 4x5 micro font for labels and dense secondary statistics.
FONT4 = {
    ' ': ('....',) * 5,
    'A': ('.##.', '#..#', '####', '#..#', '#..#'),
    'B': ('###.', '#..#', '###.', '#..#', '###.'),
    'C': ('.###', '#...', '#...', '#...', '.###'),
    'D': ('###.', '#..#', '#..#', '#..#', '###.'),
    'E': ('####', '#...', '###.', '#...', '####'),
    'F': ('####', '#...', '###.', '#...', '#...'),
    'G': ('.###', '#...', '#.##', '#..#', '.###'),
    'H': ('#..#', '#..#', '####', '#..#', '#..#'),
    'I': ('####', '.##.', '.##.', '.##.', '####'),
    'J': ('..##', '...#', '...#', '#..#', '.##.'),
    'K': ('#..#', '#.#.', '##..', '#.#.', '#..#'),
    'L': ('#...', '#...', '#...', '#...', '####'),
    'M': ('#..#', '####', '####', '#..#', '#..#'),
    'N': ('#..#', '##.#', '#.##', '#..#', '#..#'),
    'O': ('.##.', '#..#', '#..#', '#..#', '.##.'),
    'P': ('###.', '#..#', '###.', '#...', '#...'),
    'Q': ('.##.', '#..#', '#..#', '#.##', '.###'),
    'R': ('###.', '#..#', '###.', '#.#.', '#..#'),
    'S': ('.###', '#...', '.##.', '...#', '###.'),
    'T': ('####', '.##.', '.##.', '.##.', '.##.'),
    'U': ('#..#', '#..#', '#..#', '#..#', '.##.'),
    'V': ('#..#', '#..#', '#..#', '.##.', '.##.'),
    'W': ('#..#', '#..#', '####', '####', '#..#'),
    'X': ('#..#', '#..#', '.##.', '#..#', '#..#'),
    'Y': ('#..#', '#..#', '.##.', '.##.', '.##.'),
    'Z': ('####', '...#', '.##.', '#...', '####'),
    '0': ('.##.', '#..#', '#..#', '#..#', '.##.'),
    '1': ('.##.', '..#.', '..#.', '..#.', '.###'),
    '2': ('###.', '...#', '.##.', '#...', '####'),
    '3': ('###.', '...#', '.##.', '...#', '###.'),
    '4': ('#..#', '#..#', '####', '...#', '...#'),
    '5': ('####', '#...', '###.', '...#', '###.'),
    '6': ('.###', '#...', '###.', '#..#', '.##.'),
    '7': ('####', '...#', '..#.', '.#..', '.#..'),
    '8': ('.##.', '#..#', '.##.', '#..#', '.##.'),
    '9': ('.##.', '#..#', '.###', '...#', '###.'),
    '.': ('....', '....', '....', '....', '.##.'),
    '-': ('....', '....', '####', '....', '....'),
    ':': ('....', '.##.', '....', '.##.', '....'),
    '/': ('...#', '..#.', '.##.', '.#..', '#...'),
    '%': ('#..#', '..#.', '.##.', '.#..', '#..#'),
    '+': ('....', '.#..', '###.', '.#..', '....'),
    '~': ('....', '.#.#', '#.#.', '....', '....'),
    '!': ('.##.', '.##.', '.##.', '....', '.##.'),
    '?': ('###.', '...#', '.##.', '....', '.##.'),
    '#': ('.#.#', '####', '.#.#', '####', '.#.#'),
    '<': ('...#', '..#.', '.#..', '..#.', '...#'),
    '>': ('#...', '.#..', '..#.', '.#..', '#...'),
    '=': ('....', '####', '....', '####', '....'),
    ',': ('....', '....', '....', '.##.', '.#..'),
    '_': ('....', '....', '....', '....', '####'),
}

# 12x12 (or smaller) 1-bit line icons.
ICONS = {
    'logo': (
        '..###..',
        '..###..',
        '#######',
        '#######',
        '#######',
        '..###..',
        '..###..',
    ),
    'antenna': (
        '.....##.....',
        '.....##.....',
        '..#..##..#..',
        '.#.#.##.#.#.',
        '#...#..#...#',
        '#...#..#...#',
        '.#..#..#..#.',
        '..#.#..#.#..',
        '....#..#....',
        '.....##.....',
        '....####....',
        '............',
    ),
    'cloud': (
        '............',
        '.....####...',
        '...########.',
        '..##########',
        '.###########',
        '.###########',
        '.###########',
        '.###########',
        '..##########',
        '...######...',
        '............',
        '............',
    ),
    'users': (
        '............',
        '....##......',
        '...####.....',
        '...####.....',
        '....##......',
        '............',
        '..###..###..',
        '.#####.####.',
        '.#####.####.',
        '.#####.####.',
        '..###..###..',
        '............',
    ),
    'heart': (
        '............',
        '..##...##...',
        '.####.####..',
        '.#########..',
        '.#########..',
        '.#########..',
        '..#######...',
        '...#####....',
        '....###.....',
        '.....#......',
        '............',
        '............',
    ),
    'thermo': (
        '.....##.....',
        '....#..#....',
        '....#..#....',
        '....#..#....',
        '....#..#....',
        '....#..#....',
        '....#..#....',
        '...##..##...',
        '..###..###..',
        '..########..',
        '...######...',
        '............',
    ),
    'drop': (
        '............',
        '.....##.....',
        '.....##.....',
        '....####....',
        '...######...',
        '..########..',
        '..########..',
        '..########..',
        '..########..',
        '...######...',
        '....####....',
        '............',
    ),
    'gauge': (
        '............',
        '....####....',
        '..##....##..',
        '.#........#.',
        '.#........#.',
        '#....#.....#',
        '#.....#....#',
        '#...#..#...#',
        '.###.#..###.',
        '.....#......',
        '............',
        '............',
    ),
    'quality': (
        '............',
        '...######...',
        '..#......#..',
        '.#........#.',
        '.#........#.',
        '.#.......##.',
        '.#......##..',
        '.#..##.##...',
        '..#..###....',
        '...######...',
        '............',
        '............',
    ),
    'database': (
        '............',
        '...######...',
        '..#......#..',
        '..#......#..',
        '..########..',
        '..#......#..',
        '..#......#..',
        '..########..',
        '..#......#..',
        '..#......#..',
        '...######...',
        '............',
    ),
    'save': (
        '............',
        '.##########.',
        '.#........#.',
        '.#..####..#.',
        '.#..#..#..#.',
        '.#..####..#.',
        '.#........#.',
        '.#...##...#.',
        '.#...##...#.',
        '.##########.',
        '............',
        '............',
    ),
    'image': (
        '............',
        '.##########.',
        '.#........#.',
        '.#...#....#.',
        '.#..###...#.',
        '.#...#....#.',
        '.#......#.#.',
        '.#..#..###.#',
        '.#.###..#..#',
        '.##########.',
        '............',
        '............',
    ),
    'sync': (
        '............',
        '............',
        '........#...',
        '###########.',
        '........#...',
        '............',
        '...#........',
        '.###########',
        '...#........',
        '............',
        '............',
        '............',
    ),
    'copy': (
        '............',
        '.#####......',
        '.#...#......',
        '.#...#.####.',
        '.#...#.#..#.',
        '.#####.#..#.',
        '.......#..#.',
        '.......#..#.',
        '.......####.',
        '............',
        '............',
        '............',
    ),
    'check': (
        '............',
        '............',
        '..........#.',
        '.........##.',
        '#.......##..',
        '##.....##...',
        '.##...##....',
        '..##.##.....',
        '...###......',
        '....#.......',
        '............',
        '............',
    ),
    'signal': (
        '............',
        '............',
        '.........##.',
        '.........##.',
        '......##.##.',
        '......##.##.',
        '..##..##.##.',
        '..##..##.##.',
        '#.##..##.##.',
        '#.##..##.##.',
        '............',
        '............',
    ),
    'warning': (
        '............',
        '...######...',
        '..#......#..',
        '.#...#....#.',
        '.#...#....#.',
        '.#...#....#.',
        '.#...#....#.',
        '.#........#.',
        '.#...#....#.',
        '..#......#..',
        '...######...',
        '............',
    ),
    'clock': (
        '............',
        '...######...',
        '..#......#..',
        '.#....#...#.',
        '.#....#...#.',
        '.#....####.#',
        '.#........#.',
        '.#........#.',
        '..#......#..',
        '...######...',
        '............',
        '............',
    ),
    'chip': (
        '..##.##.##..',
        '..#.#.#.#.#.',
        '.##########.',
        '.#........#.',
        '.#..####..#.',
        '.#..#..#..#.',
        '.#..#..#..#.',
        '.#..####..#.',
        '.#........#.',
        '.##########.',
        '..#.#.#.#.#.',
        '..##.##.##..',
    ),
    'ram': (
        '............',
        '..#.#..#.#..',
        '.##########.',
        '.#........#.',
        '.#.#.##.#.#.',
        '.#........#.',
        '.#.#.##.#.#.',
        '.#........#.',
        '.#........#.',
        '.##########.',
        '..#.#..#.#..',
        '............',
    ),
    'server': (
        '............',
        '.##########.',
        '.#........#.',
        '.#.##.....#.',
        '.#........#.',
        '.##########.',
        '.#........#.',
        '.#.##.....#.',
        '.#........#.',
        '.##########.',
        '....#..#....',
        '............',
    ),
}


ICONS['antenna_pulse'] = (
    '#....##....#',
    '#....##....#',
    '..#..##..#..',
    '.#.#.##.#.#.',
    '#...#..#...#',
    '#...#..#...#',
    '.#..#..#..#.',
    '..#.#..#.#..',
    '....#..#....',
    '.....##.....',
    '....####....',
    '............',
)


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _safe_dict(value):
    return value if isinstance(value, dict) else {}


def _count(mapping, key, default=0):
    value = mapping.get(key, default) if isinstance(mapping, dict) else default
    if isinstance(value, bool) or not _is_number(value):
        return default
    return int(value)


def _compact_number(value):
    if not _is_number(value):
        return '--'
    number = float(value)
    if abs(number) >= 1_000_000:
        return f'{number / 1_000_000:.1f}M'
    if abs(number) >= 10000:
        return f'{number / 1000:.1f}K'
    if number.is_integer():
        return str(int(number))
    return f'{number:.1f}'


def _format_age(value):
    if not _is_number(value):
        return '--'
    if value < 60:
        return f'{value:.1f}S'
    if value < 3600:
        return f'{value / 60:.0f}M'
    return f'{value / 3600:.1f}H'


def _format_uptime(seconds):
    if not _is_number(seconds) or seconds < 0:
        return '--'
    total = int(seconds)
    days, rest = divmod(total, 86400)
    hours, rest = divmod(rest, 3600)
    minutes, secs = divmod(rest, 60)
    if days:
        return f'{days}D{hours:02d}H'
    return f'{hours:02d}:{minutes:02d}:{secs:02d}'


def _short_cloud_time(value):
    if not isinstance(value, str) or not value:
        return '--'
    try:
        moment = datetime.fromisoformat(value.replace('Z', '+00:00'))
        return moment.strftime('%H:%M UTC')
    except ValueError:
        return value[:12]


def _short_radio(status):
    text = str(status or 'UNKNOWN').strip().lower()
    if 'listening' in text:
        return 'LISTENING'
    if 'disconnect' in text:
        return 'RADIO DOWN'
    if 'connect' in text:
        return 'CONNECTING'
    if 'stop' in text:
        return 'STOPPED'
    return text.upper()


def _short_cloud(status):
    text = str(status or 'UNKNOWN').strip().lower()
    if 'connected' in text:
        return 'CLOUD ONLINE'
    if 'connecting' in text:
        return 'CONNECTING'
    if 'unavailable' in text:
        return 'CLOUD OFFLINE'
    return text.upper()


def _short_state(value):
    return {'receiving': 'LIVE', 'waiting': 'WAITING', 'stale': 'STALE',
            'stopped': 'STOPPED'}.get(str(value or '').lower(), str(value or 'WAITING').upper())


def _short_api(value):
    return {'disabled': 'OFF', 'listening': 'ON', 'ready': 'READY', 'stopped': 'STOP',
            'error': 'ERR'}.get(str(value or '').lower(), str(value or 'OFF').upper())


def _percent(value):
    if not _is_number(value):
        return '--'
    return f'{max(0.0, min(100.0, value)):.0f}%'


def _format_rate(bps):
    if not _is_number(bps):
        return '--'
    bps = max(0.0, float(bps))
    if bps >= 1_000_000:
        return f'{bps / 1_000_000:.1f}M/S'
    if bps >= 1000:
        return f'{bps / 1000:.0f}K/S'
    return f'{bps:.0f}B/S'


def _short_online(status):
    text = _short_cloud(status)
    return {'CLOUD ONLINE': 'ONLINE', 'CONNECTING': 'LINKING',
            'CLOUD OFFLINE': 'OFFLINE'}.get(text, text)


def _short_zigbee(status):
    text = _short_radio(status)
    return {'LISTENING': 'LISTEN', 'RADIO DOWN': 'DOWN',
            'CONNECTING': 'LINK', 'STOPPED': 'STOP'}.get(text, text)


def _short_live(value):
    return _short_state(value)


def _format_eth(system):
    system = _safe_dict(system)
    up = system.get('eth_up')
    speed = system.get('eth_speed_mbps')
    if up is False:
        return 'DOWN'
    if up is True:
        if _is_number(speed) and speed > 0:
            if speed >= 1000:
                value = speed / 1000
                return f'{value:.0f}G' if value == int(value) else f'{value:.1f}G'
            return f'{int(speed)}M'
        return 'UP'
    return '--'


def _resolve_now(value):
    return value if isinstance(value, datetime) else datetime.now().astimezone()


def _format_clock_time(now):
    hour = now.hour % 12 or 12
    suffix = 'AM' if now.hour < 12 else 'PM'
    return f'{hour:02d}:{now.minute:02d} {suffix}'


def _format_clock_date(now):
    return f'{WEEKDAYS[now.weekday()]} {now.day:02d} {MONTHS[now.month - 1]} {now.year}'


def _sanitize(value, tiny=False):
    font = FONT4 if tiny else FONT5
    replacements = {'\u00b7': '.', '\u2014': '-', '\u2013': '-', '\u00b0': '',
                    '\u00d7': 'X', '\n': ' ', '\r': ' ', '\t': ' '}
    result = []
    for character in str(value).upper():
        character = replacements.get(character, character)
        if character in font:
            result.append(character)
        elif not character.isspace():
            result.append('?')
    return ''.join(result).strip()


class Canvas:
    """1-bit 128x64 framebuffer in SSD1306 page/column order."""

    def __init__(self, width=WIDTH, height=HEIGHT):
        self.width = width
        self.height = height
        self.buffer = bytearray(width * (height // 8))

    def pixel(self, x, y, on=True):
        if not (0 <= x < self.width and 0 <= y < self.height):
            return
        index = x + (y // 8) * self.width
        mask = 1 << (y % 8)
        if on:
            self.buffer[index] |= mask
        else:
            self.buffer[index] &= ~mask & 0xFF

    def hline(self, x0, x1, y):
        for x in range(max(0, x0), min(self.width - 1, x1) + 1):
            self.pixel(x, y)

    def dotted_hline(self, x0, x1, y, step=3):
        for x in range(max(0, x0), min(self.width - 1, x1) + 1):
            if (x - x0) % step == 0:
                self.pixel(x, y)

    def dotted_vline(self, x, y0, y1, step=3):
        for y in range(max(0, y0), min(self.height - 1, y1) + 1):
            if (y - y0) % step == 0:
                self.pixel(x, y)

    def rect(self, x, y, width, height, on=True):
        for row in range(y, y + height):
            for column in range(x, x + width):
                self.pixel(column, row, on)

    def get(self, x, y):
        if not (0 <= x < self.width and 0 <= y < self.height):
            return False
        return bool(self.buffer[x + (y // 8) * self.width] & (1 << (y % 8)))

    def draw_bitmap(self, x, y, rows):
        for dy, row in enumerate(rows):
            for dx, mark in enumerate(row):
                if mark == '#':
                    self.pixel(x + dx, y + dy)

    @staticmethod
    def text_width(text, tiny=False):
        if not text:
            return 0
        advance = 5 if tiny else 6
        return len(text) * advance - 1

    @staticmethod
    def text_width_scaled(text, scale=1, tiny=False):
        text = _sanitize(text, tiny)
        if not text:
            return 0
        advance = (5 if tiny else 6) * scale
        return len(text) * advance - scale

    def fit_text(self, text, tiny, max_width):
        text = _sanitize(text, tiny)
        advance = 5 if tiny else 6
        max_chars = max(1, (max_width + 1) // advance)
        if len(text) > max_chars:
            if max_chars >= 3:
                text = text[:max_chars - 2].rstrip() + '..'
            else:
                text = text[:max_chars]
        return text

    def text(self, x, y, text, tiny=False, max_width=None):
        text = _sanitize(text, tiny)
        if max_width is not None:
            text = self.fit_text(text, tiny, max_width)
        font = FONT4 if tiny else FONT5
        glyph_width = 4 if tiny else 5
        advance = glyph_width + 1
        cursor = x
        for character in text:
            glyph = font.get(character, font.get('?', font[' ']))
            for row_index, row in enumerate(glyph):
                for column, cell in enumerate(row):
                    if cell == '#':
                        self.pixel(cursor + column, y + row_index)
            cursor += advance
        return cursor - x - 1 if text else 0

    def text_scaled(self, x, y, text, scale=2, tiny=False):
        text = _sanitize(text, tiny)
        font = FONT4 if tiny else FONT5
        glyph_width = 4 if tiny else 5
        advance = (glyph_width + 1) * scale
        cursor = x
        for character in text:
            glyph = font.get(character, font.get('?', font[' ']))
            for row_index, row in enumerate(glyph):
                for column, cell in enumerate(row):
                    if cell == '#':
                        for dy in range(scale):
                            for dx in range(scale):
                                self.pixel(cursor + column * scale + dx,
                                           y + row_index * scale + dy)
            cursor += advance
        return cursor - x - scale if text else 0

    def icon(self, x, y, name):
        self.draw_bitmap(x, y, ICONS.get(name, ()))

    def frame(self):
        return bytes(self.buffer)


def _header(canvas, page, indicator=None, tick=0, animate=False):
    """Fixed header chrome: brand mark, breathing activity dot and page dots."""
    canvas.icon(2, 1, 'logo')
    canvas.text(11, 2, 'AMAR', tiny=True)
    if animate and (tick // 5) % 2:
        canvas.pixel(33, 3)
        canvas.pixel(34, 4)
    else:
        canvas.rect(33, 3, 2, 2)
    canvas.hline(0, WIDTH - 1, HEADER_RULE_Y)
    position = float(page if indicator is None else indicator)
    nearest = int(round(position))
    for index in range(len(PAGE_NAMES)):
        if index != nearest:
            base = HEADER_DOTS_X + index * HEADER_DOTS_STEP
            canvas.rect(base + 1, 3, 2, 2)
    active_x = HEADER_DOTS_X + position * HEADER_DOTS_STEP
    canvas.rect(int(round(active_x)), 2, 3, 3)


def _tile(canvas, x, y, icon, label, value):
    canvas.icon(x + 4, y + 2, icon)
    canvas.text(x + 20, y, str(value), max_width=42)
    canvas.text(x + 20, y + 10, label, tiny=True, max_width=42)


def _hero_icon(canvas, x, y, page, icon, tick, animate, active):
    """Draw the 12x12 hero icon with subtle page-specific motion."""
    if animate and active and page in (1, 2) and (tick // 4) % 2:
        icon = 'antenna_pulse'
    canvas.icon(x, y, icon)
    if animate and active:
        if page == 3:
            dy = (7, 5, 3)[(tick // 4) % 3]
            canvas.rect(x + 5, y + dy, 2, 2, on=False)
        elif page == 5 and (tick // 5) % 2 == 0:
            canvas.rect(x + 5, y + 5, 2, 2)
        elif page == 6 and (tick // 5) % 2:
            canvas.rect(x + 3, y + 3, 2, 2, on=False)


def _body(canvas, page, headline, sub, tiles, icon, tick, animate, active):
    canvas.text(3, CONTENT_TOP, PAGE_TITLES[page], max_width=90)
    _hero_icon(canvas, 3, 21, page, icon, tick, animate, active)
    canvas.text(18, 20, headline, max_width=107)
    if sub:
        canvas.text(18, 29, sub, tiny=True, max_width=107)
    canvas.dotted_hline(2, 125, 37)
    positions = ((0, 40), (64, 40))
    for (x, y), (tile_icon, label, value) in zip(positions, tiles):
        _tile(canvas, x, y, tile_icon, label, value)
    canvas.dotted_vline(64, 39, 62)


def _home_data(snapshot, context):
    receiver = _safe_dict(snapshot.get('receiver'))
    cloud = _safe_dict(snapshot.get('cloud'))
    now = _resolve_now(_safe_dict(context).get('now'))
    live = _short_live(receiver.get('state'))
    online = _short_online(cloud.get('status'))
    return dict(
        time=_format_clock_time(now),
        date=_format_clock_date(now),
        live=live,
        online=online,
        zigbee=_short_zigbee(receiver.get('radio_status')),
        eth=_format_eth(_safe_dict(context).get('system')),
        live_ok=live == 'LIVE',
        online_ok=online == 'ONLINE',
        zigbee_ok=_short_zigbee(receiver.get('radio_status')) == 'LISTEN',
        eth_ok=_format_eth(_safe_dict(context).get('system')) not in ('DOWN', '--'),
    )


HOME_FLOW_LEFT = 20
INCOMING_FLOW_Y = 50
OUTGOING_FLOW_Y = 57
INCOMING_FLOW_WIDTH = 104
INCOMING_FLOW_SPACING = 26
OUTGOING_FLOW_WIDTH = 105
OUTGOING_FLOW_SPACING = 21
FLOW_SPEED = 1.5
# Solid comet with trailing dots: incoming packets move left toward the IN label.
INCOMING_FLOW = (
    '.###.....',
    '#####....',
    '#####.#.#',
    '#####....',
    '.###.....',
)
# Hollow ring: outgoing packets move right, away from the OUT label.
OUTGOING_FLOW = (
    '.###.',
    '#...#',
    '#...#',
    '#...#',
    '.###.',
)


def _flow_phase(tick, animate):
    return int(round(tick * FLOW_SPEED)) if animate else 0


def _flow_positions(width, spacing, count, phase, direction, offset=0):
    return [int((offset + index * spacing + direction * phase) % width)
            for index in range(count)]


def _draw_flow_sprite(canvas, left, width, y, x, sprite):
    for dy, row in enumerate(sprite):
        for dx, mark in enumerate(row):
            if mark == '#':
                target = left + x + dx
                if left <= target < left + width:
                    canvas.pixel(target, y + dy)


def _data_flow(canvas, tick, animate):
    """Two constant single-colour streams: solid incoming comets left, hollow outgoing rings right."""
    phase = _flow_phase(tick, animate)
    canvas.text(3, INCOMING_FLOW_Y, 'IN', tiny=True)
    canvas.text(3, OUTGOING_FLOW_Y, 'OUT', tiny=True)
    for x in _flow_positions(INCOMING_FLOW_WIDTH, INCOMING_FLOW_SPACING, 4,
                             phase, -1):
        _draw_flow_sprite(canvas, HOME_FLOW_LEFT, INCOMING_FLOW_WIDTH,
                          INCOMING_FLOW_Y, x, INCOMING_FLOW)
    for x in _flow_positions(OUTGOING_FLOW_WIDTH, OUTGOING_FLOW_SPACING, 5,
                             phase, 1, offset=7):
        _draw_flow_sprite(canvas, HOME_FLOW_LEFT, OUTGOING_FLOW_WIDTH,
                          OUTGOING_FLOW_Y, x, OUTGOING_FLOW)


def _home_canvas(snapshot, context, tick=0, animate=True):
    canvas = Canvas()
    data = _home_data(snapshot, context)
    canvas.text(3, 11, data['date'], tiny=True, max_width=74)
    live_width = canvas.text_width(data['live'], tiny=True)
    live_x = WIDTH - 3 - live_width
    canvas.text(live_x, 11, data['live'], tiny=True, max_width=40)
    if data['live_ok'] and (not animate or (tick // 4) % 2 == 0):
        canvas.rect(live_x - 5, 12, 2, 2)
    time_text = data['time']
    time_width = canvas.text_width_scaled(time_text, 2)
    canvas.text_scaled(max(1, (WIDTH - time_width) // 2), 18, time_text, scale=2)
    columns = (
        (3, 'CLOUD', data['online'], data['online_ok']),
        (45, 'ZIGBEE', data['zigbee'], data['zigbee_ok']),
        (88, 'ETH', data['eth'], data['eth_ok']),
    )
    for x, label, value, ok in columns:
        canvas.text(x, 35, label, tiny=True, max_width=38)
        if ok and (not animate or (tick // 5) % 2 == 0):
            canvas.rect(x, 42, 2, 2)
        canvas.text(x + 4, 41, value, tiny=True, max_width=34)
    _data_flow(canvas, tick, animate)
    return canvas


def _device_page(system):
    system = _safe_dict(system)
    cpu = system.get('cpu_percent')
    ram = system.get('ram_percent')
    board = system.get('board_c')
    rx = system.get('net_rx_bps')
    tx = system.get('net_tx_bps')
    headline = f'CPU {_percent(cpu)}'
    if _is_number(rx) or _is_number(tx):
        total = (max(0.0, rx) if _is_number(rx) else 0.0) + (max(0.0, tx) if _is_number(tx) else 0.0)
        sub = f'NET {_format_rate(total)}'
    else:
        sub = 'NET --'
    tiles = [
        ('ram', 'RAM', _percent(ram)),
        ('thermo', 'BOARD', f'{board:.0f}C' if _is_number(board) else '--'),
    ]
    active = any(_is_number(value) for value in (cpu, ram, board, rx, tx))
    return 'chip', headline, sub, tiles, active


def _page_content(page, snapshot, context):
    snapshot = _safe_dict(snapshot)
    context = _safe_dict(context)
    receiver = _safe_dict(snapshot.get('receiver'))
    cloud = _safe_dict(snapshot.get('cloud'))
    queue = _safe_dict(cloud.get('queue'))
    gateway_api = _safe_dict(snapshot.get('gateway_api'))
    system = _safe_dict(context.get('system'))

    if page == 0:
        home = _home_data(snapshot, context)
        tiles = [
            ('antenna', 'ZIGBEE', home['zigbee']),
            ('clock', 'ETH', home['eth']),
        ]
        return 'clock', home['time'], home['date'], tiles, home['live_ok']
    if page == 1:
        status = _short_radio(receiver.get('radio_status'))
        state = _short_state(receiver.get('state'))
        age = receiver.get('capture_age_seconds')
        sub = state + (f' / {_format_age(age)} AGO' if _is_number(age) else '')
        tiles = [
            ('server', 'DEVICES', _compact_number(cloud.get('device_count'))),
            ('users', 'PATIENTS', _compact_number(cloud.get('patient_count'))),
        ]
        return 'antenna', status, sub, tiles, status == 'LISTENING'
    if page == 2:
        status = _short_radio(receiver.get('radio_status'))
        messages = _count(receiver, 'completed_messages')
        lost = _count(receiver, 'expired_assemblies') + _count(receiver, 'incomplete_assemblies')
        sub = f'{messages} MSG / {lost} LOST'
        tiles = [
            ('signal', 'FRAMES', _compact_number(receiver.get('frames_received'))),
            ('warning', 'INVALID', _compact_number(receiver.get('invalid_frames'))),
        ]
        return 'antenna', status, sub, tiles, status == 'LISTENING'
    if page == 3:
        status = _short_cloud(cloud.get('status'))
        active = status == 'CLOUD ONLINE'
        last_error = cloud.get('last_error')
        rejected = _count(queue, 'rejected')
        unsaved = _count(cloud, 'unsaved_count')
        if last_error:
            sub = f'ERR {last_error}'
        elif rejected or unsaved:
            sub = f'{rejected} REJ / {unsaved} UNSAVED'
        elif cloud.get('last_uploaded_at'):
            sub = f'LAST UP {_short_cloud_time(cloud.get("last_uploaded_at"))}'
        else:
            sub = 'NO UPLOAD YET'
        uploaded = queue.get('uploaded', cloud.get('uploaded_count', 0))
        tiles = [
            ('database', 'PENDING', _compact_number(queue.get('pending', 0))),
            ('check', 'UPLOADED', _compact_number(uploaded)),
        ]
        return 'cloud', status, sub, tiles, active
    if page == 4:
        patients = _compact_number(cloud.get('patient_count'))
        headline = f'{patients} PATIENT' + ('' if patients == '1' else 'S')
        sub = f'DIR SEQ {_count(cloud, "directory_seq")} / CONF {_count(cloud, "conflicts")}'
        tiles = [
            ('sync', 'PENDING', _compact_number(cloud.get('pending_patients'))),
            ('image', 'IMAGES', _compact_number(cloud.get('pending_images'))),
        ]
        return 'users', headline, sub, tiles, True
    if page == 5:
        return _device_page(system)
    host = str(context.get('hostname') or socket.gethostname() or 'GATEWAY')
    port = context.get('http_port', 8080)
    hint = {'TOUCH': 'TAP NEXT', 'BUTTON': 'KEY NEXT'}.get(context.get('hint'), 'NO INPUT')
    sub = f'LAN :{port} / {hint}'
    tiles = [
        ('clock', 'UPTIME', _format_uptime(context.get('uptime_seconds'))),
        ('chip', 'API', _short_api(gateway_api.get('state'))),
    ]
    return 'server', host, sub, tiles, True


def _content_canvas(page, snapshot, context, tick=0, animate=True):
    if page == 0:
        return _home_canvas(snapshot, context, tick, animate)
    canvas = Canvas()
    icon, headline, sub, tiles, active = _page_content(page, snapshot, context)
    _body(canvas, page, headline, sub, tiles, icon, tick, animate, active)
    return canvas


def render_page(index, snapshot, context=None, tick=0, animate=True):
    """Render one 128x64 page to the 1024-byte SSD1306 framebuffer."""
    page = int(index) % len(PAGE_NAMES)
    snapshot = _safe_dict(snapshot)
    context = _safe_dict(context)
    canvas = Canvas()
    _header(canvas, page, page, tick=tick, animate=animate)
    content = _content_canvas(page, snapshot, context, tick, animate)
    for y in range(CONTENT_TOP, HEIGHT):
        for x in range(WIDTH):
            if content.get(x, y):
                canvas.pixel(x, y)
    return canvas.frame()


def render_transition(from_index, to_index, progress, snapshot, context=None,
                      tick=0, animate=True):
    """Render an eased horizontal slide between two adjacent pages."""
    from_page = int(from_index) % len(PAGE_NAMES)
    to_page = int(to_index) % len(PAGE_NAMES)
    p = max(0.0, min(1.0, float(progress)))
    if from_page == to_page or p >= 1.0:
        return render_page(to_page, snapshot, context, tick=tick, animate=animate)
    if p <= 0.0:
        return render_page(from_page, snapshot, context, tick=tick, animate=animate)
    direction = 1 if to_page == (from_page + 1) % len(PAGE_NAMES) else -1
    eased = 1.0 - (1.0 - p) ** 3
    incoming_dx = int(round(direction * (1.0 - eased) * WIDTH))
    outgoing_dx = incoming_dx - direction * WIDTH
    snapshot = _safe_dict(snapshot)
    context = _safe_dict(context)
    incoming = _content_canvas(to_page, snapshot, context, tick, animate)
    outgoing = _content_canvas(from_page, snapshot, context, tick, animate)

    canvas = Canvas()
    if abs(to_page - from_page) == 1:
        position = from_page + (to_page - from_page) * eased
    elif (from_page, to_page) == (len(PAGE_NAMES) - 1, 0):
        position = -1 + eased
    else:
        position = len(PAGE_NAMES) - eased
    _header(canvas, to_page, position, tick=tick, animate=animate)
    for y in range(CONTENT_TOP, HEIGHT):
        for x in range(WIDTH):
            source_x = x - outgoing_dx
            if 0 <= source_x < WIDTH and outgoing.get(source_x, y):
                canvas.pixel(x, y)
                continue
            source_x = x - incoming_dx
            if 0 <= source_x < WIDTH and incoming.get(source_x, y):
                canvas.pixel(x, y)
    return canvas.frame()


class SystemStats:
    """Read gateway device health from Linux thermal/procfs/sysfs safely.

    Missing or unreadable files yield None fields so the display keeps running
    on non-Linux hosts or when a kernel interface is unavailable.
    """

    def __init__(self, root='/', interface=None, clock=time.monotonic):
        self.root = Path(root)
        self.interface = interface
        self.clock = clock
        self._cpu_previous = None
        self._network_previous = None

    def _read(self, relative):
        try:
            return (self.root / relative).read_text(encoding='utf-8')
        except (OSError, ValueError):
            return None

    def _number(self, relative):
        text = self._read(relative)
        if text is None:
            return None
        try:
            value = float(text.strip())
        except ValueError:
            return None
        return value if math.isfinite(value) else None

    def _thermal_c(self):
        value = self._number('sys/class/thermal/thermal_zone0/temp')
        if value is None:
            return None
        value /= 1000.0
        return value if -50 <= value <= 200 else None

    def _cpu_percent(self):
        text = self._read('proc/stat')
        if not text:
            return None
        fields = text.splitlines()[0].split()
        if len(fields) < 5 or fields[0] != 'cpu':
            return None
        try:
            values = [int(item) for item in fields[1:9]]
        except ValueError:
            return None
        total = sum(values)
        idle = values[3] + (values[4] if len(values) > 4 else 0)
        if total <= 0:
            return None
        previous = self._cpu_previous
        self._cpu_previous = (total, idle)
        if previous is None:
            busy = max(0, total - idle)
            return max(0.0, min(100.0, busy * 100.0 / total))
        delta_total = total - previous[0]
        delta_idle = idle - previous[1]
        if delta_total <= 0:
            return None
        return max(0.0, min(100.0, (delta_total - delta_idle) * 100.0 / delta_total))

    def _memory(self):
        text = self._read('proc/meminfo')
        if not text:
            return {}
        values = {}
        for line in text.splitlines():
            if ':' not in line:
                continue
            key, rest = line.split(':', 1)
            parts = rest.strip().split()
            if not parts:
                continue
            try:
                values[key] = float(parts[0])
            except ValueError:
                continue
        total = values.get('MemTotal')
        if not _is_number(total) or total <= 0:
            return {}
        available = values.get('MemAvailable')
        if available is None and 'MemFree' in values:
            available = (values.get('MemFree', 0.0) + values.get('Buffers', 0.0)
                         + values.get('Cached', 0.0))
        if not _is_number(available):
            return {}
        available = max(0.0, min(total, available))
        used = total - available
        return dict(ram_percent=used * 100.0 / total,
                    ram_used_mb=used / 1024.0,
                    ram_total_mb=total / 1024.0)

    def _interface_name(self):
        if self.interface:
            return self.interface
        root = self.root / 'sys/class/net'
        try:
            names = sorted(path.name for path in root.iterdir() if path.name != 'lo')
        except OSError:
            return None
        if not names:
            return None
        return 'eth0' if 'eth0' in names else names[0]

    def _network(self):
        name = self._interface_name()
        if not name:
            return {}
        base = f'sys/class/net/{name}'
        rx = self._number(f'{base}/statistics/rx_bytes')
        tx = self._number(f'{base}/statistics/tx_bytes')
        speed = self._number(f'{base}/speed')
        state = self._read(f'{base}/operstate')
        result = dict(interface=name,
                      eth_up=None if state is None else state.strip().lower() == 'up',
                      eth_speed_mbps=int(speed) if _is_number(speed) and speed > 0 else None,
                      net_rx_bps=None, net_tx_bps=None)
        if rx is not None and tx is not None:
            now = self.clock()
            previous = self._network_previous
            if previous and previous[0] == name and now > previous[1]:
                elapsed = now - previous[1]
                result['net_rx_bps'] = max(0.0, (rx - previous[2]) / elapsed)
                result['net_tx_bps'] = max(0.0, (tx - previous[3]) / elapsed)
            self._network_previous = (name, now, rx, tx)
        return result

    def sample(self):
        result = dict(board_c=None, cpu_percent=None, ram_percent=None,
                      ram_used_mb=None, ram_total_mb=None, net_rx_bps=None,
                      net_tx_bps=None, eth_speed_mbps=None, eth_up=None,
                      interface=None)
        try:
            result['board_c'] = self._thermal_c()
        except Exception:
            pass
        try:
            result['cpu_percent'] = self._cpu_percent()
        except Exception:
            pass
        try:
            memory = self._memory()
            for key in ('ram_percent', 'ram_used_mb', 'ram_total_mb'):
                result[key] = memory.get(key)
        except Exception:
            pass
        try:
            result.update(self._network())
        except Exception:
            pass
        return result


def normalize_config(raw):
    config = dict(DEFAULTS)
    config['inputs'] = [dict(item) for item in DEFAULTS['inputs']]
    if raw is None:
        config['enabled'] = False
        return config
    if not isinstance(raw, dict):
        raise ValueError('display configuration must be an object')
    for key, value in raw.items():
        config[key] = value
    if not isinstance(config['enabled'], bool):
        raise ValueError('display.enabled must be true or false')
    if not isinstance(config.get('animation', True), bool):
        raise ValueError('display.animation must be true or false')
    for key, low, high in (('i2c_bus', 0, 20), ('contrast', 0, 255), ('gpio_chip', 0, 16)):
        value = config[key]
        if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
            raise ValueError(f'display.{key} is invalid')
    address = config['i2c_address']
    if isinstance(address, str):
        try:
            address = int(address, 0)
        except ValueError:
            raise ValueError('display.i2c_address is invalid') from None
        config['i2c_address'] = address
    if isinstance(address, bool) or not isinstance(address, int) or not 0x08 <= address <= 0x77:
        raise ValueError('display.i2c_address must be 0x08..0x77')
    for key, low, high in (('refresh_seconds', 0.2, 60.0), ('debounce_seconds', 0.01, 2.0)):
        value = config[key]
        if isinstance(value, bool) or not _is_number(value) or not low <= value <= high:
            raise ValueError(f'display.{key} is invalid')
    inputs = config['inputs']
    if not isinstance(inputs, list) or len(inputs) > 4:
        raise ValueError('display.inputs must be a list of up to four inputs')
    normalized = []
    used = set()
    for item in inputs:
        if not isinstance(item, dict):
            raise ValueError('display.inputs entries must be objects')
        gpio = item.get('gpio')
        if isinstance(gpio, bool) or not isinstance(gpio, int) or not 0 <= gpio <= 27:
            raise ValueError('display input gpio must be 0..27')
        if gpio in RESERVED_INPUT_GPIOS:
            raise ValueError(f'display input gpio {gpio} is reserved on the Module 0 header')
        if gpio in used:
            raise ValueError('display inputs must use different GPIOs')
        used.add(gpio)
        active_high = item.get('active_high', True)
        if not isinstance(active_high, bool):
            raise ValueError('display input active_high must be true or false')
        pull = item.get('pull', 'down' if active_high else 'up')
        if pull not in ('up', 'down', 'none'):
            raise ValueError('display input pull must be up, down or none')
        action = item.get('action', 'next')
        if action not in ('next', 'previous'):
            raise ValueError('display input action must be next or previous')
        normalized.append(dict(gpio=gpio, active_high=active_high, pull=pull, action=action))
    config['inputs'] = normalized
    return config


class InputTracker:
    """Debounces active levels and reports one action per press edge."""

    def __init__(self, actions, debounce_seconds=0.05):
        self.actions = tuple(actions)
        self.debounce = debounce_seconds
        self.raw = [False] * len(self.actions)
        self.stable = [False] * len(self.actions)
        self.changed = [0.0] * len(self.actions)

    def poll(self, levels, now):
        events = []
        for index, action in enumerate(self.actions):
            level = bool(levels[index]) if index < len(levels) else False
            if level != self.raw[index]:
                self.raw[index] = level
                self.changed[index] = now
            if self.raw[index] != self.stable[index] and now - self.changed[index] >= self.debounce:
                self.stable[index] = self.raw[index]
                if self.stable[index]:
                    events.append(action)
        return events


class GpioInputs:
    """Reads active levels for configured TTP223 sensors or push buttons."""

    def __init__(self, module, chip, inputs):
        self.module = module
        self.pins = []
        self.chip = None
        handle = module.gpiochip_open(chip)
        try:
            for item in inputs:
                flag_name = {'up': 'SET_PULL_UP', 'down': 'SET_PULL_DOWN', 'none': None}[item['pull']]
                flags = getattr(module, flag_name, 0) if flag_name else 0
                module.gpio_claim_input(handle, item['gpio'], flags)
                self.pins.append((item['gpio'], bool(item['active_high'])))
            self.chip = handle
        except Exception:
            try:
                module.gpiochip_close(handle)
            except Exception:
                pass
            raise

    def read(self):
        pressed = []
        for gpio, active_high in self.pins:
            level = bool(self.module.gpio_read(self.chip, gpio))
            pressed.append(level if active_high else not level)
        return pressed

    def close(self):
        if self.chip is not None:
            try:
                self.module.gpiochip_close(self.chip)
            except Exception:
                pass
            self.chip = None


def make_lgpio_inputs(inputs, chip=0):
    import lgpio
    return GpioInputs(lgpio, chip, inputs)


class Ssd1306Display:
    """Minimal 128x64 I2C SSD1306 driver with partial region updates."""

    def __init__(self, bus_number=1, address=0x3C, contrast=0xCF, bus=None):
        self.address = address
        if bus is None:
            import smbus2
            bus = smbus2.SMBus(bus_number)
        self.bus = bus
        self._initialize(contrast)

    def _command(self, *values):
        self.bus.write_i2c_block_data(self.address, 0x00, list(values))

    def _initialize(self, contrast):
        for command in (
            (0xAE,), (0xD5, 0x80), (0xA8, 0x3F), (0xD3, 0x00), (0x40,),
            (0x8D, 0x14), (0x20, 0x00), (0xA1,), (0xC8,), (0xDA, 0x12),
            (0x81, int(contrast) & 0xFF), (0xD9, 0xF1), (0xDB, 0x40),
            (0xA4,), (0xA6,), (0x2E,), (0xAF,),
        ):
            self._command(*command)
        self.show(bytes(FRAME_BYTES))

    def _send_row(self, frame, x0, x1, page, chunk=16):
        start = page * WIDTH + x0
        row = frame[start:page * WIDTH + x1 + 1]
        for offset in range(0, len(row), chunk):
            self.bus.write_i2c_block_data(self.address, 0x40,
                                          list(row[offset:offset + chunk]))

    def _write_region(self, frame, x0, x1, page0, page1):
        self._command(0x21, x0, x1)
        self._command(0x22, page0, page1)
        for page in range(page0, page1 + 1):
            self._send_row(frame, x0, x1, page)

    def show(self, frame):
        if len(frame) != FRAME_BYTES:
            raise ValueError('SSD1306 frame must be 1024 bytes')
        frame = bytes(frame)
        self._write_region(frame, 0, WIDTH - 1, 0, HEIGHT // 8 - 1)

    def update(self, frame, previous=None):
        """Send only changed columns per page; fall back to a full frame."""
        if len(frame) != FRAME_BYTES:
            raise ValueError('SSD1306 frame must be 1024 bytes')
        frame = bytes(frame)
        if previous is None or len(previous) != FRAME_BYTES:
            self.show(frame)
            return False
        previous = bytes(previous)
        if frame == previous:
            return False
        regions = []
        changed = 0
        for page in range(HEIGHT // 8):
            start = page * WIDTH
            current_row = frame[start:start + WIDTH]
            old_row = previous[start:start + WIDTH]
            if current_row == old_row:
                continue
            first = next(i for i in range(WIDTH) if current_row[i] != old_row[i])
            last = WIDTH - 1 - next(i for i in range(WIDTH)
                                    if current_row[WIDTH - 1 - i] != old_row[WIDTH - 1 - i])
            regions.append((first, last, page, page))
            changed += last - first + 1
        if changed > FRAME_BYTES * 0.35:
            self.show(frame)
            return True
        for region in regions:
            self._write_region(frame, *region)
        return True

    def close(self):
        try:
            self._command(0xAE)
        except Exception:
            pass
        try:
            self.bus.close()
        except Exception:
            pass


class GatewayDisplay:
    """Optional independent status-display worker for the Module 0 gateway."""

    POLL_SECONDS = 0.02
    RETRY_SECONDS = 10.0
    ERROR_RETRY_SECONDS = 2.0
    FRAME_SECONDS = 0.09
    TRANSITION_SECONDS = 0.45

    def __init__(self, receiver, raw_config=None, *, display_factory=None,
                 inputs_factory=None, started=None, system_stats=None):
        self.receiver = receiver
        self.config = normalize_config(raw_config)
        self.display_factory = display_factory or self._make_display
        self.inputs_factory = inputs_factory or make_lgpio_inputs
        self.system_stats = system_stats or SystemStats()
        self.system = None
        self.stop_event = threading.Event()
        self.thread = None
        self.page = 0
        self.tick = 0
        self.transition_from = None
        self.transition_progress = 1.0
        self._transition_started = 0.0
        self.started = time.monotonic() if started is None else started
        self.hostname = socket.gethostname() or 'GATEWAY'
        self.log = logging.getLogger(__name__)

    def _make_display(self, config):
        return Ssd1306Display(config['i2c_bus'], config['i2c_address'], config['contrast'])

    @property
    def enabled(self):
        return bool(self.config.get('enabled'))

    def _refresh_system(self):
        try:
            self.system = self.system_stats.sample()
        except Exception:
            self.system = {}
        return self.system

    def context(self):
        receiver_config = _safe_dict(getattr(self.receiver, 'config', None))
        port = receiver_config.get('http_port', 8080)
        inputs = self.config.get('inputs') or []
        if not inputs:
            hint = 'NO INPUT'
        elif any(item['active_high'] for item in inputs):
            hint = 'TOUCH'
        else:
            hint = 'BUTTON'
        if self.system is None:
            self._refresh_system()
        return dict(hostname=self.hostname, http_port=port, hint=hint,
                    uptime_seconds=max(0.0, time.monotonic() - self.started),
                    now=datetime.now().astimezone(),
                    system=dict(self.system or {}))

    def render(self, snapshot=None):
        if snapshot is None:
            snapshot = self.receiver.snapshot()
        return render_page(self.page, snapshot, self.context(), tick=self.tick,
                           animate=self.config['animation'])

    def start(self):
        if not self.enabled:
            return False
        if self.thread is not None and self.thread.is_alive():
            return True
        self.stop_event.clear()
        self.thread = threading.Thread(target=self.run, name='gateway-display', daemon=True)
        self.thread.start()
        return True

    def stop(self):
        self.stop_event.set()
        thread = self.thread
        self.thread = None
        if thread is not None and thread is not threading.current_thread():
            thread.join(3)

    def _close_hardware(self, display, inputs):
        for item in (inputs, display):
            if item is not None:
                try:
                    item.close()
                except Exception:
                    pass

    def _change_page(self, action, now):
        step = 1 if action == 'next' else -1
        previous_page = self.page
        new_page = (previous_page + step) % len(PAGE_NAMES)
        if self.config['animation'] and new_page != previous_page:
            self.transition_from = previous_page
            self._transition_started = now
            self.transition_progress = 0.0
        else:
            self.transition_from = None
            self.transition_progress = 1.0
        self.page = new_page

    def run(self):
        display = None
        inputs = None
        tracker = InputTracker([item['action'] for item in self.config['inputs']],
                               self.config['debounce_seconds'])
        last_snapshot = None
        previous_frame = None
        next_snapshot = 0.0
        next_render = 0.0
        next_attempt = 0.0
        warned = False
        animate = self.config['animation']
        receiver_stop = getattr(self.receiver, 'stop', None)
        try:
            while not self.stop_event.is_set() and not (receiver_stop is not None and receiver_stop.is_set()):
                now = time.monotonic()
                if display is None:
                    if now < next_attempt:
                        self.stop_event.wait(min(0.25, next_attempt - now))
                        continue
                    try:
                        display = self.display_factory(self.config)
                        inputs = (self.inputs_factory(self.config['inputs'], self.config['gpio_chip'])
                                  if self.config['inputs'] else None)
                        tracker = InputTracker([item['action'] for item in self.config['inputs']],
                                               self.config['debounce_seconds'])
                        warned = False
                        next_snapshot = 0.0
                        next_render = 0.0
                        last_snapshot = None
                        previous_frame = None
                        self.system = None
                        self._refresh_system()
                        self.transition_from = None
                        self.transition_progress = 1.0
                        self.log.info('Gateway display active on I2C bus %s address 0x%02X',
                                      self.config['i2c_bus'], self.config['i2c_address'])
                    except Exception as exc:
                        self._close_hardware(display, inputs)
                        display = inputs = None
                        next_attempt = now + self.RETRY_SECONDS
                        if not warned:
                            self.log.warning('Gateway display unavailable (%s: %s); radio/cloud continue',
                                             type(exc).__name__, exc)
                            warned = True
                        continue
                try:
                    triggered = False
                    if inputs is not None:
                        for action in tracker.poll(inputs.read(), now):
                            self._change_page(action, now)
                            triggered = True
                    if not triggered and last_snapshot is not None and now < next_render:
                        self.stop_event.wait(min(self.POLL_SECONDS, max(0.0, next_render - now)))
                        continue
                    if last_snapshot is None or now >= next_snapshot:
                        last_snapshot = self.receiver.snapshot()
                        self._refresh_system()
                        next_snapshot = now + self.config['refresh_seconds']
                    context = self.context()
                    tick = self.tick
                    if self.transition_from is not None:
                        elapsed = now - self._transition_started
                        progress = min(1.0, elapsed / max(0.001, self.TRANSITION_SECONDS))
                        if progress >= 1.0:
                            self.transition_from = None
                            self.transition_progress = 1.0
                            frame = render_page(self.page, last_snapshot, context,
                                                tick=tick, animate=animate)
                        else:
                            self.transition_progress = progress
                            frame = render_transition(self.transition_from, self.page, progress,
                                                      last_snapshot, context, tick=tick,
                                                      animate=animate)
                        next_render = now + self.FRAME_SECONDS
                    else:
                        frame = render_page(self.page, last_snapshot, context,
                                            tick=tick, animate=animate)
                        interval = self.FRAME_SECONDS if animate else self.config['refresh_seconds']
                        next_render = now + interval
                    self.tick += 1
                    if frame != previous_frame:
                        if hasattr(display, 'update'):
                            display.update(frame, previous_frame)
                        else:
                            display.show(frame)
                        previous_frame = frame
                except Exception as exc:
                    self.log.warning('Gateway display worker error (%s: %s); retrying',
                                     type(exc).__name__, exc)
                    self._close_hardware(display, inputs)
                    display = inputs = None
                    last_snapshot = None
                    previous_frame = None
                    self.transition_from = None
                    self.transition_progress = 1.0
                    next_attempt = time.monotonic() + self.ERROR_RETRY_SECONDS
                    continue
                self.stop_event.wait(self.POLL_SECONDS)
        finally:
            self._close_hardware(display, inputs)
