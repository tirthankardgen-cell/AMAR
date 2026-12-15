#include "ScaleSensors.h"

#include <Arduino.h>
#include <VL53L0X.h>
#include <Wire.h>
#include <freertos/FreeRTOS.h>
#include <freertos/queue.h>
#include <freertos/task.h>

#if !defined(CONFIG_IDF_TARGET_ESP32)
#error "The Module 3 wiring uses the classic ESP32 GPIO map."
#endif

namespace {
constexpr uint8_t kHxData = 19;
constexpr uint8_t kHxClock = 18;
constexpr uint8_t kTofSda = 21;
constexpr uint8_t kTofScl = 22;
constexpr uint8_t kTofAddress = 0x29;
constexpr uint32_t kHxMaxAgeMs = 350;
constexpr uint32_t kTofMaxAgeMs = 500;
constexpr uint8_t kHxWindow = 5;
// On reset the first word is A/128. A channel change can take four
// conversion periods to settle at either of the HX711's internal rates.
constexpr uint8_t kHxDiscardAfterReset = kHx711ChannelB ? 5 : 0;
constexpr uint8_t kRangeComplete = 11;
constexpr uint16_t kMinRangeMm = 30;
constexpr uint16_t kMaxRangeMm = 1200;

QueueHandle_t weightQueue = nullptr;
QueueHandle_t distanceQueue = nullptr;
portMUX_TYPE hxClockLock = portMUX_INITIALIZER_UNLOCKED;

void publish(QueueHandle_t queue, int32_t value, uint32_t capturedMs,
             ReadingStatus status) {
  const SensorSample sample{value, capturedMs, status};
  xQueueOverwrite(queue, &sample);
}

SensorSample freshSample(QueueHandle_t queue, uint32_t maxAgeMs) {
  SensorSample sample{};
  if (queue != nullptr && xQueuePeek(queue, &sample, 0) == pdTRUE &&
      millis() - sample.capturedMs <= maxAgeMs) {
    return sample;
  }
  return {0, 0, ReadingStatus::NoData};
}

bool readHx711(int32_t &raw, bool reportFault = true) {
  // The caller has already seen DOUT go low. Keep PD_SCK high for well
  // under 50 us per pulse, even if another task becomes runnable.
  uint32_t bits = 0;
  portENTER_CRITICAL(&hxClockLock);
  for (uint8_t i = 0; i < 24; ++i) {
    digitalWrite(kHxClock, HIGH);
    delayMicroseconds(1);
    bits = (bits << 1) | digitalRead(kHxData);
    digitalWrite(kHxClock, LOW);
    delayMicroseconds(1);
  }
  // DOUT should rise on pulse 25. Stopping here selects A for the next word.
  digitalWrite(kHxClock, HIGH);
  delayMicroseconds(1);
  digitalWrite(kHxClock, LOW);
  delayMicroseconds(1);
  const bool dataReleased = digitalRead(kHxData) == HIGH;
  if (kHx711ChannelB) {
    // Pulse 26 selects B at gain 32 for the next conversion.
    digitalWrite(kHxClock, HIGH);
    delayMicroseconds(1);
    digitalWrite(kHxClock, LOW);
    delayMicroseconds(1);
  }
  portEXIT_CRITICAL(&hxClockLock);

  raw = static_cast<int32_t>(bits);
  if (bits & 0x800000) {
    raw -= 0x1000000;
  }
  if (dataReleased && raw != -8388608 && raw != 8388607) {
    return true;
  }

  // Log rejected conversions outside the timing-critical clock pulses.
  // DOUT high here distinguishes a completed conversion from a stuck line.
  static uint32_t lastFaultReportMs = 0;
  const uint32_t now = millis();
  if (reportFault && now - lastFaultReportMs >= 5000) {
    Serial.printf("HX711 invalid raw=%ld dout_after_25=%u\n",
                  static_cast<long>(raw), static_cast<unsigned>(dataReleased));
    lastFaultReportMs = now;
  }
  return false;
}

void sampleWeight(void *) {
  pinMode(kHxData, INPUT_PULLUP);
  pinMode(kHxClock, OUTPUT);
  digitalWrite(kHxClock, LOW);

  int32_t history[kHxWindow] = {};
  int32_t sum = 0;
  uint8_t count = 0;
  uint8_t index = 0;
  uint8_t discard = kHxDiscardAfterReset;
  uint32_t previousMs = millis();

  for (;;) {
    if (digitalRead(kHxData) == LOW) {
      const uint32_t capturedMs = millis();
      int32_t raw = 0;
      const bool gap = capturedMs - previousMs > kHxMaxAgeMs;
      if (gap) {
        discard = kHxDiscardAfterReset;
      }
      const bool valid = readHx711(raw, discard == 0);
      if (!valid || gap) {
        sum = 0;
        count = 0;
        index = 0;
      }
      previousMs = capturedMs;

      if (discard > 0) {
        --discard;
        publish(weightQueue, 0, capturedMs, ReadingStatus::Collecting);
      } else if (!valid) {
        publish(weightQueue, 0, capturedMs, ReadingStatus::Invalid);
      } else {
        if (count < kHxWindow) {
          ++count;
        } else {
          sum -= history[index];
        }
        history[index] = raw;
        sum += raw;
        index = (index + 1) % kHxWindow;
        const ReadingStatus status =
            count == kHxWindow ? ReadingStatus::Ready : ReadingStatus::Collecting;
        publish(weightQueue, sum / count, capturedMs, status);
      }
    }
    vTaskDelay(1);
  }
}

bool readTofRegisters(uint8_t reg, uint8_t *buffer, size_t length) {
  Wire.beginTransmission(kTofAddress);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0 ||
      Wire.requestFrom(kTofAddress, length, true) != length) {
    return false;
  }
  for (size_t i = 0; i < length; ++i) {
    buffer[i] = Wire.read();
  }
  return true;
}

void rangeContinuously(VL53L0X &tof) {
  tof.startContinuous(100);
  if (tof.last_status != 0) {
    return;
  }
  uint32_t lastResultMs = millis();

  for (;;) {
    uint8_t interrupt = 0;
    if (!readTofRegisters(VL53L0X::RESULT_INTERRUPT_STATUS, &interrupt, 1) ||
        millis() - lastResultMs > kTofMaxAgeMs) {
      return;
    }
    if (interrupt & 0x07) {
      uint8_t result[12];
      if (!readTofRegisters(VL53L0X::RESULT_RANGE_STATUS, result, sizeof(result))) {
        return;
      }
      const uint32_t capturedMs = millis();
      tof.writeReg(VL53L0X::SYSTEM_INTERRUPT_CLEAR, 0x01);
      if (tof.last_status != 0) {
        return;
      }

      const uint8_t deviceStatus = (result[0] & 0x78) >> 3;
      const uint16_t mm = (uint16_t(result[10]) << 8) | result[11];
      const ReadingStatus status =
          deviceStatus == kRangeComplete && mm >= kMinRangeMm && mm <= kMaxRangeMm
              ? ReadingStatus::Ready
              : ReadingStatus::Invalid;
      publish(distanceQueue, mm, capturedMs, status);
      lastResultMs = capturedMs;
    }
    vTaskDelay(pdMS_TO_TICKS(20));
  }
}

void logI2c() {
  // One line naming every device that answers, so a missing ToF is obvious in
  // the serial console instead of only appearing as `d=NA`.
  char found[48] = "";
  size_t used = 0;
  for (uint8_t address = 1; address < 127; ++address) {
    Wire.beginTransmission(address);
    if (Wire.endTransmission() == 0 && used + 4 < sizeof(found)) {
      used += snprintf(found + used, sizeof(found) - used, "%02X ", address);
    }
  }
  Serial.printf("ERR VL53L0X not answering at 0x29 on SDA %u SCL %u; I2C: %s\n",
                unsigned(kTofSda), unsigned(kTofScl), used ? found : "none");
}

void sampleDistance(void *) {
  if (!Wire.begin(kTofSda, kTofScl, 100000)) {
    vTaskDelete(nullptr);
    return;
  }
  Wire.setTimeOut(20);
  VL53L0X tof;
  tof.setTimeout(100);
  unsigned failures = 0;
  for (;;) {
    if (tof.init()) {
      if (failures) {
        Serial.println("VL53L0X ready");
      }
      failures = 0;
      rangeContinuously(tof);
    } else {
      // Report the first failure and then roughly once a minute.
      if (failures++ % 60 == 0) {
        logI2c();
      }
    }
    publish(distanceQueue, 0, 0, ReadingStatus::NoData);
    vTaskDelay(pdMS_TO_TICKS(1000));
  }
}
}  // namespace

void startSensors() {
  weightQueue = xQueueCreate(1, sizeof(SensorSample));
  distanceQueue = xQueueCreate(1, sizeof(SensorSample));
  if (weightQueue == nullptr ||
      xTaskCreate(sampleWeight, "HX711", 2048, nullptr, 2, nullptr) != pdPASS) {
    Serial.println("ERR HX711 worker unavailable");
  }
  if (distanceQueue == nullptr ||
      xTaskCreate(sampleDistance, "VL53L0X", 4096, nullptr, 1, nullptr) != pdPASS) {
    Serial.println("ERR VL53L0X worker unavailable");
  }
}

SensorSample weightSample() {
  return freshSample(weightQueue, kHxMaxAgeMs);
}

SensorSample distanceSample() {
  return freshSample(distanceQueue, kTofMaxAgeMs);
}
