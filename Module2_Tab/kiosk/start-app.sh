#!/bin/sh
umask 077
export GDK_BACKEND=wayland
export PYTHONDONTWRITEBYTECODE=1
# With no EDID, wlroots can prefer 1024x768 even when KMS offers the tab mode.
/usr/bin/wlr-randr --output HDMI-A-1 --on --mode 1024x600 --transform 180 || :
while true
do
    /usr/bin/python3 /home/pi/Desktop/Immortals_Tab/app.py
    sleep 2
done
