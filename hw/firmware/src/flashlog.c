// Flash: 0..1 MB program, then the log, last two sectors settings (written in turn, so a power cut leaves the other copy).
// Interrupts are off during a write (0.7 ms) and an erase (45 ms typical, 400 ms at most). Counting goes on: PIO, DMA and PWM do not need the flash.
#include "hw.h"
#include <string.h>
#include "hardware/flash.h"
#include "hardware/sync.h"
#include "pico/binary_info.h"
#define LOG_START (1024u * 1024u)
#define AT(o) ((const uint8_t *)(XIP_BASE + (o)))
uint32_t flash_bytes, log_sectors, log_head;

static void erase(uint32_t off) { uint32_t s = save_and_disable_interrupts(); flash_range_erase(off, FLASH_SECTOR_SIZE); restore_interrupts(s); }
static void program(uint32_t off, const uint8_t page[FLASH_PAGE_SIZE]) { uint32_t s = save_and_disable_interrupts(); flash_range_program(off, page, FLASH_PAGE_SIZE); restore_interrupts(s); }
void flash_init(void) {
    uint8_t tx[4] = {0x9F}, rx[4]; uint32_t s = save_and_disable_interrupts(); flash_do_cmd(tx, rx, 4); restore_interrupts(s);
    flash_bytes = rx[3] >= 21 && rx[3] <= 24 ? 1u << rx[3] : 2u << 20;          // JEDEC capacity code; 2 MB (a Pico) if unreadable. 16 MB is the most the RP2040 can map
    log_sectors = (flash_bytes - LOG_START) / FLASH_SECTOR_SIZE - 2; log_head = log_next(AT(LOG_START), log_sectors);
}
const uint8_t *log_slot(uint32_t i) { return AT(LOG_START) + i % (log_sectors * REC_PER_SECTOR) * REC_SIZE; }
bool log_append(uint64_t boot, const minute_t *m) {
    if (log_head % REC_PER_SECTOR == 0) erase(LOG_START + log_head % (log_sectors * REC_PER_SECTOR) * REC_SIZE);
    static uint8_t page[FLASH_PAGE_SIZE]; memset(page, 0xFF, sizeof page);      // the other half of the page stays as it is: programming 1s changes nothing
    rec_pack(page + log_head % 2 * REC_SIZE, log_head, boot, m);
    program(LOG_START + log_head % (log_sectors * REC_PER_SECTOR) / 2 * FLASH_PAGE_SIZE, page);
    bool ok = !memcmp(log_slot(log_head), page + log_head % 2 * REC_SIZE, REC_SIZE); log_head++; return ok;
}
#define CFG_OFF(k) (flash_bytes - (2 - (k)) * FLASH_SECTOR_SIZE)
static int newest(void) {
    const config_t *a = (const void *)AT(CFG_OFF(0)), *b = (const void *)AT(CFG_OFF(1)); bool x = config_ok(a), y = config_ok(b);
    return x && (!y || a->serial > b->serial) ? 0 : y ? 1 : -1;
}
void config_load(config_t *c) { int k = newest(); if (k < 0) config_default(c); else memcpy(c, AT(CFG_OFF(k)), sizeof *c); }
bool config_save(config_t *c) {
    _Static_assert(sizeof(config_t) <= FLASH_PAGE_SIZE, "settings fit one page");
    int k = newest() == 0 ? 1 : 0; static uint8_t page[FLASH_PAGE_SIZE]; c->serial++; config_seal(c); memset(page, 0xFF, sizeof page); memcpy(page, c, sizeof *c);
    erase(CFG_OFF(k)); program(CFG_OFF(k), page); return !memcmp(AT(CFG_OFF(k)), c, sizeof *c);
}
