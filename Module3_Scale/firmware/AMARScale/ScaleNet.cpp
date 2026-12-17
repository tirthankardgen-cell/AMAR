#include "ScaleNet.h"

#include <Preferences.h>
#include <WiFi.h>

namespace {

constexpr char kNamespace[] = "imm-scale";
constexpr char kSsidKey[] = "wifi-ssid";
constexpr char kPskKey[] = "wifi-psk";
constexpr char kHostKey[] = "net-host";
constexpr char kPortKey[] = "net-port";
constexpr char kIpKey[] = "net-ip";
constexpr char kDefaultHost[] = "10.73.1.1";
// Outside dnsmasq's 10.73.1.10-30 pool, so a fallback address cannot collide
// with a DHCP client. The AP always serves 10.73.1.1/24.
constexpr char kFallbackIp[] = "10.73.1.31";
constexpr char kGateway[] = "10.73.1.1";
constexpr char kSubnet[] = "255.255.255.0";
constexpr uint16_t kDefaultPort = 8890;

// Wi-Fi and TCP retries are bounded so a missing access point never stalls the
// sampling loop; `client.connect` is given a 1.5 s ceiling.
constexpr uint32_t kRetryMs = 4000;
constexpr uint32_t kRejoinMs = 20000;
// DHCP normally completes within a few seconds. If it has not, switch to the
// stored address so a lease problem or a clock jump cannot keep the station
// offline; the AP's subnet is fixed.
constexpr uint32_t kDhcpGraceMs = 15000;
constexpr int kConnectTimeoutMs = 1500;
constexpr size_t kCommandLength = 96;

Preferences preferences;
WiFiClient client;
char ssid[33] = "";
char psk[65] = "";
char host[33] = "";
char staticIp[16] = "";
uint16_t port = kDefaultPort;
uint32_t nextAttempt = 0;
uint32_t attemptAt = 0;
uint32_t bootAt = 0;
bool started = false;
bool logged = false;
bool usingStatic = false;


void loadSettings() {
  preferences.begin(kNamespace, true);
  const String savedSsid = preferences.getString(kSsidKey, "");
  const String savedPsk = preferences.getString(kPskKey, "");
  const String savedHost = preferences.getString(kHostKey, kDefaultHost);
  const String savedIp = preferences.getString(kIpKey, kFallbackIp);
  port = preferences.getUShort(kPortKey, kDefaultPort);
  preferences.end();
  snprintf(ssid, sizeof(ssid), "%s", savedSsid.c_str());
  snprintf(psk, sizeof(psk), "%s", savedPsk.c_str());
  snprintf(host, sizeof(host), "%s", savedHost.c_str());
  snprintf(staticIp, sizeof(staticIp), "%s", savedIp.c_str());
  if (host[0] == '\0') {
    snprintf(host, sizeof(host), "%s", kDefaultHost);
  }
  if (port == 0) {
    port = kDefaultPort;
  }
  if (staticIp[0] == '\0') {
    snprintf(staticIp, sizeof(staticIp), "%s", kFallbackIp);
  }
}

void saveSettings() {
  preferences.begin(kNamespace, false);
  preferences.putString(kSsidKey, ssid);
  preferences.putString(kPskKey, psk);
  preferences.putString(kHostKey, host);
  preferences.putUShort(kPortKey, port);
  preferences.putString(kIpKey, staticIp);
  preferences.end();
}

}  // namespace

void startNet() {
  loadSettings();
  started = ssid[0] != '\0';
  logged = false;
  nextAttempt = 0;
  attemptAt = 0;
  bootAt = millis();
  usingStatic = false;
  WiFi.persistent(false);
  WiFi.mode(started ? WIFI_STA : WIFI_OFF);
  if (!started) {
    client.stop();
    Serial.println("Wi-Fi not configured (use WIFI <ssid> <password>)");
    return;
  }
  // No Bluetooth service runs on the station, so the radio can stay awake;
  // modem sleep delayed DHCP replies enough to lose the lease after a reflash.
  WiFi.setSleep(false);
  WiFi.setAutoReconnect(true);
  WiFi.begin(ssid, psk);
  Serial.printf("Wi-Fi joining %s for %s:%u\n", ssid, host, unsigned(port));
}

bool netSetWifi(const char *newSsid, const char *newPsk) {
  if (!newSsid || !newPsk || strlen(newSsid) == 0 || strlen(newSsid) >= sizeof(ssid) ||
      strlen(newPsk) < 8 || strlen(newPsk) >= sizeof(psk)) {
    return false;
  }
  snprintf(ssid, sizeof(ssid), "%s", newSsid);
  snprintf(psk, sizeof(psk), "%s", newPsk);
  saveSettings();
  startNet();
  return true;
}

bool netSetIp(const char *address) {
  IPAddress parsed;
  if (!address || !parsed.fromString(address)) {
    return false;
  }
  snprintf(staticIp, sizeof(staticIp), "%s", parsed.toString().c_str());
  saveSettings();
  usingStatic = false;
  bootAt = millis();
  return true;
}

void netLoop() {
  if (!started) {
    return;
  }
  const uint32_t now = millis();
  if (WiFi.status() != WL_CONNECTED) {
    if (client.connected()) {
      client.stop();
    }
    logged = false;
    // A lease can fail even though the association is fine (a clock jump or a
    // DHCP outage), so after a grace period the station uses its stored local
    // address instead. The access point's subnet is fixed, and the fallback is
    // outside its DHCP pool.
    if (!usingStatic && now - bootAt >= kDhcpGraceMs) {
      IPAddress ip;
      IPAddress gateway;
      IPAddress mask;
      if (ip.fromString(staticIp) && gateway.fromString(kGateway) &&
          mask.fromString(kSubnet)) {
        usingStatic = true;
        attemptAt = now;
        nextAttempt = now + kRetryMs;
        Serial.printf("Wi-Fi DHCP timeout, using static %s\n", staticIp);
        WiFi.disconnect(false, false);
        WiFi.config(ip, gateway, mask);
        WiFi.begin(ssid, psk);
      }
    } else if (!attemptAt) {
      attemptAt = now ? now : 1;
      nextAttempt = now + kRetryMs;
    } else if (now - attemptAt >= kRejoinMs) {
      attemptAt = now;
      nextAttempt = now + kRetryMs;
      Serial.printf("Wi-Fi retry (status %d)\n", int(WiFi.status()));
      // No `wifioff`: stopping the radio would discard the DHCP exchange that
      // the core is already running through auto-reconnect.
      WiFi.disconnect(false, false);
      WiFi.begin(ssid, psk);
    }
    return;
  }
  attemptAt = 0;
  // Start the DHCP grace period from the last time the link was up, so a
  // disconnect after a long connected session still allows a fresh lease.
  bootAt = now;
  if (!logged) {
    logged = true;
    Serial.printf("Wi-Fi up %s\n", WiFi.localIP().toString().c_str());
  }
  if (client.connected()) {
    return;
  }
  if (now < nextAttempt) {
    return;
  }
  nextAttempt = now + kRetryMs;
  if (client.connect(host, port, kConnectTimeoutMs)) {
    client.setNoDelay(true);
    Serial.printf("Station link to %s:%u\n", host, unsigned(port));
  }
}

void netMirror(const char *text) {
  if (client.connected()) {
    client.print(text);
  }
}

void netPoll(void (*handle)(const char *command)) {
  static char command[kCommandLength];
  static size_t length = 0;
  if (!client.connected()) {
    length = 0;
    return;
  }
  uint16_t budget = 256;
  while (budget-- && client.available()) {
    const int value = client.read();
    if (value < 0) {
      break;
    }
    const char input = char(value);
    if (input == '\n' || input == '\r') {
      if (length) {
        command[length] = '\0';
        handle(command);
        length = 0;
      }
    } else if (length < sizeof(command) - 1) {
      command[length++] = input;
    } else {
      length = 0;
      Serial.println("ERR command too long");
    }
  }
}

void netDescribe(char *out, size_t size) {
  const bool up = WiFi.status() == WL_CONNECTED;
  const String mac = WiFi.macAddress();
  snprintf(out, size,
           "wifi=%s mode=%d ip=%s host=%s:%u link=%s rssi=%d status=%d mac=%s net=%s",
           !started ? "off" : up ? "up" : "down", int(WiFi.getMode()),
           up ? WiFi.localIP().toString().c_str() : "-", host, unsigned(port),
           client.connected() ? "tcp" : "none", up ? int(WiFi.RSSI()) : 0,
           int(WiFi.status()), mac.c_str(), usingStatic ? "static" : "dhcp");
}

void netScan() {
  Serial.println("Wi-Fi scan start");
  const int found = WiFi.scanNetworks(false, false, false, 250);
  Serial.printf("Wi-Fi scan found=%d status=%d\n", found, int(WiFi.status()));
  for (int i = 0; i < found; ++i) {
    Serial.printf("SSID '%s' rssi=%d ch=%d\n", WiFi.SSID(i).c_str(),
                  int(WiFi.RSSI(i)), int(WiFi.channel(i)));
  }
  WiFi.scanDelete();
  Serial.println("Wi-Fi scan end");
}
