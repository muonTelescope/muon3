// Muon3 station: everything that does not touch hardware. Compiled into the firmware and into test/test_core.c on a computer.
#pragma once
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define FW_VERSION "0.3.0"
#define NCH 3

// ---- settings kept in flash
#define CFG_MAGIC 0x334E554Du   // "MUN3"
#define CFG_VERSION 1u
typedef struct {
    uint32_t magic, version, serial;     // serial: write counter, the newer of the two copies wins
    float vop25[NCH];                    // operating voltage of each tile's SiPM at 25 C, across the sensor, from its label. 0 = not entered: bias stays off
    float tc_v_per_c;                    // 0.060
    float mv_pe[NCH];                    // amplifier output for one photoelectron
    float thr_pe[NCH];                   // threshold, photoelectrons
    float trim_vbe[NCH];                 // trim transistor offset, V
    float hv_cal;                        // measured / displayed bias
    uint32_t autostart;                  // 1: switch the bias on at power-up
    char label[33];
    uint8_t absent;                      // bit i: no tile on input i. It is left out of the bias plan and of the calibration
    char pad[2];
    uint32_t crc;
} config_t;
void config_default(config_t *c);
bool config_ok(const config_t *c);       // magic, version, CRC and ranges
void config_seal(config_t *c);
uint32_t crc32(const void *p, size_t n);

// ---- board arithmetic (hw/kicad/circuit.py)
float thr_duty(float pe, float mv_pe);            // threshold PWM, 0..1
float hv_from_duty(float duty);                   // expected bias, V
float hv_to_duty(float v);
float hv_from_adc(float raw, float cal);          // raw 0..4095
float trim_duty(float drop_v, float vbe);         // 0..1
float ntc_celsius(float raw);                     // NAN: open or shorted
#define SENSOR_V 1.5f                             // the other side of each sensor sits at the amplifiers' baseline, not at ground
#define TRIM_MAX_V 5.5f
#define HV_MIN_V 53.5f
#define HV_MAX_V 82.0f

// ---- bias: shared supply for the neediest tile, trims pull the others down
typedef struct { bool ok; float hv, drop[NCH]; uint8_t warn; } bias_plan_t;
enum { WARN_TEMP = 1, WARN_TRIM = 2, WARN_RANGE = 4,         // temperature guessed; a tile sits above its target; supply out of range
       WARN_STUCK = 8, WARN_ZERO = 16, WARN_ABSENT0 = 32 };  // a comparator is on more than a fifth of the time: hits are lost; comparator offset not found; 32, 64, 128: tile 0, 1, 2 marked absent
bias_plan_t bias_plan(const config_t *c, const float temp_c[NCH]);

typedef enum { BIAS_OFF, BIAS_RAMP, BIAS_SETTLE, BIAS_ON, BIAS_FAULT } bias_state_t;
typedef enum { FAULT_NONE, FAULT_HIGH, FAULT_LOW, FAULT_SENSE } bias_fault_t;
typedef struct {
    bias_state_t state; bias_fault_t fault;
    bool want; float set, integ, duty, meas;
    uint32_t ms_state, ms_high, ms_low, ms_blind; uint8_t retries;
} bias_t;
void bias_init(bias_t *b);
void bias_request(bias_t *b, bool on);                                          // on also clears a latched fault
void bias_step(bias_t *b, const bias_plan_t *p, float measured_v, uint32_t dt_ms);    // call every 100 ms; then apply b->duty and bias_enabled(b)
static inline bool bias_enabled(const bias_t *b) { return b->state == BIAS_RAMP || b->state == BIAS_SETTLE || b->state == BIAS_ON; }
extern const char *const BIAS_NAME[];
extern const char *const FAULT_NAME[];

// ---- counting. pattern[p]: events in which exactly the tiles in bit mask p fired; pattern[0]: dead-time monitor
enum { C01, C02, C12, C012, S0, S1, S2, NCOUNT };                               // order used by the app and the CSV
void derive(const uint32_t pattern[8], uint32_t out[NCOUNT]);

typedef struct {
    uint32_t sequence, interval_ms, count[NCOUNT], pattern[8], edges[NCH];
    uint64_t uptime_ms, epoch;                                                  // epoch 0: clock not set
    bool physics, env_ok, hv_settled, overflow;
    float hv, tile_c[NCH], thr_pe[NCH], drop[NCH], pressure_pa, air_c, humidity, tilt_deg, lux, width_ns[NCH];   // width: median time over threshold of coincident pulses
    uint8_t bias_warn, baro;
} minute_t;
enum { BARO_NONE, BARO_HP203B, BARO_BMP581 };
typedef struct { uint64_t boot_id, total[NCOUNT], exposure_ms; uint8_t device_id[6]; } totals_t;
void totals_add(totals_t *t, const minute_t *m);

// ---- flash log: a ring of 128-byte records, one per minute. Record number i lives in slot i % capacity; a 4 kB sector holds 32
#define REC_SIZE 128u
#define REC_PER_SECTOR 32u
void rec_pack(uint8_t out[REC_SIZE], uint32_t index, uint64_t boot_id, const minute_t *m);
bool rec_unpack(const uint8_t in[REC_SIZE], uint32_t *index, uint64_t *boot_id, minute_t *m);    // false: blank or damaged
bool rec_blank(const uint8_t in[REC_SIZE]);
uint32_t log_next(const uint8_t *base, uint32_t sectors);                       // number of the next record to write (scan at power-up)
uint32_t log_oldest(uint32_t next, uint32_t sectors);

// ---- outside formats
#define PACKET_SIZE 160                                                         // "MP" version 4, as in gLowCost-iOs docs/BLUETOOTH-PROTOCOL.md
typedef struct { uint8_t flags, hv; uint16_t status; uint64_t uptime_ms; } live_t;
void packet_encode(uint8_t out[PACKET_SIZE], const totals_t *t, const minute_t *last, const live_t *now);
extern const char CSV_HEADER[];
int csv_row(char *buf, size_t n, const uint8_t device_id[6], uint64_t boot_id, const minute_t *m, const char *label);
int iso_utc(char *buf, size_t n, uint64_t epoch);                               // 2026-12-22T14:00:00Z
int base64(char *out, const uint8_t *in, size_t n);
bool json_num(const char *line, const char *key, double *v);                    // flat JSON objects only
bool json_str(const char *line, const char *key, char *out, size_t n);
void label_clean(char *s);

// ---- pulse width: time over threshold follows the logarithm of the light, so its median drifts with a tile's light output
#define WIDTH_BINS 256
#define WIDTH_BIN_NS 16.f
float width_median(const uint16_t h[WIDTH_BINS]);                               // ns; NAN below 8 pulses

// ---- calibration
float staircase_mv_pe(const float *mv, const float *hz, int n);                 // spacing of the steps in a dark-count threshold scan, wherever the first one sits; 0 = not found
typedef struct { float a, b; } bisect_t;                                        // a: comparator on, b: off, mV
static inline float bisect_mid(const bisect_t *q) { return (q->a + q->b) / 2; }
static inline void bisect_step(bisect_t *q, bool on) { if (on) q->a = bisect_mid(q); else q->b = bisect_mid(q); }
float half_height_mv(const float *mv, const float *hits, int n, float shots);   // threshold at which half the test pulses are seen
