/**
 * LUMOS Totem — 光效控制主程序
 * 硬件：ESP32-S3 + WS2812B x16 + EC11 旋转编码器
 * 依赖：FastLED 3.6+
 *
 * 光效模式：
 *   0  待机呼吸（暖橙）
 *   1  归档中（冷蓝流水）
 *   2  归档完成（脉冲闪烁）
 */

#include <FastLED.h>

// 硬件引脚定义
#define NUM_LEDS    16
#define DATA_PIN     4
#define ENCODER_CLK  2

CRGB leds[NUM_LEDS];

void setup() {
  // 初始化 LED 灯带
  FastLED.addLeds<WS2812B, DATA_PIN, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(128);
}

void loop() {
  // 呼吸灯效果
  breatheEffect(CRGB(232, 153, 90));
  FastLED.show();
  delay(10);
}

void breatheEffect(CRGB color) {
  // 正弦波亮度控制
  float breath = (exp(sin(millis() / 2000.0 * PI)) - 0.36787944) * 108.0;
  FastLED.setBrightness((int)breath);
  fill_solid(leds, NUM_LEDS, color);
}
