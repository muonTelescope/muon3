// One USB port, two roles. A phone pulls a CC line low: the board becomes USB host, powers it and switches it to Android accessory mode.
// Otherwise it is a serial port for a computer (use a USB-A to C cable: the port offers power, so a C to C cable from a computer finds no partner).
// The same text lines go both ways on either link.
#include "hw.h"
#include "board.h"
#include <string.h>
#include "hardware/gpio.h"
#include "pico/time.h"
#include "tusb.h"
#include "host/usbh.h"
#include "host/usbh_pvt.h"

volatile link_t usb_link = LINK_COMPUTER;
const char *usb_state = "computer";
uint32_t usb_dropped;
static char serial_no[17];

// ---- lines out: a ring that either link empties
#define TX 8192u
static uint8_t tx[TX]; static uint32_t tx_head, tx_tail;
size_t usb_room(void) { return TX - (tx_head - tx_tail); }
static bool listening(void);
void usb_line(const char *s) {
    size_t n = strlen(s); if (!listening()) { tx_tail = tx_head; return; }
    if (usb_room() < n + 1) { usb_dropped++; return; }
    for (size_t i = 0; i <= n; i++) tx[tx_head++ % TX] = i < n ? s[i] : '\n';
}
static uint32_t tx_peek(uint8_t *to, uint32_t max) { uint32_t n = tx_head - tx_tail; if (n > max) n = max; for (uint32_t i = 0; i < n; i++) to[i] = tx[(tx_tail + i) % TX]; return n; }
// ---- lines in
static void rx_bytes(const uint8_t *p, uint32_t n) {
    static char line[256]; static uint32_t k; static bool skip;
    while (n--) {
        char c = *p++;
        if (c == '\n' || c == '\r') { line[k] = 0; if (k && !skip) usb_on_line(line); k = 0; skip = false; }
        else if (k < sizeof line - 1) line[k++] = c; else skip = true;         // too long: ignore the whole line
    }
}

// ---- phone: Android Open Accessory. Requests 51 (version), 52 (names), 53 (start); the phone then reconnects as an accessory with two bulk endpoints
static const char *const NAMES[] = {"muonTelescope", "Muon3", "Muon telescope station", "1", "https://github.com/muonTelescope/muon3", serial_no};
static struct { uint8_t dev, in, out; bool open, sending; uint32_t sent; } aoa;
static uint8_t in_buf[64], out_buf[512]; static uint16_t version; static tusb_control_request_t req;
static bool is_accessory(uint8_t dev) { uint16_t v, p; return tuh_vid_pid_get(dev, &v, &p) && v == 0x18D1 && p >= 0x2D00 && p <= 0x2D05; }

static void handshake(tuh_xfer_t *x);
static bool control(uint8_t dev, uint8_t dir, uint8_t request, uint16_t index, void *buf, uint16_t len, uintptr_t step) {
    req = (tusb_control_request_t){.bmRequestType_bit = {.recipient = TUSB_REQ_RCPT_DEVICE, .type = TUSB_REQ_TYPE_VENDOR, .direction = dir}, .bRequest = request, .wIndex = index, .wLength = len};
    tuh_xfer_t x = {.daddr = dev, .ep_addr = 0, .setup = &req, .buffer = buf, .complete_cb = handshake, .user_data = step}; return tuh_control_xfer(&x);
}
static void handshake(tuh_xfer_t *x) {                                          // step 0: version read; 1 to 6: name sent; 7: started
    uint8_t dev = x->daddr; uintptr_t s = x->user_data; bool ok = x->result == XFER_RESULT_SUCCESS;
    if (s == 0 && (!ok || version == 0)) { usb_state = "phone has no accessory mode"; return; }
    if (!ok && s < 7) { usb_state = "accessory request refused"; return; }
    if (s < 6) ok = control(dev, TUSB_DIR_OUT, 52, s, (void *)NAMES[s], strlen(NAMES[s]) + 1, s + 1);
    else if (s == 6) ok = control(dev, TUSB_DIR_OUT, 53, 0, NULL, 0, 7);
    else { usb_state = "phone switching to accessory mode"; return; }
    if (!ok) usb_state = "accessory request failed";
}
void tuh_mount_cb(uint8_t dev) {
    if (is_accessory(dev)) { if (!aoa.open) usb_state = "accessory without data endpoints"; return; }
    usb_state = "asking the phone for accessory mode"; version = 0; if (!control(dev, TUSB_DIR_IN, 51, 0, &version, 2, 0)) usb_state = "accessory request failed";
}
void tuh_umount_cb(uint8_t dev) { (void)dev; if (usb_link == LINK_PHONE) usb_state = "phone connected, no data yet"; }

static bool aoa_init(void) { memset(&aoa, 0, sizeof aoa); return true; }
static bool aoa_open(uint8_t rhport, uint8_t dev, tusb_desc_interface_t const *d, uint16_t len) {
    (void)rhport; if (!is_accessory(dev) || aoa.dev || d->bInterfaceClass != 0xFF || d->bInterfaceSubClass != 0xFF) return false;       // subclass 0x42 would be the debug bridge
    uint8_t const *p = (uint8_t const *)d, *end = p + len; aoa.in = aoa.out = 0;
    for (p = tu_desc_next(p); p < end; p = tu_desc_next(p)) {
        if (tu_desc_len(p) == 0) return false;
        tusb_desc_endpoint_t const *e = (tusb_desc_endpoint_t const *)p;
        if (tu_desc_type(p) != TUSB_DESC_ENDPOINT || e->bmAttributes.xfer != TUSB_XFER_BULK) continue;
        if (!tuh_edpt_open(dev, e)) return false;
        if (tu_edpt_dir(e->bEndpointAddress) == TUSB_DIR_IN) aoa.in = e->bEndpointAddress; else aoa.out = e->bEndpointAddress;
    }
    if (!aoa.in || !aoa.out) return false;
    aoa.dev = dev; return true;
}
static bool aoa_config(uint8_t dev, uint8_t itf) { aoa.open = usbh_edpt_xfer(dev, aoa.in, in_buf, sizeof in_buf); aoa.sending = false; if (aoa.open) usb_state = "phone"; usbh_driver_set_config_complete(dev, itf); return aoa.open; }
static bool aoa_done(uint8_t dev, uint8_t ep, xfer_result_t r, uint32_t n) {
    if (dev != aoa.dev) return false;
    if (ep == aoa.out) { if (r == XFER_RESULT_SUCCESS) tx_tail += aoa.sent; aoa.sending = false; return true; }
    if (r == XFER_RESULT_SUCCESS) rx_bytes(in_buf, n);
    if (aoa.open && r != XFER_RESULT_STALLED) usbh_edpt_xfer(dev, aoa.in, in_buf, sizeof in_buf);
    return true;
}
static void aoa_close(uint8_t dev) { if (dev == aoa.dev) memset(&aoa, 0, sizeof aoa); }
static const usbh_class_driver_t DRIVER = {.name = "AOA", .init = aoa_init, .deinit = aoa_init, .open = aoa_open, .set_config = aoa_config, .xfer_cb = aoa_done, .close = aoa_close};
usbh_class_driver_t const *usbh_app_driver_get_cb(uint8_t *n) { *n = 1; return &DRIVER; }

// ---- computer: serial port
static const tusb_desc_device_t DEV = {.bLength = sizeof(tusb_desc_device_t), .bDescriptorType = TUSB_DESC_DEVICE, .bcdUSB = 0x0200, .bDeviceClass = TUSB_CLASS_MISC, .bDeviceSubClass = MISC_SUBCLASS_COMMON,
    .bDeviceProtocol = MISC_PROTOCOL_IAD, .bMaxPacketSize0 = 64, .idVendor = 0x2E8A, .idProduct = 0x000A, .bcdDevice = 0x0100, .iManufacturer = 1, .iProduct = 2, .iSerialNumber = 3, .bNumConfigurations = 1};    // Raspberry Pi's ids for a serial port made with their SDK
static const uint8_t CONF[] = {TUD_CONFIG_DESCRIPTOR(1, 2, 0, TUD_CONFIG_DESC_LEN + TUD_CDC_DESC_LEN, 0, 100), TUD_CDC_DESCRIPTOR(0, 0, 0x81, 8, 0x02, 0x82, 64)};
uint8_t const *tud_descriptor_device_cb(void) { return (uint8_t const *)&DEV; }
uint8_t const *tud_descriptor_configuration_cb(uint8_t i) { (void)i; return CONF; }
uint16_t const *tud_descriptor_string_cb(uint8_t i, uint16_t lang) {
    (void)lang; static uint16_t d[33]; const char *const S[] = {NULL, "muonTelescope", "Muon3 station", serial_no}; uint8_t n = 1;
    if (i == 0) d[1] = 0x0409; else { if (i > 3) return NULL; n = strlen(S[i]); for (uint8_t k = 0; k < n; k++) d[1 + k] = S[i][k]; }
    d[0] = TUSB_DESC_STRING << 8 | (2 * n + 2); return d;
}
static bool listening(void) { return usb_link == LINK_PHONE ? aoa.open : tud_cdc_connected(); }

// ---- role, from the CC lines. The 1.5 A pull-ups are released for 150 us per look, because they would lift the phone's 5.1k above a clean low
static bool phone_seen(void) {
    static const uint PB[2] = {PIN_PB1, PIN_PB2};
    for (int i = 0; i < 2; i++) gpio_set_dir(PB[i], false);
    busy_wait_us(150); bool low = !gpio_get(PIN_CC1) || !gpio_get(PIN_CC2);
    if (usb_link == LINK_PHONE) for (int i = 0; i < 2; i++) gpio_set_dir(PB[i], true);
    return low;
}
static void role(link_t to) {
    if (to == LINK_PHONE) { tud_deinit(0); usb_link = to; usb_state = "phone connected, no data yet"; tusb_rhport_init(0, &(tusb_rhport_init_t){.role = TUSB_ROLE_HOST, .speed = TUSB_SPEED_FULL}); gpio_put(PIN_PHONE_EN, 1); }
    else { gpio_put(PIN_PHONE_EN, 0); if (usb_link == LINK_PHONE) tuh_deinit(0); memset(&aoa, 0, sizeof aoa); usb_link = to; usb_state = "computer"; tusb_rhport_init(0, &(tusb_rhport_init_t){.role = TUSB_ROLE_DEVICE, .speed = TUSB_SPEED_FULL}); }
    tx_tail = tx_head;
}
void usb_init(const char *serial) {
    strncpy(serial_no, serial, sizeof serial_no - 1);
    for (int p = PIN_PHONE_EN; p <= PIN_PB2; p++) { gpio_init(p); gpio_disable_pulls(p); }
    gpio_put(PIN_PB1, 1); gpio_put(PIN_PB2, 1); gpio_put(PIN_PHONE_EN, 0); gpio_set_dir(PIN_PHONE_EN, true);
    role(LINK_COMPUTER);
}
void usb_task(void) {
    static uint32_t next, stable; uint32_t now = to_ms_since_boot(get_absolute_time());
    if ((int32_t)(now - next) >= 0) {                                           // every 100 ms; four equal looks change the role
        next = now + 100; bool phone = phone_seen(); if (phone == (usb_link == LINK_PHONE)) stable = 0; else if (++stable >= 4) { stable = 0; role(phone ? LINK_PHONE : LINK_COMPUTER); }
    }
    if (usb_link == LINK_PHONE) {
        tuh_task();
        if (aoa.open && !aoa.sending && tx_head != tx_tail) { aoa.sent = tx_peek(out_buf, sizeof out_buf); aoa.sending = usbh_edpt_xfer(aoa.dev, aoa.out, out_buf, aoa.sent); }
    } else {
        uint8_t b[64]; tud_task();
        while (tud_cdc_available()) rx_bytes(b, tud_cdc_read(b, sizeof b));
        uint32_t n = tud_cdc_write_available(); if (n > sizeof b) n = sizeof b;
        if (n && tud_cdc_connected() && (n = tx_peek(b, n))) { tx_tail += tud_cdc_write(b, n); tud_cdc_write_flush(); }
    }
}
