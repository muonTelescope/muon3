// Muon3 station firmware. One core, one loop: every 100 ms bias and temperatures, every second sensors and a status line, every minute one record to flash and USB.
#include "hw.h"
#include "board.h"
#include <math.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#include "hardware/gpio.h"
#include "hardware/watchdog.h"
#include "pico/bootrom.h"
#include "pico/rand.h"
#include "pico/stdlib.h"
#include "pico/unique_id.h"

static config_t cfg;
static bias_t bias;
static bias_plan_t plan;
static totals_t totals;
static minute_t last;
static env_t env;
static float tile_c[NCH] = {NAN, NAN, NAN}, thr_pe_now[NCH];
static float zero[NCH];                         // comparator offset, mV: measured at every start, with the bias off
static uint8_t warn_zero, stuck, minute_warn;    // stuck: bit per tile, over the last second
static uint32_t sequence;
static uint64_t minute_start; static int64_t epoch_offset_ms; static bool clock_set, log_ok = true;
static bool dirty = true;                       // something disturbed this minute: it is recorded, but not as physics
static counts_t minute_counts;
static enum { RUN, SCAN, PULSE } mode; static bool stop;
static uint32_t read_at, read_end; static bool header;
static uint32_t cmd_ms = 0x80000000u;

static uint64_t ms(void) { return time_us_64() / 1000; }
static void say(const char *f, ...) { static char b[900]; va_list a; va_start(a, f); int n = vsnprintf(b, sizeof b, f, a); va_end(a); if (n > 0 && n < (int)sizeof b) usb_line(b); }
static const char *num(char *b, float v, int dp) { if (v != v) return "null"; snprintf(b, 16, "%.*f", dp, (double)v); return b; }    // JSON has no NaN
static void at_mv(int i, float x) { analog_threshold(i, thr_duty(x + zero[i], 1)); }
static void threshold(int i, float pe) { thr_pe_now[i] = pe; at_mv(i, pe * cfg.mv_pe[i]); }
static uint8_t warnings(void) { return plan.warn | warn_zero | (stuck ? WARN_STUCK : 0); }

static void collect(void) {
    counts_t c; count_take(&c); for (int i = 0; i < 8; i++) minute_counts.pattern[i] += c.pattern[i];
    for (int i = 0; i < NCH; i++) minute_counts.edges[i] += c.edges[i];
    minute_counts.overflow |= c.overflow;
}
static void every_100ms(uint32_t dt) {
    static float raw[NCH]; static bool first = true;
    float hv = hv_from_adc(analog_adc(ADC_HV), cfg.hv_cal);
    for (int i = 0; i < NCH; i++) { float r = analog_adc(ADC_NTC0 + i); raw[i] = first ? r : raw[i] + .05f * (r - raw[i]); tile_c[i] = ntc_celsius(raw[i]); }
    first = false; plan = bias_plan(&cfg, tile_c); bias_state_t was = bias.state; bias_step(&bias, &plan, hv, dt);
    if (bias.state != was) { if (bias.state == BIAS_FAULT) say("{\"type\":\"event\",\"event\":\"bias fault\",\"why\":\"%s\",\"hv\":%.2f}", FAULT_NAME[bias.fault], (double)hv); else say("{\"type\":\"event\",\"event\":\"bias %s\"}", BIAS_NAME[bias.state]); }
    if (bias.state != BIAS_ON) dirty = true;
    static uint32_t off_ms; bool on = bias_enabled(&bias); analog_bias(on, bias.duty); off_ms = on ? 0 : off_ms + dt;
    if (on || (off_ms > 3000 && hv < 30)) for (int i = 0; i < NCH; i++) analog_trim(i, on ? trim_duty(plan.drop[i], cfg.trim_vbe[i]) : 0);    // after switching off, the trims stay until the supply has drained: released at once, a trimmed tile would jump up by its trim
}
static void packet_line(void) {
    uint8_t p[PACKET_SIZE]; char b[PACKET_SIZE * 4 / 3 + 8]; float v = bias.meas;
    live_t w = {.uptime_ms = ms(), .hv = bias_enabled(&bias) && v > 1 ? (uint8_t)lroundf(v) : 0,
        .flags = (sequence > 0) | last.physics << 1 | last.env_ok << 2 | clock_set << 3 | 1 << 4 | (bias.state == BIAS_ON) << 5 | (bias.state == BIAS_ON && mode == RUN) << 6 | (bias.state == BIAS_RAMP || bias.state == BIAS_SETTLE) << 7,
        .status = 1 | (log_sectors > 0) << 1 | log_ok << 2 | ((uint32_t)ms() - cmd_ms < 30000) << 3};
    packet_encode(p, &totals, &last, &w); base64(b, p, sizeof p); say("{\"type\":\"packet\",\"data\":\"%s\"}", b);
}
static void live(void) {
    char a[9][16]; static uint32_t before[4]; uint32_t c[NCOUNT], now[4]; derive(minute_counts.pattern, c); now[0] = c[C01]; now[1] = c[C02]; now[2] = c[C12]; now[3] = c[C012];
    for (int i = 0; i < 4; i++) if (now[i] < before[i]) before[i] = 0;
    say("{\"type\":\"live\",\"uptime_ms\":%llu,\"new\":[%lu,%lu,%lu,%lu],\"singles\":[%lu,%lu,%lu],\"bias\":\"%s\",\"hv\":%s,\"tile_c\":[%s,%s,%s],\"pressure_hpa\":%s,\"air_c\":%s,\"humidity\":%s,\"tilt\":%s,\"lux\":%s}", ms(),
        (unsigned long)(now[0] - before[0]), (unsigned long)(now[1] - before[1]), (unsigned long)(now[2] - before[2]), (unsigned long)(now[3] - before[3]), (unsigned long)c[S0], (unsigned long)c[S1], (unsigned long)c[S2],
        BIAS_NAME[bias.state], num(a[0], bias.meas, 2), num(a[1], tile_c[0], 2), num(a[2], tile_c[1], 2), num(a[3], tile_c[2], 2), num(a[4], env.pressure_pa / 100, 2), num(a[5], env.air_c, 2), num(a[6], env.humidity, 1), num(a[7], env.tilt_deg, 1), num(a[8], env.lux, 2));
    memcpy(before, now, sizeof before);
}
static void row(const char *type, uint32_t index, uint64_t boot, const minute_t *m) {
    static char csv[720]; int n = csv_row(csv, sizeof csv, totals.device_id, boot, m, cfg.label); if (n <= 0) return;
    csv[n - 1] = 0; say("{\"type\":\"%s\",\"index\":%lu,\"csv\":\"%s\"}", type, (unsigned long)index, csv);
}
static float lux_max = NAN;                      // brightest reading of the minute
static void end_minute(uint64_t now) {
    collect(); minute_t m = {.sequence = ++sequence, .interval_ms = now - minute_start, .uptime_ms = now, .epoch = clock_set ? (now + epoch_offset_ms) / 1000 : 0,
        .physics = !dirty && !minute_counts.overflow && now - minute_start < MINUTE_MS + 1000, .env_ok = env.env_ok, .hv_settled = bias.state == BIAS_ON, .overflow = minute_counts.overflow, .hv = bias.meas,
        .pressure_pa = env.pressure_pa, .air_c = env.air_c, .humidity = env.humidity, .tilt_deg = env.tilt_deg, .lux = lux_max, .baro = env.baro, .bias_warn = warnings() | minute_warn}; minute_warn = 0; lux_max = NAN; count_widths(m.width_ns);
    memcpy(m.pattern, minute_counts.pattern, sizeof m.pattern); memcpy(m.edges, minute_counts.edges, sizeof m.edges); derive(m.pattern, m.count);
    for (int i = 0; i < NCH; i++) m.tile_c[i] = tile_c[i], m.thr_pe[i] = thr_pe_now[i], m.drop[i] = plan.drop[i];
    last = m; totals_add(&totals, &m); minute_counts = (counts_t){0}; minute_start = now; dirty = bias.state != BIAS_ON || mode != RUN;
    uint32_t at = log_head; if (bias_enabled(&bias)) { log_ok = log_append(totals.boot_id, &m); }                 // with the bias off there is nothing to keep
    row("minute", at, totals.boot_id, &m); packet_line();
}

// A comparator that stays on gives no new edges, so its muons are lost without a trace. Look at the lines themselves: normally they are on for well under 1 % of the time
static void watch_hits(bool second) {
    static const uint8_t PIN[NCH] = {PIN_HIT0, PIN_HIT1, PIN_HIT2}; static uint32_t on[NCH], n;
    if (!second) { n++; for (int i = 0; i < NCH; i++) on[i] += gpio_get(PIN[i]); return; }
    uint8_t s = 0; if (mode == RUN && n > 50) for (int i = 0; i < NCH; i++) if (!(cfg.absent >> i & 1) && on[i] * 5 > n) s |= 1 << i;
    n = 0; memset(on, 0, sizeof on); if (s & ~stuck) say("{\"type\":\"event\",\"event\":\"input stuck\",\"tiles\":%u}", s);
    stuck = s; if (s) minute_warn |= WARN_STUCK, dirty = true;                   // recorded, but not as physics
}
static uint64_t lit_ms;                         // the lights on the board must not be mistaken for an open case
static void service(void) {                     // everything that must go on, also during a scan
    static uint64_t t100, t1000; static bool wet; uint64_t now = ms(); watchdog_update(); usb_task();
    if (now - t100 >= 100) { every_100ms(t100 ? now - t100 : 100); t100 = now; if (wet && now - t1000 >= 160) { float lux = env.lux; sensors_read(&env); if (now - lit_ms < 350) env.lux = lux; if (env.lux > lux_max || lux_max != lux_max) lux_max = env.lux; wet = false; if (mode == RUN) live(); } }
    if (now - t1000 >= 1000) { t1000 = now; collect(); sensors_start(); wet = true; watch_hits(true); }
    watch_hits(false);
    if (now - minute_start >= MINUTE_MS) end_minute(now);
    uint32_t p = now % 2000; bool lit = bias.state == BIAS_ON ? p < 30 : bias.state == BIAS_FAULT ? p % 250 < 125 : bias.state == BIAS_OFF ? p < 30 || (p > 200 && p < 230) : p % 1000 < 500; gpio_put(PIN_LED, !lit); if (count_shone() || lit) lit_ms = now;
    if (header && usb_room() > 1200) { header = false; char h[sizeof(int) * 200]; size_t n = strlen(CSV_HEADER); if (n < sizeof h) { memcpy(h, CSV_HEADER, n); h[n - 1] = 0; say("{\"type\":\"header\",\"csv\":\"%s\"}", h); } }
    for (; !header && read_at < read_end && usb_room() > 1200; read_at++) {
        minute_t m; uint32_t idx; uint64_t boot;
        if (rec_unpack(log_slot(read_at), &idx, &boot, &m) && idx == read_at) row("row", idx, boot, &m); else say("{\"type\":\"row\",\"index\":%lu,\"csv\":null}", (unsigned long)read_at);
        if (read_at + 1 == read_end) say("{\"type\":\"end\",\"next\":%lu}", (unsigned long)read_end);
    }
}
static void wait(uint32_t d) { uint64_t t = ms() + d; while (ms() < t && !stop) service(); }

// ---- calibration
static float mv[140], hz[NCH][140];
static struct { float from, to, step; bool apply; } scan_arg;
// Dark-count rate against threshold, all tiles at once. The trims are held still while counting, because their edges reach the amplifiers (about 0.4 p.e.)
static void scan(void) {
    int n = 0; const int GATES = 10; stop = false;
    for (float x = scan_arg.from; x <= scan_arg.to + 1e-3f && n < 140 && !stop; x += scan_arg.step, n++) {
        mv[n] = x; for (int i = 0; i < NCH; i++) at_mv(i, x);
        wait(30); uint32_t c[NCH] = {0}; uint64_t us = 0;
        for (int g = 0; g < GATES && !stop; g++) {
            uint32_t a[NCH]; analog_trim_hold(true); uint64_t t = time_us_64(); for (int i = 0; i < NCH; i++) a[i] = count_edges(i);
            busy_wait_us(4000); for (int i = 0; i < NCH; i++) c[i] += count_edges(i) - a[i]; us += time_us_64() - t; analog_trim_hold(false); wait(6);
        }
        if (stop || !us) break;
        for (int i = 0; i < NCH; i++) hz[i][n] = c[i] * 1e6f / us;
        say("{\"type\":\"scan\",\"mv\":%.2f,\"hz\":[%.0f,%.0f,%.0f]}", (double)x, (double)hz[0][n], (double)hz[1][n], (double)hz[2][n]);
        for (int i = 0; i < NCH; i++) if (c[i] < 25) hz[i][n] = 0;              // too few to compare
    }
    config_t t = cfg; float r[NCH]; bool all = !stop; for (int i = 0; i < NCH; i++) { if (cfg.absent >> i & 1) { r[i] = 0; continue; } r[i] = stop ? 0 : staircase_mv_pe(mv, hz[i], n); if (r[i] > 0) t.mv_pe[i] = r[i]; else all = false; }
    bool saved = false; if (scan_arg.apply && all) { config_seal(&t); if (config_ok(&t)) { cfg = t; saved = config_save(&cfg); } }
    for (int i = 0; i < NCH; i++) threshold(i, cfg.thr_pe[i]);
    say("{\"type\":\"scan_result\",\"mv_pe\":[%.3f,%.3f,%.3f],\"complete\":%s,\"saved\":%s}", (double)r[0], (double)r[1], (double)r[2], all ? "true" : "false", saved ? "true" : "false");
}
// Test pulse into all three amplifiers: finds each one's pulse height, and checks that the counter sees threefold coincidences. Works without tiles and without bias
static void pulse(void) {
    enum { SHOTS = 100 }; static float seen[NCH][64]; int n = 0; stop = false; uint32_t triple = 0;
    for (float x = 10; x <= 72 && n < 64 && !stop; x += 1, n++) {
        mv[n] = x; for (int i = 0; i < NCH; i++) at_mv(i, x);
        wait(30); collect(); uint32_t a[NCH], p = minute_counts.pattern[7]; for (int i = 0; i < NCH; i++) a[i] = count_edges(i);
        for (int k = 0; k < SHOTS; k++) { gpio_put(PIN_INJ, 1); busy_wait_us(20); gpio_put(PIN_INJ, 0); busy_wait_us(80); }
        for (int i = 0; i < NCH; i++) seen[i][n] = count_edges(i) - a[i];
        collect(); if (n == 0) triple = minute_counts.pattern[7] - p;
    }
    float h[NCH]; for (int i = 0; i < NCH; i++) h[i] = stop ? 0 : half_height_mv(mv, seen[i], n, SHOTS), threshold(i, cfg.thr_pe[i]);
    say("{\"type\":\"pulse_result\",\"height_mv\":[%.1f,%.1f,%.1f],\"shots\":%d,\"triples\":%lu}", (double)h[0], (double)h[1], (double)h[2], SHOTS, (unsigned long)triple);
}

// Where each comparator switches when nothing arrives: halfway between its two switching points (hysteresis). Up to 25 mV, or 5 p.e., by its datasheet. Takes 0.9 s, once, before USB and the bias start
static void find_zero(void) {
    static const uint8_t PIN[NCH] = {PIN_HIT0, PIN_HIT1, PIN_HIT2}; const float FAR = 45; bool good[NCH]; float sum[NCH] = {0};
    for (int i = 0; i < NCH; i++) gpio_init(PIN[i]), gpio_disable_pulls(PIN[i]), good[i] = true;
    for (int from_on = 0; from_on < 2; from_on++) {
        bisect_t q[NCH]; for (int i = 0; i < NCH; i++) q[i] = (bisect_t){-FAR, FAR};
        for (int k = 0; k < 8; k++) {
            for (int i = 0; i < NCH; i++) analog_threshold(i, thr_duty(from_on ? -FAR : FAR, 1));
            sleep_ms(25); for (int i = 0; i < NCH; i++) if (gpio_get(PIN[i]) != from_on) good[i] = false;
            for (int i = 0; i < NCH; i++) analog_threshold(i, thr_duty(bisect_mid(&q[i]), 1));
            sleep_ms(25); int on[NCH] = {0}; for (int j = 0; j < 101; j++) { for (int i = 0; i < NCH; i++) on[i] += gpio_get(PIN[i]); busy_wait_us(5); }
            for (int i = 0; i < NCH; i++) bisect_step(&q[i], on[i] > 50);
        }
        for (int i = 0; i < NCH; i++) sum[i] += bisect_mid(&q[i]) / 2;
    }
    for (int i = 0; i < NCH; i++) { zero[i] = good[i] ? sum[i] : 0; if (!good[i]) warn_zero = WARN_ZERO; }
}

// ---- commands: one flat JSON object per line, e.g. {"id":1,"op":"status"}
static void status(int id) {
    say("{\"type\":\"reply\",\"id\":%d,\"ok\":true,\"firmware\":\"" FW_VERSION "\",\"board\":\"RP2040\",\"device\":\"%02X%02X%02X%02X%02X%02X\",\"boot\":\"%llu\",\"uptime_ms\":%llu,\"time_set\":%s,\"label\":\"%s\",\"bias\":\"%s\",\"fault\":\"%s\",\"hv\":%.2f,\"hv_set\":%.2f,\"trim_v\":[%.2f,%.2f,%.2f],"
        "\"warn\":%u,\"sensors\":%u,\"link\":\"%s\",\"dropped\":%lu,\"flash_mb\":%lu,\"log\":[%lu,%lu],\"log_ok\":%s,\"vop25\":[%.2f,%.2f,%.2f],\"mv_pe\":[%.3f,%.3f,%.3f],\"thr_pe\":[%.1f,%.1f,%.1f],\"tc\":%.4f,\"hv_cal\":%.4f,\"trim_vbe\":[%.3f,%.3f,%.3f],\"autostart\":%lu,\"absent\":%u,\"zero_mv\":[%.2f,%.2f,%.2f]}",
        id, totals.device_id[0], totals.device_id[1], totals.device_id[2], totals.device_id[3], totals.device_id[4], totals.device_id[5], totals.boot_id, ms(), clock_set ? "true" : "false", cfg.label, BIAS_NAME[bias.state], FAULT_NAME[bias.fault], (double)bias.meas,
        (double)plan.hv, (double)plan.drop[0], (double)plan.drop[1], (double)plan.drop[2], warnings(), env.found, usb_state, (unsigned long)usb_dropped, (unsigned long)(flash_bytes >> 20), (unsigned long)log_oldest(log_head, log_sectors), (unsigned long)log_head, log_ok ? "true" : "false",
        (double)cfg.vop25[0], (double)cfg.vop25[1], (double)cfg.vop25[2], (double)cfg.mv_pe[0], (double)cfg.mv_pe[1], (double)cfg.mv_pe[2], (double)cfg.thr_pe[0], (double)cfg.thr_pe[1], (double)cfg.thr_pe[2], (double)cfg.tc_v_per_c, (double)cfg.hv_cal,
        (double)cfg.trim_vbe[0], (double)cfg.trim_vbe[1], (double)cfg.trim_vbe[2], (unsigned long)cfg.autostart, cfg.absent, (double)zero[0], (double)zero[1], (double)zero[2]);
}
static const char *set_value(const char *line) {  // returns an error, or NULL
    char key[16]; double v, ch = -1; config_t t = cfg; if (!json_str(line, "key", key, sizeof key)) return "key missing";
    if (!strcmp(key, "label")) { if (!json_str(line, "value", t.label, sizeof t.label)) return "value missing"; label_clean(t.label); }
    else {
        if (!json_num(line, "value", &v)) return "value missing";
        json_num(line, "tile", &ch); float *a = !strcmp(key, "vop25") ? t.vop25 : !strcmp(key, "mv_pe") ? t.mv_pe : !strcmp(key, "thr_pe") ? t.thr_pe : !strcmp(key, "trim_vbe") ? t.trim_vbe : NULL;
        if (a) { if (ch != 0 && ch != 1 && ch != 2) return "tile must be 0, 1 or 2"; a[(int)ch] = v; }
        else if (!strcmp(key, "present")) { if (ch != 0 && ch != 1 && ch != 2) return "tile must be 0, 1 or 2"; if (v) t.absent &= ~(1 << (int)ch); else t.absent |= 1 << (int)ch; if (t.absent == 7) return "at least one tile must be present"; }
        else if (!strcmp(key, "tc")) t.tc_v_per_c = v; else if (!strcmp(key, "autostart")) t.autostart = v != 0;
        else if (!strcmp(key, "hv_measured")) { if (bias.state != BIAS_ON) return "switch the bias on and let it settle first"; t.hv_cal = cfg.hv_cal * (float)v / bias.meas; }
        else return "unknown key";
    }
    config_seal(&t); if (!config_ok(&t)) return "value out of range";
    cfg = t; plan = bias_plan(&cfg, tile_c); dirty = true; for (int i = 0; i < NCH; i++) threshold(i, cfg.thr_pe[i]);
    return config_save(&cfg) ? NULL : "flash write failed";
}
void usb_on_line(char *line) {
    char op[16]; double v = 0, w; const char *err = NULL; int id = json_num(line, "id", &v) && v >= 0 && v < 2e9 ? (int)v : 0; cmd_ms = ms();
    if (!json_str(line, "op", op, sizeof op)) err = "send one JSON object per line with an \\\"op\\\"";
    else if (!strcmp(op, "status")) { status(id); return; }
    else if (!strcmp(op, "stop")) stop = true, read_end = read_at;
    else if (!strcmp(op, "time")) { if (json_num(line, "epoch", &v) && v > 1.7e9 && v < 4.2e9) epoch_offset_ms = (int64_t)(v * 1000) - (int64_t)ms(), clock_set = true; else err = "epoch missing or wrong"; }
    else if (!strcmp(op, "packet")) packet_line();
    else if (!strcmp(op, "log")) { say("{\"type\":\"reply\",\"id\":%d,\"ok\":true,\"first\":%lu,\"next\":%lu,\"capacity\":%lu}", id, (unsigned long)log_oldest(log_head, log_sectors), (unsigned long)log_head, (unsigned long)(log_sectors * REC_PER_SECTOR)); return; }
    else if (!strcmp(op, "read")) {               // rows "from" up to the newest, or "n" of them
        uint32_t a = log_oldest(log_head, log_sectors); if (json_num(line, "from", &v) && v > a) a = v > log_head ? log_head : (uint32_t)v;
        uint32_t e = log_head; if (json_num(line, "n", &w) && w >= 0 && w < e - a) e = a + (uint32_t)w;
        read_at = a; read_end = e; header = true;
        if (a == e) { read_end = read_at; say("{\"type\":\"end\",\"next\":%lu}", (unsigned long)e); }
    }
    else if (mode != RUN) err = "busy calibrating";
    else if (!strcmp(op, "set")) err = set_value(line);
    else if (!strcmp(op, "hv")) { if (!json_num(line, "on", &v)) err = "on missing (0 or 1)"; else if (v && !plan.ok) err = plan.warn & WARN_TRIM ? "the tile voltages differ by more than the trims can take up" : "enter vop25 for every tile, or mark it absent"; else bias_request(&bias, v != 0); }
    else if (!strcmp(op, "scan")) {
        if (bias.state != BIAS_ON) err = "the bias must be on and settled";
        else { scan_arg.from = 2; scan_arg.to = 40; scan_arg.step = .35f; scan_arg.apply = json_num(line, "save", &v) && v; if (json_num(line, "from", &v)) scan_arg.from = v; if (json_num(line, "to", &v)) scan_arg.to = v; if (json_num(line, "step", &v)) scan_arg.step = v;
            if (!(scan_arg.from >= 0 && scan_arg.to <= 120 && scan_arg.step >= .1f && scan_arg.to > scan_arg.from)) err = "range"; else mode = SCAN; }
    }
    else if (!strcmp(op, "pulse")) mode = PULSE;
    else if (!strcmp(op, "bootsel")) { bias_request(&bias, false); analog_bias(false, 1); reset_usb_boot(0, 0); }
    else err = "unknown op";
    if (err) say("{\"type\":\"reply\",\"id\":%d,\"ok\":false,\"error\":\"%s\"}", id, err); else say("{\"type\":\"reply\",\"id\":%d,\"ok\":true}", id);
}

int main(void) {
    analog_init();                              // first: bias off, thresholds high
    gpio_init(PIN_LED); gpio_put(PIN_LED, 1); gpio_set_dir(PIN_LED, true);
    pico_unique_board_id_t u; pico_get_unique_board_id(&u); memcpy(totals.device_id, u.id + 2, 6); totals.boot_id = get_rand_64();
    flash_init(); config_load(&cfg); bias_init(&bias); bias_request(&bias, cfg.autostart);
    find_zero(); for (int i = 0; i < NCH; i++) threshold(i, cfg.thr_pe[i]);
    char serial[17]; pico_get_unique_board_id_string(serial, sizeof serial); usb_init(serial); sensors_init(); count_init(); minute_start = ms();
    watchdog_enable(8000, true);                // a hang resets the chip, and the reset switches the bias off
    for (;;) {
        service();
        if (mode != RUN) { dirty = true; if (mode == SCAN) scan(); else pulse(); dirty = true; mode = RUN; stop = false; }
    }
}
