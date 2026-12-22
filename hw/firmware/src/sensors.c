// On the board, I2C1: HP203B (air pressure), SHT40 (humidity, temperature), LIS2DW12TR-MS (tilt), LTR-308 (light inside the case).
// A BMP581 on the I2C port is steadier than the HP203B and replaces it as soon as it is found.
// A missing sensor leaves its values empty and is looked for again every minute.
#include "hw.h"
#include "board.h"
#include <math.h>
#include "hardware/gpio.h"
#include "hardware/i2c.h"
#include "pico/time.h"
#define BUS i2c1
enum { HP203B = 0x76, SHT40 = 0x44, LIS = 0x19, LTR308 = 0x53 };
static uint8_t bmp; static bool hp, sht, lis, ltr;
// After a timeout the SDK leaves the controller's abort flag set, and the next transfer, to any chip, would fail for it
static bool done(bool ok) { if (!ok) (void)i2c_get_hw(BUS)->clr_tx_abrt; return ok; }
static bool wr(uint8_t a, const uint8_t *p, size_t n) { return done(i2c_write_timeout_us(BUS, a, p, n, false, 5000) == (int)n); }
static bool cmd(uint8_t a, uint8_t c) { return wr(a, &c, 1); }
static bool set(uint8_t a, uint8_t r, uint8_t v) { return wr(a, (uint8_t[]){r, v}, 2); }
static bool rd(uint8_t a, uint8_t r, uint8_t *p, size_t n) { return done(i2c_write_timeout_us(BUS, a, &r, 1, true, 5000) == 1 && i2c_read_timeout_us(BUS, a, p, n, false, 5000) == (int)n); }
static uint8_t crc(const uint8_t *p) { uint8_t c = 0xFF; for (int i = 0; i < 2; i++) { c ^= p[i]; for (int k = 0; k < 8; k++) c = c & 0x80 ? c << 1 ^ 0x31 : c << 1; } return c; }

static void look(void) {
    uint8_t v;
    if (!hp) hp = cmd(HP203B, 0x28);                                            // recalibrate its amplifier
    if (!sht) sht = cmd(SHT40, 0x94);                                           // reset
    if (!lis) lis = rd(LIS, 0x0F, &v, 1) && v == 0x11 && set(LIS, 0x23, 0x80) && set(LIS, 0x20, 0x17);     // 2 g, whole samples only; 12.5 Hz, x y z
    if (!ltr) ltr = rd(LTR308, 0x06, &v, 1) && v >> 4 == 0xB && set(LTR308, 0x04, 0x22) && set(LTR308, 0x05, 0x04) && set(LTR308, 0x00, 0x02);      // 18 bit in 100 ms, gain 18, on
    if (!bmp) for (uint8_t a = 0x46; a <= 0x47; a++)
        if (rd(a, 0x01, &v, 1) && (v == 0x50 || v == 0x51) && set(a, 0x37, 0x80) && set(a, 0x36, 0x40 | 7 << 3 | 3) && set(a, 0x37, 0x80 | 0x1C << 2 | 1)) { bmp = a; break; }    // last, as it is rarely there; 128 x pressure, 8 x temperature, once per second
}
void sensors_init(void) {
    i2c_init(BUS, 100000); gpio_set_function(PIN_SDA, GPIO_FUNC_I2C); gpio_set_function(PIN_SCL, GPIO_FUNC_I2C); look();
}
void sensors_start(void) {
    static uint32_t n; if (++n % (MINUTE_MS / 1000) == 0) look();
    if (hp && !cmd(HP203B, 0x40)) hp = false;                                   // pressure and temperature, 4096 samples: 131 ms
    if (sht && !cmd(SHT40, 0xFD)) sht = false;                                  // high precision: 8 ms
}
static int32_t s20(const uint8_t *b) { return (int32_t)((uint32_t)(b[0] & 15) << 28 | b[1] << 20 | b[2] << 12) >> 12; }
void sensors_read(env_t *e) {
    uint8_t b[7]; *e = (env_t){.pressure_pa = NAN, .air_c = NAN, .humidity = NAN, .tilt_deg = NAN, .lux = NAN};
    if (hp) {
        if (rd(HP203B, 0x10, b, 6)) { float t = s20(b) / 100.f, p = s20(b + 3); if (p > 30000 && p < 120000 && t > -40 && t < 85) e->air_c = t, e->pressure_pa = p, e->env_ok = true, e->baro = BARO_HP203B; }
        else hp = false;
    }
    if (bmp) {
        if (rd(bmp, 0x1D, b, 6)) {
            float t = (int32_t)((uint32_t)b[2] << 24 | b[1] << 16 | b[0] << 8) / 256 / 65536.f, p = (b[5] << 16 | b[4] << 8 | b[3]) / 64.f;
            if (p > 30000 && p < 125000 && t > -40 && t < 85) { if (!e->env_ok) e->air_c = t; e->pressure_pa = p, e->env_ok = true, e->baro = BARO_BMP581; }
        } else bmp = 0;
    }
    if (sht) {
        if (!done(i2c_read_timeout_us(BUS, SHT40, b, 6, false, 5000) == 6)) sht = false;
        else if (crc(b) == b[2] && crc(b + 3) == b[5]) { e->air_c = -45 + 175 * (b[0] << 8 | b[1]) / 65535.f; float h = -6 + 125 * (b[3] << 8 | b[4]) / 65535.f; e->humidity = h < 0 ? 0 : h > 100 ? 100 : h; }
    }
    if (lis) {
        if (rd(LIS, 0x28 | 0x80, b, 6)) {                                       // bit 7: next register after each byte
            float x = (int16_t)(b[1] << 8 | b[0]), y = (int16_t)(b[3] << 8 | b[2]), z = (int16_t)(b[5] << 8 | b[4]), g = sqrtf(x * x + y * y + z * z);
            if (g > 8000 && g < 25000) e->tilt_deg = acosf(z / g) * 57.29578f;  // angle between gravity and the board's normal; 1 g = 16384
        } else lis = false;
    }
    if (ltr) { if (rd(LTR308, 0x0D, b, 3)) e->lux = .6f * ((b[2] & 15) << 16 | b[1] << 8 | b[0]) / 18; else ltr = false; }
    e->found = (hp || bmp) | sht << 1 | lis << 2 | ltr << 3;
}
