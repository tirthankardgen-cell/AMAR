#include <Arduino.h>
#include <Preferences.h>

#include <math.h>
#include "ScaleNet.h"
#include "ScaleSensors.h"

namespace {
constexpr uint32_t kPublishIntervalMs = 500;
constexpr uint32_t kCalibrationVersion = 1;
constexpr const char *kCalibrationKey = kHx711ChannelB ? "cal-b" : "cal";
constexpr int32_t kMinCalibrationCounts = 100;
constexpr uint8_t kCommandLength = 96;

struct Calibration {
  uint32_t version;
  int32_t tareOffset;
  float countsPerKg;
  uint16_t mountMm;
  uint8_t tareSet;
  uint8_t reserved;
};

Preferences storage;
bool storageReady = false;
Calibration calibration{kCalibrationVersion, 0, 0, 0, 0, 0};
uint16_t sequence = 0;
uint32_t lastPublishMs = 0;

void loadCalibration() {
  storageReady = storage.begin("imm-scale", false);
  if (!storageReady) {
    Serial.println("ERR calibration storage unavailable");
    return;
  }
  Calibration saved{};
  if (storage.getBytesLength(kCalibrationKey) == sizeof(saved) &&
      storage.getBytes(kCalibrationKey, &saved, sizeof(saved)) == sizeof(saved) &&
      saved.version == kCalibrationVersion && saved.tareSet <= 1 &&
      saved.tareOffset >= -8388608 && saved.tareOffset <= 8388607 &&
      isfinite(saved.countsPerKg)) {
    calibration = saved;
  }
}

bool saveCalibration(const Calibration &updated) {
  if (!storageReady ||
      storage.putBytes(kCalibrationKey, &updated, sizeof(updated)) != sizeof(updated)) {
    Serial.println("ERR could not save calibration");
    return false;
  }
  calibration = updated;
  return true;
}

const char *statusText(ReadingStatus status) {
  switch (status) {
    case ReadingStatus::NoData: return "no_data";
    case ReadingStatus::Collecting: return "collecting";
    case ReadingStatus::Invalid: return "invalid";
    case ReadingStatus::NeedsTare: return "needs_tare";
    case ReadingStatus::NeedsCalibration: return "needs_calibration";
    case ReadingStatus::NeedsMount: return "needs_mount";
    case ReadingStatus::Ready: return "ready";
  }
  return "invalid";
}

void calibrationInfo(char *out, size_t size);
void respondResult(bool ok, const char *detail);

bool handleCommand(const char *command, char *detail, size_t size) {
  if (strcmp(command, "INFO") == 0) {
    snprintf(detail, size, "info");
    return true;
  }
  if (strcmp(command, "WIFI") == 0) {
    netDescribe(detail, size);
    return true;
  }
  if (strcmp(command, "SCAN") == 0) {
    netScan();
    snprintf(detail, size, "scan printed");
    return true;
  }
  if (strncmp(command, "IP ", 3) == 0) {
    if (!netSetIp(command + 3)) {
      snprintf(detail, size, "ERR use IP <a.b.c.d>");
      return false;
    }
    snprintf(detail, size, "OK ip saved");
    return true;
  }
  if (strncmp(command, "WIFI ", 5) == 0) {
    const char *argument = command + 5;
    const char *separator = strchr(argument, ' ');
    if (!separator || separator == argument || separator[1] == '\0') {
      snprintf(detail, size, "ERR use WIFI <ssid> <password>");
      return false;
    }
    char newSsid[33];
    char newPsk[65];
    const size_t ssidLength = size_t(separator - argument);
    if (ssidLength >= sizeof(newSsid) || strlen(separator + 1) >= sizeof(newPsk)) {
      snprintf(detail, size, "ERR wifi value too long");
      return false;
    }
    memcpy(newSsid, argument, ssidLength);
    newSsid[ssidLength] = '\0';
    snprintf(newPsk, sizeof(newPsk), "%s", separator + 1);
    if (!netSetWifi(newSsid, newPsk)) {
      snprintf(detail, size, "ERR password must be 8-64 characters");
      return false;
    }
    snprintf(detail, size, "OK wifi saved");
    return true;
  }
  if (strcmp(command, "CLEAR") == 0) {
    Calibration cleared{kCalibrationVersion, 0, 0, 0, 0, 0};
    const bool saved = saveCalibration(cleared);
    snprintf(detail, size, saved ? "OK cleared" : "ERR could not save calibration");
    return saved;
  }
  Calibration updated = calibration;
  if (strncmp(command, "MOUNT ", 6) == 0) {
    const char *argument = command + 6;
    char *end = nullptr;
    const long mm = strtol(argument, &end, 10);
    if (end == argument || *end != '\0' || mm <= 0 || mm > UINT16_MAX) {
      snprintf(detail, size, "ERR use MOUNT <whole mm from sensor to platform>");
      return false;
    }
    updated.mountMm = static_cast<uint16_t>(mm);
    const bool saved = saveCalibration(updated);
    snprintf(detail, size, saved ? "OK mount saved" : "ERR could not save calibration");
    return saved;
  }

  const bool tare = strcmp(command, "TARE") == 0;
  if (!tare && strncmp(command, "CAL ", 4) != 0) {
    snprintf(detail, size, "Commands: TARE, CAL <kg>, MOUNT <mm>, INFO, WIFI, IP, CLEAR");
    return false;
  }
  const SensorSample weight = weightSample();
  if (weight.status != ReadingStatus::Ready) {
    snprintf(detail, size, "ERR no fresh HX711 sample");
    return false;
  }
  if (tare) {
    updated.tareOffset = weight.value;
    updated.tareSet = 1;
    const bool saved = saveCalibration(updated);
    snprintf(detail, size, saved ? "OK tare saved" : "ERR could not save calibration");
    return saved;
  }
  if (!calibration.tareSet) {
    snprintf(detail, size, "ERR tare the empty platform first");
    return false;
  }
  const char *argument = command + 4;
  char *end = nullptr;
  const float knownKg = strtof(argument, &end);
  if (end == argument || *end != '\0' || !isfinite(knownKg) || knownKg <= 0 ||
      knownKg > INT32_MAX / 1000.0) {
    snprintf(detail, size, "ERR use CAL <positive known kg>");
    return false;
  }
  const int32_t delta = weight.value - calibration.tareOffset;
  const float countsPerKg = delta / knownKg;
  if (abs(delta) < kMinCalibrationCounts || !isfinite(countsPerKg)) {
    snprintf(detail, size, "ERR calibration load change too small or invalid");
    return false;
  }
  updated.countsPerKg = countsPerKg;
  const bool saved = saveCalibration(updated);
  snprintf(detail, size, saved ? "OK calibration saved" : "ERR could not save calibration");
  return saved;
}

void executeCommand(const char *command) {
  char detail[96] = "";
  const bool ok = handleCommand(command, detail, sizeof(detail));
  Serial.println(detail);
  respondResult(ok, detail);
}

void readCommands() {
  static char command[kCommandLength];
  static size_t length = 0;
  static bool tooLong = false;
  for (uint8_t i = 0; i < sizeof(command) && Serial.available(); ++i) {
    const char input = Serial.read();
    if (input == '\n' || input == '\r') {
      if (tooLong) {
        Serial.println("ERR command too long");
      } else if (length != 0) {
        command[length] = '\0';
        executeCommand(command);
      }
      length = 0;
      tooLong = false;
    } else if (length < sizeof(command) - 1 && input != '\0') {
      command[length++] = input;
    } else {
      tooLong = true;
    }
  }
}

ReadingStatus calculateWeight(const SensorSample &weight, int32_t &grams) {
  if (weight.status != ReadingStatus::Ready) {
    return weight.status;
  }
  if (!calibration.tareSet) {
    return ReadingStatus::NeedsTare;
  }
  if (calibration.countsPerKg == 0) {
    return ReadingStatus::NeedsCalibration;
  }
  const double value = round((weight.value - calibration.tareOffset) *
                             1000.0 / calibration.countsPerKg);
  if (!isfinite(value) || value < INT32_MIN || value > INT32_MAX) {
    return ReadingStatus::Invalid;
  }
  grams = static_cast<int32_t>(value);
  return ReadingStatus::Ready;
}

ReadingStatus calculateHeight(const SensorSample &distance, uint16_t &heightMm) {
  if (distance.status != ReadingStatus::Ready) {
    return distance.status;
  }
  // The station may point the sensor up from the base, where the distance to
  // the top of the head is the height itself. A configured mount distance keeps
  // the overhead arrangement: height = mount - distance.
  if (calibration.mountMm == 0) {
    heightMm = distance.value;
    return ReadingStatus::Ready;
  }
  if (distance.value > calibration.mountMm) {
    return ReadingStatus::Invalid;
  }
  heightMm = calibration.mountMm - distance.value;
  return ReadingStatus::Ready;
}

void calibrationInfo(char *out, size_t size) {
  const SensorSample weight = weightSample();
  const SensorSample distance = distanceSample();
  int32_t grams = 0;
  uint16_t height = 0;
  const ReadingStatus weightStatus = calculateWeight(weight, grams);
  const ReadingStatus heightStatus = calculateHeight(distance, height);
  char kg[16] = "null";
  char heightMm[8] = "null";
  if (weightStatus == ReadingStatus::Ready) {
    snprintf(kg, sizeof(kg), "%.3f", grams / 1000.0);
  }
  if (heightStatus == ReadingStatus::Ready) {
    snprintf(heightMm, sizeof(heightMm), "%u", unsigned(height));
  }
  const long raw = weight.status == ReadingStatus::Ready
                       ? long(weight.value - calibration.tareOffset)
                       : 0;
  snprintf(out, size,
           "{\"tare\":%d,\"cpk\":%.3f,\"mount\":%u,\"raw\":%ld,"
           "\"ws\":%d,\"hs\":%d,\"kg\":%s,\"hm\":%s}",
           calibration.tareSet ? 1 : 0, calibration.countsPerKg,
           unsigned(calibration.mountMm), raw, int(weightStatus), int(heightStatus),
           kg, heightMm);
}

void respondResult(bool ok, const char *detail) {
  char info[160];
  char json[288];
  calibrationInfo(info, sizeof(info));
  snprintf(json, sizeof(json), "{\"ok\":%d,\"detail\":\"%s\",\"info\":%s}",
           ok ? 1 : 0, detail, info);
  // The Wi-Fi link answers each command with this document, so the tab sees one
  // station protocol regardless of which transport carried the request.
  netMirror(json);
  netMirror("\n");
}

void publishReadings() {
  const SensorSample weight = weightSample();
  const SensorSample distance = distanceSample();
  int32_t grams = 0;
  uint16_t height = 0;
  const ReadingStatus weightStatus = calculateWeight(weight, grams);
  const ReadingStatus heightStatus = calculateHeight(distance, height);
  const uint16_t seq = sequence++;

  char counts[12] = "NA";
  char rangeMm[6] = "NA";
  char kg[16] = "NA";
  char heightMm[6] = "NA";
  if (weight.status == ReadingStatus::Ready) {
    snprintf(counts, sizeof(counts), "%ld", long(weight.value - calibration.tareOffset));
  }
  if (distance.status == ReadingStatus::Ready) {
    snprintf(rangeMm, sizeof(rangeMm), "%u", unsigned(distance.value));
  }
  if (weightStatus == ReadingStatus::Ready) {
    snprintf(kg, sizeof(kg), "%.3f", grams / 1000.0);
  }
  if (heightStatus == ReadingStatus::Ready) {
    snprintf(heightMm, sizeof(heightMm), "%u", unsigned(height));
  }

  char raw[21];
  // A difference of two signed 24-bit counts fits in nine characters.
  // The validated distance is at most four digits.
  snprintf(raw, sizeof(raw), "w=%.9s d=%.4s", counts, rangeMm);
  char line[192];
  snprintf(line, sizeof(line),
           "%s kg=%s weight=%s height_mm=%s height=%s t_w_ms=%lu t_d_ms=%lu seq=%u\n",
           raw, kg, statusText(weightStatus), heightMm, statusText(heightStatus),
           static_cast<unsigned long>(weight.capturedMs),
           static_cast<unsigned long>(distance.capturedMs), unsigned(seq));
  Serial.print(line);
  netMirror(line);
}
}  // namespace

void setup() {
  Serial.begin(115200);
  Serial.println(kHx711ChannelB ? "HX711 input=B gain=32" : "HX711 input=A gain=128");
  loadCalibration();
  startSensors();
  startNet();
  Serial.println(
      "AMAR Module 3 (IMM-SCALE). Commands: TARE, CAL <kg>, MOUNT <mm>, INFO, WIFI, IP, SCAN, CLEAR");
}

void loop() {
  readCommands();
  netLoop();
  netPoll(executeCommand);
  const uint32_t now = millis();
  if (now - lastPublishMs >= kPublishIntervalMs) {
    lastPublishMs = now;
    publishReadings();
  }
  delay(1);
}
