// Pins of the station board (hw/kicad/circuit.py)
#pragma once
enum {
    PIN_LED = 0,                                // low = lit
    PIN_LED_TILE0 = 20, PIN_LED_TILE1 = 22, PIN_LED_TILE2 = 24,   // low = lit: this tile took part in a coincidence
    PIN_PHONE_EN = 1, PIN_CC1 = 2, PIN_PB1 = 3, PIN_CC2 = 4, PIN_PB2 = 5,
    PIN_GATE0 = 6,                              // 6, 7, 8: PIO gates, nothing connected
    PIN_HV_EN = 9, PIN_TRIM0 = 10, PIN_TRIM1 = 11, PIN_HV_PWM = 12, PIN_TRIM2 = 13, PIN_INJ = 14,
    PIN_THR2 = 15, PIN_THR0 = 16, PIN_THR1 = 17, PIN_SDA = 18, PIN_SCL = 19, PIN_HIT1 = 21, PIN_HIT0 = 23, PIN_HIT2 = 25,
    ADC_HV = 0, ADC_NTC0 = 1
};
