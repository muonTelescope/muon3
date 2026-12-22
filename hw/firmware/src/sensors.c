// BMP581 (air pressure), AHT20 (humidity), LIS2DW12 (tilt) on I2C1. A missing sensor leaves its values empty and is looked for again every minute.
#include "hw.h"
#include "board.h"
#include <math.h>
#include "hardware/gpio.h"
#include "hardware/i2c.h"
#include "pico/time.h"
#define BUS i2c1
static uint8_t bmp, lis; static bool aht;
static bool wr(uint8_t a, const uint8_t *p, size_t n) { return i2c_write_timeout_us(BUS, a, p, n, false, 5000) == (int)n; }
static bool set(uint8_t a, uint8_t r, uint8_t v) { return wr(a, (uint8_t[]){r, v}, 2); }
static bool rd(uint8_t a, uint8_t r, uint8_t *p, size_t n) { return i2c_write_timeout_us(BUS, a, &r, 1, true, 5000) == 1 && i2c_read_timeout_us(BUS, a, p, n, false, 5000) == (int)n; }

static void look(void) {
    uint8_t v;
    if (!bmp) for (uint8_t a = 0x46; a <= 0x47; a++)
        if (rd(a, 0x01, &v, 1) && (v == 0x50 || v == 0x51) && set(a, 0x37, 0x80) && set(a, 0x36, 0x40 | 7 << 3 | 3) && set(a, 0x37, 0x80 | 0x1C << 2 | 1)) { bmp = a; break; }    // 128 x pressure, 8 x temperature, once per second
    if (!lis) for (uint8_t a = 0x18; a <= 0x19; a++)
        if (rd(a, 0x0F, &v, 1) && v == 0x44 && set(a, 0x25, 0x04) && set(a, 0x20, 0x21)) { lis = a; break; }                                      // 12.5 Hz, 14 bit, 2 g, low noise
    if (!aht && i2c_read_timeout_us(BUS, 0x38, &v, 1, false, 5000) == 1) aht = (v & 0x08) || wr(0x38, (uint8_t[]){0xBE, 0x08, 0x00}, 3);
}
void sensors_init(void) {
    i2c_init(BUS, 100000); gpio_set_function(PIN_SDA, GPIO_FUNC_I2C); gpio_set_function(PIN_SCL, GPIO_FUNC_I2C); look();
}
void sensors_start(void) { static int n; if (++n % 60 == 0) look(); if (aht && !wr(0x38, (uint8_t[]){0xAC, 0x33, 0x00}, 3)) aht = false; }
void sensors_read(env_t *e) {
    uint8_t b[7]; *e = (env_t){.pressure_pa = NAN, .air_c = NAN, .humidity = NAN, .tilt_deg = NAN};
    if (bmp) {
        if (rd(bmp, 0x1D, b, 6)) {
            float t = (int32_t)((uint32_t)b[2] << 24 | b[1] << 16 | b[0] << 8) / 256 / 65536.f, p = (b[5] << 16 | b[4] << 8 | b[3]) / 64.f;
            if (p > 30000 && p < 125000 && t > -40 && t < 85) e->air_c = t, e->pressure_pa = p, e->env_ok = true;
        } else bmp = 0;
    }
    if (aht) {
        if (i2c_read_timeout_us(BUS, 0x38, b, 7, false, 5000) == 7) {
            uint8_t c = 0xFF; for (int i = 0; i < 6; i++) { c ^= b[i]; for (int k = 0; k < 8; k++) c = c & 0x80 ? c << 1 ^ 0x31 : c << 1; }
            if (c == b[6] && !(b[0] & 0x80)) e->humidity = (b[1] << 12 | b[2] << 4 | b[3] >> 4) * 100.f / 1048576;
        } else aht = false;
    }
    if (lis) {
        if (rd(lis, 0x28, b, 6)) {
            float x = (int16_t)(b[1] << 8 | b[0]), y = (int16_t)(b[3] << 8 | b[2]), z = (int16_t)(b[5] << 8 | b[4]), g = sqrtf(x * x + y * y + z * z);
            if (g > 8000 && g < 25000) e->tilt_deg = acosf(z / g) * 57.29578f;  // angle between gravity and the board's normal; 1 g = 16384
        } else lis = 0;
    }
    e->found = (bmp != 0) | aht << 1 | (lis != 0) << 2;
}
