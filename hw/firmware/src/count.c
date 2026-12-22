// Counting without the processor: PIO finds the event patterns (../coinc.pio), DMA stores them in a ring, PWM slices count the edges of each comparator.
// A 2 ms timer interrupt empties the ring. It is long enough (4096 events) for the 0.4 s a flash erase can block interrupts, up to 10 000 events/s.
#include "hw.h"
#include "board.h"
#include "coinc.pio.h"
#include "hardware/clocks.h"
#include "hardware/dma.h"
#include "hardware/irq.h"
#include "hardware/pwm.h"
#include "hardware/sync.h"
#include "pico/time.h"
#include <string.h>

#define RING 4096u
static uint32_t ring[RING] __attribute__((aligned(RING * 4)));
static const uint32_t FOREVER = 0xFFFFFFFFu;
static const uint HIT[NCH] = {PIN_HIT0, PIN_HIT1, PIN_HIT2};
static uint data_ch, ctrl_ch, tail, slice[NCH];
static uint32_t last_left = 0xFFFFFFFFu;
static uint16_t last_pwm[NCH];
static uint32_t edges_total[NCH], edges_taken[NCH];
static counts_t acc;
static repeating_timer_t timer;
static uint16_t widths[NCH][WIDTH_BINS];
static const uint TILE_LED[NCH] = {PIN_LED_TILE0, PIN_LED_TILE1, PIN_LED_TILE2};
static volatile bool shone;
static uint8_t glow[NCH];                                                      // 2 ms steps left

static bool drain(repeating_timer_t *t) {
    (void)t;
    uint head = (dma_hw->ch[data_ch].write_addr - (uintptr_t)ring) / 4 % RING;
    uint32_t left = dma_hw->ch[data_ch].transfer_count;
    if (last_left - left >= RING && left < last_left) acc.overflow = true;      // the ring was lapped. (left > last_left: count reloaded, once per 4e9 events)
    last_left = left;
    uint events = 0, p = 0, w[NCH], seen = 0; bool one = true;
    for (; tail != head; tail = (tail + 1) % RING) { p = ring[tail] & 7; acc.pattern[p]++; events++; if (p & (p - 1)) for (int i = 0; i < NCH; i++) if (p >> i & 1) glow[i] = 25; }      // 50 ms of light per coincidence
    // A width belongs to a coincidence if this 2 ms slice holds one event and exactly its tiles delivered one width each. At 100 pulses/s that keeps most of them
    for (int i = 0; i < NCH; i++) for (int k = 0; !pio_sm_is_rx_fifo_empty(pio1, i); k++) { w[i] = pio_sm_get(pio1, i); seen |= 1u << i; if (k) one = false; }
    if (events == 1 && one && seen == p && (p & (p - 1))) for (int i = 0; i < NCH; i++) if (p >> i & 1) { uint16_t *h = &widths[i][w[i] < WIDTH_BINS ? w[i] : WIDTH_BINS - 1]; if (*h < 65535) ++*h; }
    for (int i = 0; i < NCH; i++) { uint16_t c = pwm_get_counter(slice[i]); edges_total[i] += (uint16_t)(c - last_pwm[i]); last_pwm[i] = c; }
    if (t) for (int i = 0; i < NCH; i++) { gpio_put(TILE_LED[i], !glow[i]); if (glow[i]) { glow[i]--; shone = true; } }
    return true;
}
bool count_shone(void) { bool s = shone; shone = false; return s; }
void count_take(counts_t *c) {
    uint32_t s = save_and_disable_interrupts(); drain(NULL); *c = acc; acc = (counts_t){0};
    for (int i = 0; i < NCH; i++) c->edges[i] = edges_total[i] - edges_taken[i], edges_taken[i] = edges_total[i];
    restore_interrupts(s);
}
void count_widths(float ns[NCH]) {
    static uint16_t h[NCH][WIDTH_BINS]; uint32_t s = save_and_disable_interrupts(); memcpy(h, widths, sizeof h); memset(widths, 0, sizeof widths); restore_interrupts(s);
    for (int i = 0; i < NCH; i++) ns[i] = width_median(h[i]);
}
uint32_t count_edges(int ch) { uint32_t s = save_and_disable_interrupts(); drain(NULL); uint32_t v = edges_total[ch]; restore_interrupts(s); return v; }

void count_init(void) {
    hard_assert(clock_get_hz(clk_sys) == 125000000);                            // the 120 ns window is counted in system clocks
    for (int i = 0; i < NCH; i++) { gpio_init(TILE_LED[i]); gpio_put(TILE_LED[i], 1); gpio_set_dir(TILE_LED[i], true); }
    PIO pio = pio0; uint g = pio_add_program(pio, &gate_program), j = pio_add_program(pio, &judge_program);
    for (uint i = 0; i < NCH; i++) {
        // the pin belongs to PWM (edge counter); PIO can read any pin whatever its function. No pull: the comparator drives it
        gpio_disable_pulls(HIT[i]); gpio_set_function(HIT[i], GPIO_FUNC_PWM); slice[i] = pwm_gpio_to_slice_num(HIT[i]);
        pwm_config pc = pwm_get_default_config(); pwm_config_set_clkdiv_mode(&pc, PWM_DIV_B_RISING); pwm_init(slice[i], &pc, true);
        pio_gpio_init(pio, PIN_GATE0 + i); pio_sm_set_consecutive_pindirs(pio, i, PIN_GATE0 + i, 1, true);
        pio_sm_config c = gate_program_get_default_config(g); sm_config_set_in_pins(&c, HIT[i]); sm_config_set_set_pins(&c, PIN_GATE0 + i, 1); pio_sm_init(pio, i, g, &c);
    }
    pio_sm_config c = judge_program_get_default_config(j); sm_config_set_in_pins(&c, PIN_GATE0); sm_config_set_in_shift(&c, false, false, 32); sm_config_set_fifo_join(&c, PIO_FIFO_JOIN_RX);
    pio_sm_init(pio, 3, j, &c);

    data_ch = dma_claim_unused_channel(true); ctrl_ch = dma_claim_unused_channel(true);
    dma_channel_config cc = dma_channel_get_default_config(ctrl_ch); channel_config_set_read_increment(&cc, false);      // restarts the data channel after 2^32 - 1 events
    dma_channel_configure(ctrl_ch, &cc, &dma_hw->ch[data_ch].al1_transfer_count_trig, &FOREVER, 1, false);
    dma_channel_config dc = dma_channel_get_default_config(data_ch); channel_config_set_read_increment(&dc, false); channel_config_set_write_increment(&dc, true);
    channel_config_set_ring(&dc, true, 14); channel_config_set_dreq(&dc, pio_get_dreq(pio, 3, false)); channel_config_set_chain_to(&dc, ctrl_ch);
    _Static_assert(sizeof ring == 1u << 14, "ring size");
    dma_channel_configure(data_ch, &dc, ring, &pio->rxf[3], FOREVER, true);
    uint wo = pio_add_program(pio1, &width_program);
    for (uint i = 0; i < NCH; i++) { pio_sm_config q = width_program_get_default_config(wo); sm_config_set_in_pins(&q, HIT[i]); sm_config_set_jmp_pin(&q, HIT[i]); sm_config_set_fifo_join(&q, PIO_FIFO_JOIN_RX); pio_sm_init(pio1, i, wo, &q); }
    pio_set_sm_mask_enabled(pio1, 7, true); pio_set_sm_mask_enabled(pio, 15, true);
    add_repeating_timer_ms(-2, drain, NULL, &timer);
}
