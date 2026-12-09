#pragma once

#include <stdint.h>

// The standard wiring uses A at gain 128. Set to 1 for a bridge on B at gain 32.
#ifndef IMMORTALS_HX711_INPUT_B
#define IMMORTALS_HX711_INPUT_B 0
#endif
static_assert(IMMORTALS_HX711_INPUT_B == 0 || IMMORTALS_HX711_INPUT_B == 1,
              "IMMORTALS_HX711_INPUT_B must be 0 or 1");
constexpr bool kHx711ChannelB = IMMORTALS_HX711_INPUT_B == 1;

enum class ReadingStatus : uint8_t {
  NoData = 0,
  Collecting = 1,
  Invalid = 2,
  NeedsTare = 3,
  NeedsCalibration = 4,
  NeedsMount = 5,
  Ready = 6,
};

struct SensorSample {
  int32_t value;
  uint32_t capturedMs;
  ReadingStatus status;
};

void startSensors();
SensorSample weightSample();
SensorSample distanceSample();
