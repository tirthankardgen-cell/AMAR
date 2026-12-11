#include <Arduino.h>
#include <BLE2902.h>
#include <BLEDevice.h>
#include <Preferences.h>

#include <atomic>
#include <math.h>
#include "ScaleSensors.h"

namespace {
constexpr char kServiceUuid[] = "6e400001-b5a3-f393-e0a9-e50e24dcca9e";
constexpr char kRawUuid[] = "6e400003-b5a3-f393-e0a9-e50e24dcca9e";
constexpr char kMeasurementUuid[] = "586834b0-a010-48f7-bcf5-a4fd24dcb972";
constexpr uint32_t kPublishIntervalMs = 500;
constexpr uint32_t kCalibrationVersion = 1;
constexpr const char *kCalibrationKey = kHx711ChannelB ? "cal-b" : "cal";
constexpr int32_t kMinCalibrationCounts = 100;

struct Calibration {
  uint32_t version;
  int32_t tareOffset;
  float countsPerKg;
  uint16_t mountMm;
  uint8_t tareSet;
  uint8_t reserved;
};

// ESP32 is little-endian. Both notifications fit the default 23-byte ATT MTU.
struct MeasurementPacket {
  uint8_t version;
  ReadingStatus weightStatus;
  ReadingStatus heightStatus;
  uint8_t reserved;
  uint32_t weightCapturedMs;
  uint32_t distanceCapturedMs;
  int32_t grams;
  uint16_t heightMm;
  uint16_t sequence;
};
static_assert(sizeof(MeasurementPacket) == 20, "Unexpected BLE measurement layout");

Preferences storage;
bool storageReady = false;
Calibration calibration{kCalibrationVersion, 0, 0, 0, 0, 0};
BLECharacteristic *rawCharacteristic;
BLECharacteristic *measurementCharacteristic;
std::atomic<bool> restartAdvertising{false};
uint16_t sequence = 0;
uint32_t lastPublishMs = 0;

class ScaleServerCallbacks : public BLEServerCallbacks {
  void onDisconnect(BLEServer *) override {
    restartAdvertising.store(true);
  }
};
ScaleServerCallbacks serverCallbacks;

void startBle() {
  BLEDevice::init("IMM-SCALE");
  BLEServer *server = BLEDevice::createServer();
  server->setCallbacks(&serverCallbacks);
  BLEService *service = server->createService(kServiceUuid);
  rawCharacteristic = service->createCharacteristic(
      kRawUuid, BLECharacteristic::PROPERTY_NOTIFY);
  measurementCharacteristic = service->createCharacteristic(
      kMeasurementUuid, BLECharacteristic::PROPERTY_NOTIFY);
  rawCharacteristic->addDescriptor(new BLE2902());
  measurementCharacteristic->addDescriptor(new BLE2902());
  service->start();
  BLEAdvertising *advertising = BLEDevice::getAdvertising();
  advertising->addServiceUUID(kServiceUuid);
  advertising->setScanResponse(true);
  advertising->start();
}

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

void saveCalibration(const Calibration &updated) {
  if (!storageReady ||
      storage.putBytes(kCalibrationKey, &updated, sizeof(updated)) != sizeof(updated)) {
    Serial.println("ERR could not save calibration");
    return;
  }
  calibration = updated;
  Serial.println("OK saved");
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

void handleCommand(const char *command) {
  Calibration updated = calibration;
  if (strncmp(command, "MOUNT ", 6) == 0) {
    const char *argument = command + 6;
    char *end = nullptr;
    const long mm = strtol(argument, &end, 10);
    if (end == argument || *end != '\0' || mm <= 0 || mm > UINT16_MAX) {
      Serial.println("ERR use MOUNT <whole mm from sensor to platform>");
      return;
    }
    updated.mountMm = static_cast<uint16_t>(mm);
    saveCalibration(updated);
    return;
  }

  const bool tare = strcmp(command, "TARE") == 0;
  if (!tare && strncmp(command, "CAL ", 4) != 0) {
    Serial.println("Commands: TARE, CAL <known kg>, MOUNT <mm>");
    return;
  }
  const SensorSample weight = weightSample();
  if (weight.status != ReadingStatus::Ready) {
    Serial.println("ERR no fresh HX711 sample");
    return;
  }
  if (tare) {
    updated.tareOffset = weight.value;
    updated.tareSet = 1;
    saveCalibration(updated);
    return;
  }
  if (!calibration.tareSet) {
    Serial.println("ERR tare the empty platform first");
    return;
  }
  const char *argument = command + 4;
  char *end = nullptr;
  const float knownKg = strtof(argument, &end);
  if (end == argument || *end != '\0' || !isfinite(knownKg) || knownKg <= 0 ||
      knownKg > INT32_MAX / 1000.0) {
    Serial.println("ERR use CAL <positive known kg>");
    return;
  }
  const int32_t delta = weight.value - calibration.tareOffset;
  const float countsPerKg = delta / knownKg;
  if (abs(delta) < kMinCalibrationCounts || !isfinite(countsPerKg)) {
    Serial.println("ERR calibration load change too small or invalid");
    return;
  }
  updated.countsPerKg = countsPerKg;
  saveCalibration(updated);
}

void readCommands() {
  static char command[48];
  static size_t length = 0;
  static bool tooLong = false;
  for (uint8_t i = 0; i < sizeof(command) && Serial.available(); ++i) {
    const char input = Serial.read();
    if (input == '\n' || input == '\r') {
      if (tooLong) {
        Serial.println("ERR command too long");
      } else if (length != 0) {
        command[length] = '\0';
        handleCommand(command);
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
  if (calibration.mountMm == 0) {
    return ReadingStatus::NeedsMount;
  }
  if (distance.value > calibration.mountMm) {
    return ReadingStatus::Invalid;
  }
  heightMm = calibration.mountMm - distance.value;
  return ReadingStatus::Ready;
}

void publishReadings() {
  const SensorSample weight = weightSample();
  const SensorSample distance = distanceSample();
  MeasurementPacket packet{};
  packet.version = 1;
  packet.sequence = sequence++;
  packet.weightCapturedMs = weight.capturedMs;
  packet.distanceCapturedMs = distance.capturedMs;
  packet.weightStatus = calculateWeight(weight, packet.grams);
  packet.heightStatus = calculateHeight(distance, packet.heightMm);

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
  if (packet.weightStatus == ReadingStatus::Ready) {
    snprintf(kg, sizeof(kg), "%.3f", packet.grams / 1000.0);
  }
  if (packet.heightStatus == ReadingStatus::Ready) {
    snprintf(heightMm, sizeof(heightMm), "%u", unsigned(packet.heightMm));
  }

  char raw[21];
  // A difference of two signed 24-bit counts fits in nine characters.
  // The validated distance is at most four digits.
  snprintf(raw, sizeof(raw), "w=%.9s d=%.4s", counts, rangeMm);
  Serial.printf("%s kg=%s weight=%s height_mm=%s height=%s t_w_ms=%lu t_d_ms=%lu seq=%u\n",
                raw, kg, statusText(packet.weightStatus), heightMm, statusText(packet.heightStatus),
                static_cast<unsigned long>(packet.weightCapturedMs),
                static_cast<unsigned long>(packet.distanceCapturedMs), unsigned(packet.sequence));

  rawCharacteristic->setValue(raw);
  rawCharacteristic->notify();
  measurementCharacteristic->setValue(reinterpret_cast<uint8_t *>(&packet), sizeof(packet));
  measurementCharacteristic->notify();
}
}  // namespace

void setup() {
  Serial.begin(115200);
  Serial.println(kHx711ChannelB ? "HX711 input=B gain=32" : "HX711 input=A gain=128");
  loadCalibration();
  startSensors();
  startBle();
  Serial.println("AMAR Module 3 (IMM-SCALE). Commands: TARE, CAL <known kg>, MOUNT <mm>");
}

void loop() {
  if (restartAdvertising.exchange(false)) {
    BLEDevice::startAdvertising();
  }
  readCommands();
  const uint32_t now = millis();
  if (now - lastPublishMs >= kPublishIntervalMs) {
    lastPublishMs = now;
    publishReadings();
  }
  delay(1);
}
