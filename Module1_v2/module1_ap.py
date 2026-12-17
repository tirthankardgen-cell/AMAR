#!/usr/bin/python3
"""Keep a private 2.4 GHz tab AP alongside the Pi's development station."""
import os
from pathlib import Path
import re
import signal
import subprocess
import time

AP = 'imm-ap0'
STATE = Path('/run/amar-module1-ap')
ETC = Path('/etc/amar-module1')


def command(*args, check=True):
    try:
        return subprocess.run(args, text=True, capture_output=True, timeout=8, check=check).stdout
    except subprocess.TimeoutExpired:
        if check:
            raise
        return ''


def frequency(default):
    link = command('iw', 'dev', 'wlan0', 'link', check=False)
    match = re.search(r'freq:\s*(\d+)', link)
    if match:
        freq = int(match[1])
        if not 2412 <= freq <= 2472:
            raise RuntimeError('Pi Zero 2 W requires the development hotspot on 2.4 GHz')
        return freq
    # When the hotspot returns on a different channel, release the old AP
    # channel so the single-radio station can associate again.
    target = (ETC/'development-ssid').read_text().rstrip('\n')
    rows = command('nmcli','-t','--escape','no','-f','FREQ,SSID','device','wifi','list',
                   'ifname','wlan0','--rescan','auto',check=False)
    for row in rows.splitlines():
        freq, _, ssid = row.partition(':')
        if ssid == target and freq.split() and freq.split()[0].isdigit():
            candidate = int(freq.split()[0])
            if 2412 <= candidate <= 2472:
                return candidate
    return default


def stop_process(proc):
    if proc and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=4)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


def main():
    os.umask(0o077)
    STATE.mkdir(mode=0o700, exist_ok=True)
    psk = (ETC/'ap.psk').read_text().strip()
    if not re.fullmatch('[0-9a-f]{32}', psk):
        raise ValueError('Invalid provisioned AP key')
    if not Path('/sys/class/net/'+AP).exists():
        command('iw','dev','wlan0','interface','add',AP,'type','__ap')
    command('ip','address','replace','10.73.1.1/24','dev',AP)
    command('ip','link','set',AP,'up')
    # The AP shares one radio with the development station. With interface
    # power save left on, the radio sleeps between beacons and associated
    # tabs/scale stations drop off at random after a few minutes.
    command('iw','dev',AP,'set','power_save','off')
    Path('/proc/sys/net/ipv4/conf/'+AP+'/forwarding').write_text('0\n')
    freq = frequency(2412)
    while True:
        config = STATE/'wpa.conf'
        config.write_text('country=IN\np2p_disabled=1\nnetwork={\n  mode=2\n  ssid="Immortals-Module1"\n'
                          f'  frequency={freq}\n  proto=RSN\n  key_mgmt=WPA-PSK\n  pairwise=CCMP\n'
                          f'  group=CCMP\n  psk="{psk}"\n  ap_max_inactivity=3600\n}}\n')
        ap = subprocess.Popen(['wpa_supplicant','-D','nl80211','-i',AP,'-c',str(config)])
        dhcp = None
        try:
            dhcp = subprocess.Popen(['dnsmasq','--keep-in-foreground','--conf-file=','--port=0','--bind-interfaces',
                       '--interface='+AP,'--except-interface=lo','--dhcp-range=10.73.1.10,10.73.1.30,255.255.255.0,12h',
                       '--dhcp-option=3','--dhcp-option=6','--dhcp-lease-max=21',
                       # Keep the tab's documented address stable across restarts.
                       '--dhcp-host=88:a2:9e:d1:47:f8,10.73.1.25,module2',
                       '--dhcp-leasefile='+str(STATE/'leases'),'--pid-file='])
            while ap.poll() is None and dhcp.poll() is None:
                time.sleep(6)
                wanted = frequency(freq)
                if wanted != freq:
                    freq = wanted
                    break
            else:
                raise RuntimeError('AP or DHCP process exited')
        finally:
            for proc in (ap, dhcp):
                stop_process(proc)


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: exit(0))
    main()

