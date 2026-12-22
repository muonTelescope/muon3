#include "hw.h"
#include "board.h"
#include "hardware/adc.h"
#include "hardware/gpio.h"
#include "hardware/pwm.h"

#define THR_TOP 4095u                           // 30.5 kHz
#define HV_TOP 6399u                            // 19.5 kHz, as simulated in sim/tri_bias.py
static const uint THR[NCH] = {PIN_THR0, PIN_THR1, PIN_THR2}, TRIM[NCH] = {PIN_TRIM0, PIN_TRIM1, PIN_TRIM2};

static void pwm_pin(uint pin, uint top, float duty) {
    uint s = pwm_gpio_to_slice_num(pin) & 7; pwm_set_wrap(s, top); pwm_set_gpio_level(pin, (uint)(duty * (top + 1) + .5f)); pwm_set_enabled(s, true); gpio_set_function(pin, GPIO_FUNC_PWM);
}
void analog_threshold(int ch, float d) { pwm_set_gpio_level(THR[ch], (uint)(d * (THR_TOP + 1) + .5f)); }
void analog_trim(int ch, float d) { pwm_set_gpio_level(TRIM[ch], (uint)(d * (HV_TOP + 1) + .5f)); }
void analog_trim_hold(bool hold) { for (int i = 0; i < NCH; i++) gpio_set_oeover(TRIM[i], hold ? GPIO_OVERRIDE_LOW : GPIO_OVERRIDE_NORMAL); }
void analog_bias(bool on, float d) { pwm_set_gpio_level(PIN_HV_PWM, (uint)(d * (HV_TOP + 1) + .5f)); gpio_put(PIN_HV_EN, on); }
void analog_init(void) {
    gpio_init(PIN_HV_EN); gpio_put(PIN_HV_EN, 0); gpio_set_dir(PIN_HV_EN, true);
    gpio_init(PIN_INJ); gpio_put(PIN_INJ, 0); gpio_set_dir(PIN_INJ, true);
    pwm_pin(PIN_HV_PWM, HV_TOP, 1);             // lowest voltage
    for (int i = 0; i < NCH; i++) { gpio_disable_pulls(TRIM[i]); pwm_pin(TRIM[i], HV_TOP, 0); pwm_pin(THR[i], THR_TOP, 0); }        // thresholds start at their highest
    adc_init(); for (int i = 0; i < 4; i++) adc_gpio_init(26 + i);
}
float analog_adc(int in) { adc_select_input(in); uint32_t s = 0; for (int i = 0; i < 64; i++) s += adc_read(); return s / 64.f; }
