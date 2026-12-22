// Rev 0.1 review cases. Link against the actual host-testable firmware core.
// The static plant assumes perfect regulation, no dark current, and ideal trim.
#include "core.h"
#include <math.h>
#include <stdio.h>

static void run_plan(float a, float b, float c, float temp) {
    config_t cfg;
    config_default(&cfg);
    cfg.vop25[0] = a;
    cfg.vop25[1] = b;
    cfg.vop25[2] = c;
    config_seal(&cfg);
    const float ts[NCH] = {temp, temp, temp};
    bias_plan_t p = bias_plan(&cfg, ts);
    printf("Vop %.2f %.2f %.2f, T %.1f C, config_ok %d, plan_ok %d, warnings %u, HV %.2f",
           a, b, c, temp, config_ok(&cfg), p.ok, (unsigned)p.warn, p.hv);
    if (p.ok) {
        printf(", ideal K-A");
        for (int i = 0; i < NCH; ++i) printf(" %.2f", p.hv - p.drop[i] - 1.5);
    }
    puts("");
}

int main(void) {
    run_plan(68.1, 67.9, 68.4, 25);
    run_plan(68.1, 67.9, 0, 25);
    run_plan(68.1, 67.9, 68.4, NAN);
    run_plan(65, 75, 75, 25);
    run_plan(70, 70, 70, 30);

    // Same 40 ms scan as the host test, with deterministic expected counts.
    // Shift the entire rate curve without changing its periodicity.
    puts("True step 4.89 mV, net horizontal shift (mV) -> firmware result (mV, 0 = rejected)");
    for (int j = -8; j <= 8; ++j) {
        float shift = j * 0.5f, mv[140], hz[140];
        int n = 0;
        for (float x = 2; x <= 40; x += 0.35f) {
            double rate = 0;
            for (int k = 1; k < 12; ++k)
                rate += 1e6 * pow(.2, k-1) * .8 * .5 * erfc((x - shift - k*4.89)/.5/sqrt(2));
            mv[n] = x;
            hz[n++] = rate * .04 < 25 ? 0 : (float)rate;
        }
        printf("%+.1f -> %.3f\n", shift, staircase_mv_pe(mv, hz, n));
    }
    // A plausible divider fault that still returns a nonzero, in-range reading.
    config_t cfg;
    config_default(&cfg);
    for (int i = 0; i < NCH; ++i) cfg.vop25[i] = 68;
    bias_plan_t p = bias_plan(&cfg, (float[]){25,25,25});
    bias_t bias;
    bias_init(&bias);
    bias_request(&bias, true);
    float hv = 0;
    for (int i = 0; i < 1200; ++i) {
        bias_step(&bias, &p, hv * .925f, 100);
        hv = bias_enabled(&bias) ? hv_from_duty(bias.duty) / (1 + 1e4f/2.075e6f) : 0;
    }
    printf("7.5%% low readback after 120 s: state %s, reported %.2f V, actual HV %.2f V, ideal K-A %.2f V\n",
           BIAS_NAME[bias.state], bias.meas, hv, hv - 1.5);
    return 0;
}
