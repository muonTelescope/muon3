#pragma once
#include "core.h"
// count.c
void count_init(void);
typedef struct { uint32_t pattern[8], edges[NCH]; bool overflow; } counts_t;
void count_take(counts_t *c);                   // counts since the last call
uint32_t count_edges(int ch);                   // free-running, up to date at the moment of the call
// analog.c
void analog_init(void);
void analog_threshold(int ch, float duty);
void analog_bias(bool enable, float duty);
void analog_trim(int ch, float duty);
void analog_trim_hold(bool hold);               // stop the trim PWM; the 1 uF filters keep the level for some ms
float analog_adc(int input);                    // mean of 64 samples, 0..4095
// sensors.c
typedef struct { bool env_ok; float pressure_pa, air_c, humidity, tilt_deg; uint8_t found; } env_t;   // found: 1 BMP581, 2 AHT20, 4 LIS2DW12
void sensors_init(void);
void sensors_start(void);                       // starts a humidity conversion (80 ms)
void sensors_read(env_t *e);
// flashlog.c
void flash_init(void);
extern uint32_t flash_bytes, log_sectors, log_head;
bool log_append(uint64_t boot_id, const minute_t *m);
const uint8_t *log_slot(uint32_t index);
void config_load(config_t *c);
bool config_save(config_t *c);
// usb.c
typedef enum { LINK_COMPUTER, LINK_PHONE } link_t;
extern volatile link_t usb_link;
extern const char *usb_state;
extern uint32_t usb_dropped;
void usb_init(const char *serial);
void usb_task(void);
size_t usb_room(void);
void usb_line(const char *s);                   // one line, newline added. Dropped as a whole if there is no room
void usb_on_line(char *line);                   // implemented in main.c
