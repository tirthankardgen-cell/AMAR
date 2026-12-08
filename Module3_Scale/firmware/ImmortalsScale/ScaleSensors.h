#pragma once

#include <stdint.h>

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
