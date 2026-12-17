// AMAR Module 2 camera firmware — ESP32-CAM (AI Thinker, OV2640/OV3660).
//
// Serves JPEG stills to the Raspberry Pi Zero 2 W over UART0 so the tab can use
// the ESP32-CAM as its camera when the Pi CSI camera is unavailable.
//
// Wiring (see docs/hardware/MODULE2_TAB_WIRING.md):
//   Pi pin 2  (5 V)  -> ESP32 5V
//   Pi pin 6  (GND)  -> ESP32 GND
//   Pi pin 8  (GPIO14 TXD) -> ESP32 U0R (RX)
//   Pi pin 10 (GPIO15 RXD) -> ESP32 U0T (TX)
//
// Protocol (ASCII commands, one per line, CRC32 over every image payload):
//   PING                     -> PONG <fw>
//   INFO                     -> INFO fw=.. mac=.. sensor=0x.. psram=.. heap=.. size=..
//                               quality=.. ready=.. lamp=..
//   CAP <size> <quality>     -> IMG <len> <width> <height> <crc32-hex>
//                               followed by <len> raw JPEG bytes
//   LAMP <0|1|on|off|toggle> -> LAMP <0|1>       (flash LED on GPIO4)
//   LAMP                     -> LAMP <0|1>       (report the current state)
//   RESET                    -> RESETTING, then reboot
//   anything else            -> ERR unknown <token>
//
// Sizes: qvga 320x240, vga 640x480, svga 800x600, uxga 1600x1200, qxga 2048x1536
// Quality: 0..63, lower is better (10 high, 14 normal, 18 thumbnail)

#include "esp_camera.h"

#define FW_VERSION "1.1.0"

#define PWDN_GPIO_NUM 32
#define RESET_GPIO_NUM -1
#define XCLK_GPIO_NUM 0
#define SIOD_GPIO_NUM 26
#define SIOC_GPIO_NUM 27
#define Y9_GPIO_NUM 35
#define Y8_GPIO_NUM 34
#define Y7_GPIO_NUM 39
#define Y6_GPIO_NUM 36
#define Y5_GPIO_NUM 21
#define Y4_GPIO_NUM 19
#define Y3_GPIO_NUM 18
#define Y2_GPIO_NUM 5
#define VSYNC_GPIO_NUM 25
#define HREF_GPIO_NUM 23
#define PCLK_GPIO_NUM 22
#define LAMP_GPIO_NUM 4

#define LINK_BAUD 921600
#define LINE_LIMIT 48
#define CAPTURE_TRIES 3

struct Size {
  const char *name;
  framesize_t value;
  uint16_t width;
  uint16_t height;
};

static const Size SIZES[] = {
    {"qvga", FRAMESIZE_QVGA, 320, 240},
    {"vga", FRAMESIZE_VGA, 640, 480},
    {"svga", FRAMESIZE_SVGA, 800, 600},
    {"uxga", FRAMESIZE_UXGA, 1600, 1200},
    {"qxga", FRAMESIZE_QXGA, 2048, 1536},
};
static const int SIZE_COUNT = sizeof(SIZES) / sizeof(SIZES[0]);

static bool camera_ready = false;
static bool lamp_on = false;
static int discard_frames = 0;
static framesize_t active_size = FRAMESIZE_QVGA;
static int active_quality = 14;

static uint32_t crc32_of(const uint8_t *data, size_t len) {
  uint32_t crc = 0xFFFFFFFFu;
  for (size_t i = 0; i < len; i++) {
    crc ^= data[i];
    for (int bit = 0; bit < 8; bit++) {
      crc = (crc >> 1) ^ (0xEDB88320u & (uint32_t)(-(int32_t)(crc & 1)));
    }
  }
  return crc ^ 0xFFFFFFFFu;
}

static const Size *find_size(const char *name) {
  for (int i = 0; i < SIZE_COUNT; i++) {
    if (strcmp(name, SIZES[i].name) == 0) {
      return &SIZES[i];
    }
  }
  return nullptr;
}

static void camera_down() {
  camera_ready = false;
}

// GPIO4 drives the AI Thinker flash LED. The camera itself never uses it, so
// the tab can hold it on between captures like a phone camera torch.
static void set_lamp(bool on) {
  lamp_on = on;
  pinMode(LAMP_GPIO_NUM, OUTPUT);
  digitalWrite(LAMP_GPIO_NUM, on ? HIGH : LOW);
}

// The pin is read back because a clone without a fitted LED still accepts the
// command; the tab can then report a wiring fault instead of a silent no-op.
static int lamp_pin() { return digitalRead(LAMP_GPIO_NUM) == HIGH ? 1 : 0; }

static bool camera_up(framesize_t size, int quality) {
  if (camera_ready) {
    sensor_t *sensor = esp_camera_sensor_get();
    if (sensor) {
      // Buffers were allocated once for the largest frame this board serves, so
      // changing resolution is a sensor register write. Re-initialising for
      // every resolution change wore out clones and returned ESP_FAIL.
      if (active_size != size) {
        sensor->set_framesize(sensor, size);
        active_size = size;
        // The sensor has already queued a frame at the old geometry.
        discard_frames = 1;
        delay(80);
      }
      if (active_quality != quality) {
        sensor->set_quality(sensor, quality);
        active_quality = quality;
        discard_frames = 1;
      }
      return true;
    }
    camera_down();
  }

  camera_config_t config;
  memset(&config, 0, sizeof(config));
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;
  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;
  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;
  bool psram = psramFound();
  // Size the frame buffers for the largest frame the link can request.
  config.frame_size = psram ? FRAMESIZE_QXGA : FRAMESIZE_VGA;
  config.jpeg_quality = quality;
  // A full-resolution buffer needs the whole PSRAM budget, so only large
  // frames drop to one buffer.
  bool large = config.frame_size >= FRAMESIZE_UXGA;
  config.fb_count = (psram && !large) ? 2 : 1;
  config.fb_location = psram ? CAMERA_FB_IN_PSRAM : CAMERA_FB_IN_DRAM;
  config.grab_mode = CAMERA_GRAB_WHEN_EMPTY;

  esp_err_t err = ESP_FAIL;
  for (int attempt = 0; attempt < 3 && err != ESP_OK; attempt++) {
    if (attempt) delay(300);
    err = esp_camera_init(&config);
  }
  if (err != ESP_OK) {
    Serial.printf("ERR cam 0x%x\n", err);
    return false;
  }
  camera_ready = true;
  active_size = config.frame_size;
  active_quality = quality;

  sensor_t *sensor = esp_camera_sensor_get();
  if (!sensor) {
    camera_down();
    return false;
  }
  sensor->set_whitebal(sensor, 1);
  sensor->set_awb_gain(sensor, 1);
  sensor->set_exposure_ctrl(sensor, 1);
  sensor->set_gain_ctrl(sensor, 1);
  sensor->set_brightness(sensor, 0);
  sensor->set_contrast(sensor, 0);
  sensor->set_saturation(sensor, 0);
  sensor->set_ae_level(sensor, 0);
  sensor->set_gainceiling(sensor, GAINCEILING_16X);

  // Warm up at the smallest frame so boot is quick, then take the requested
  // resolution. Auto-exposure and auto-white-balance settle either way.
  sensor->set_framesize(sensor, FRAMESIZE_QVGA);
  for (int i = 0; i < 6; i++) {
    camera_fb_t *fb = esp_camera_fb_get();
    if (fb) esp_camera_fb_return(fb);
    delay(100);
  }
  sensor->set_framesize(sensor, size);
  active_size = size;
  discard_frames = 1;
  delay(120);
  return true;
}

static void send_image() {
  // A frame captured before a resolution or quality change can still be queued
  // at the old settings, so drop those before reporting geometry.
  while (discard_frames > 0) {
    camera_fb_t *stale = esp_camera_fb_get();
    if (stale) esp_camera_fb_return(stale);
    discard_frames--;
    delay(60);
  }
  camera_fb_t *fb = nullptr;
  for (int attempt = 0; attempt < CAPTURE_TRIES && !fb; attempt++) {
    fb = esp_camera_fb_get();
    if (!fb) delay(120);
  }
  if (!fb) {
    Serial.println("ERR frame");
    return;
  }
  bool valid = fb->len > 4 && fb->buf[0] == 0xFF && fb->buf[1] == 0xD8 &&
               fb->buf[fb->len - 2] == 0xFF && fb->buf[fb->len - 1] == 0xD9;
  if (!valid) {
    esp_camera_fb_return(fb);
    Serial.println("ERR jpeg");
    return;
  }
  uint32_t crc = crc32_of(fb->buf, fb->len);
  Serial.printf("IMG %u %u %u %08lx\n", (unsigned)fb->len, (unsigned)fb->width,
                (unsigned)fb->height, (unsigned long)crc);
  Serial.write(fb->buf, fb->len);
  Serial.flush();
  esp_camera_fb_return(fb);
}

static void handle_capture(const char *size_name, const char *quality_text) {
  const Size *size = find_size(size_name);
  if (!size) {
    Serial.printf("ERR size %s\n", size_name);
    return;
  }
  // Buffers are sized for VGA only when there is no PSRAM.
  if (!psramFound() && size->value > FRAMESIZE_VGA) {
    Serial.println("ERR psram");
    return;
  }
  long quality = strtol(quality_text, nullptr, 10);
  if (quality < 0) quality = 0;
  if (quality > 63) quality = 63;
  if (!camera_up(size->value, (int)quality)) return;
  send_image();
}

static void send_info() {
  uint8_t mac[6] = {0};
  esp_read_mac(mac, ESP_MAC_WIFI_STA);
  sensor_t *sensor = camera_ready ? esp_camera_sensor_get() : nullptr;
  int pid = sensor ? sensor->id.PID : 0;
  int w = 0, h = 0;
  for (int i = 0; i < SIZE_COUNT; i++) {
    if (SIZES[i].value == active_size) {
      w = SIZES[i].width;
      h = SIZES[i].height;
    }
  }
  Serial.printf(
      "INFO fw=%s mac=%02x:%02x:%02x:%02x:%02x:%02x sensor=0x%02x psram=%d "
      "heap=%u ready=%d size=%u quality=%d lamp=%d gpio=%d\n",
      FW_VERSION, mac[0], mac[1], mac[2], mac[3], mac[4], mac[5], pid,
      psramFound() ? 1 : 0, ESP.getFreeHeap(), camera_ready ? 1 : 0,
      (unsigned)active_size, active_quality, lamp_on ? 1 : 0, lamp_pin());
}

static void run_command(char *line) {
  char *cmd = strtok(line, " ");
  if (!cmd) return;

  if (strcmp(cmd, "PING") == 0) {
    Serial.printf("PONG %s\n", FW_VERSION);
    return;
  }
  if (strcmp(cmd, "INFO") == 0) {
    send_info();
    return;
  }
  if (strcmp(cmd, "CAP") == 0) {
    char *size = strtok(nullptr, " ");
    char *quality = strtok(nullptr, " ");
    if (!size) {
      Serial.println("ERR args");
      return;
    }
    handle_capture(size, quality ? quality : "14");
    return;
  }
  if (strcmp(cmd, "LAMP") == 0) {
    char *state = strtok(nullptr, " ");
    if (!state) {
      Serial.printf("LAMP %d gpio=%d\n", lamp_on ? 1 : 0, lamp_pin());
      return;
    }
    bool on;
    if (strcmp(state, "1") == 0 || strcmp(state, "on") == 0) {
      on = true;
    } else if (strcmp(state, "0") == 0 || strcmp(state, "off") == 0) {
      on = false;
    } else if (strcmp(state, "toggle") == 0) {
      on = !lamp_on;
    } else {
      Serial.printf("ERR lamp %s\n", state);
      return;
    }
    set_lamp(on);
    Serial.printf("LAMP %d gpio=%d\n", on ? 1 : 0, lamp_pin());
    return;
  }
  if (strcmp(cmd, "RESET") == 0) {
    Serial.println("RESETTING");
    Serial.flush();
    delay(120);
    ESP.restart();
    return;
  }
  Serial.printf("ERR unknown %s\n", cmd);
}

void setup() {
  Serial.begin(LINK_BAUD);
  set_lamp(false);
  delay(400);

  // Warm the camera so the first CAP does not pay the init cost.
  camera_up(FRAMESIZE_QVGA, 14);

  Serial.printf("READY amar-cam %s\n", FW_VERSION);
}

void loop() {
  static char line[LINE_LIMIT];
  static int length = 0;

  while (Serial.available()) {
    int c = Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      line[length] = '\0';
      if (length > 0) run_command(line);
      length = 0;
      continue;
    }
    if (length < LINE_LIMIT - 1) {
      line[length++] = (char)c;
    } else {
      // Overlong line: drop it instead of corrupting the next command.
      length = 0;
      Serial.println("ERR line");
    }
  }
}
