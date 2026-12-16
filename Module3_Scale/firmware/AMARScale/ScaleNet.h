// Wi-Fi transport for the Module 3 station.
//
// The station joins the Module 1 access point and mirrors the same text
// telemetry it prints on the serial console. Commands arrive as lines on the
// same socket and are answered with the JSON document used by the BLE result
// characteristic, so Module 1 needs one station protocol, not two.
#pragma once

#include <Arduino.h>

// Load the saved access point and start the link. Safe to call again after the
// credentials change.
void startNet();

// Keep Wi-Fi and the TCP link alive. Never blocks for longer than the connect
// timeout and returns immediately when nothing is configured.
void netLoop();

// Save new credentials and reconnect. The password must be at least eight
// characters, as WPA2 requires.
bool netSetWifi(const char *ssid, const char *psk);

// Set the address used when DHCP does not answer within the grace period. It
// must be inside Module 1's access-point subnet.
bool netSetIp(const char *address);

// Mirror telemetry to Module 1 when the link is up.
void netMirror(const char *text);

// Read complete command lines from Module 1 and hand each one to `handle`.
void netPoll(void (*handle)(const char *command));

// One-line description for the INFO/WIFI serial commands.
void netDescribe(char *out, size_t size);

// List nearby access points on the serial console (diagnostic command).
void netScan(void);
