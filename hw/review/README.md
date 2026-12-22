# Muon3 station Rev 0.1 DEV • pre-order review

**Hold the five-board assembly order.** The current files reproduce and the three detector channels match. The board can still put a USB pin outside its specification, lose control of the bias under a fault, or miss a pulse on a noisy tile. I would make one hardware revision before paying for assembly. No hardware files, production firmware or order were changed.

Reviewed 22 December 2026. Scope is the saved, modified working tree at base commit `0c58716`, [KiCad station](../kicad/station/), [generator](../kicad/circuit.py), firmware, simulations and [single-board order files](../out/tri/). See [file fingerprints](reviewed.sha256). The archived boards and older ESP32 studies have different circuitry. Relevant Claude project history and build notes informed the intended use, especially long-duration counting, Android charging/data, SWD access and later scale-up. I used the actual copper and source code to check those intentions.

The photos and owner confirmation settle the U.FL interface. J2–J4 pad 1 goes to SIG0–2, both sleeve pads on each jack go to its positive HVJ rail. Connector voltage qualification is deferred as requested. The short leads are for testing. The longer production leads need a final fit and noise check. The visible IH identifiers do not establish operating voltage or dark current.

## Release decisions

| Priority | What can go wrong | What to change or demonstrate |
|---|---|---|
| Before layout release | J9 can misidentify a cable, energize VBUS or drive CC above the GPIO limit | Use a proper Type-C controller with protected CC and VBUS interlocks. Keep an independent SWD service path. |
| Before layout release | The boost switch and rectifier lack demonstrated operating margin. F1 does not establish fault containment. | Qualify the drive, change D2 and provide hardware inhibit, controlled discharge and fault-current protection. |
| Before layout release | U9 violates the sensor land pattern | Restore the keepout and route SDA/SCL outside the body. |
| Before freezing the front end | A DC shift can make a noisy channel appear quiet | Bound actual sensor leakage at operating temperature or provide baseline tracking and sufficient adjustment. |
| Before applying tile bias | The requested sensor voltage and actual terminal voltage differ. Switching off can increase one channel temporarily. | Correct the bias definition and sequencing, reject infeasible plans and verify actual terminal voltages on dummy loads. |
| Before counting data | Gain calibration, partial stacks and data quality flags have gaps | Test offset, timing, missing inputs, noise, reset and overflow. Accept only valid exposure. |

## 1. PHONE and PC service share an incompatible CC circuit

[Wiring](../kicad/circuit.py#L64-L69) · [Role detection](../firmware/src/usb.c#L105-L135) · [Programming instructions](../firmware/README.md#L12-L29) · [Back silkscreen](../kicad/silk.py#L12)

* J9 has fixed 39 kΩ pull-ups to 3.3 V. PCC1 and PCC2 go directly to GPIO2 and GPIO4. In computer mode PB1/2 are high impedance. The documented A-to-C cable supplies a [56 kΩ pull-up to VBUS](https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf#page=77). At nominal voltages the unloaded CC voltage is `(5 × 39 + 3.3 × 56) / 95 = 3.998 V`. The [RP2040 electrical limits](https://pip-assets.raspberrypi.com/categories/814-rp2040/documents/RP-008371-DS-2-rp2040-datasheet.pdf#page=592) give IOVDD + 0.5 V absolute maximum, or 3.8 V here. Current is resistor-limited and real clamps and leakage affect the reading. This calculation establishes an out-of-spec design condition. It cannot establish damage. The instructions also allow VBUS before station power.
* The firmware releases the extra pull-ups for 150 µs and tests whether **either** CC is low. A phone's 5.1 kΩ Rd gives 0.382 V. A powered cable's approximately 1 kΩ Ra gives 0.082 V. Both look low. An electronically marked cable with the other end open can therefore trigger host mode after four samples, or keep power on after handset removal. U6 enables without checking existing VBUS. Rapid swaps can put sources in contention. J9 lacks Rd for normal USB-C computer attachment. See the [USB-IF attach states](https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf#page=152).
* J1 has two 5.1 kΩ sink resistors and no input current advertisement measurement. The design relies on a known 5 V, 3 A supply and cable. At 1.5 A the trace solver gives 44.3 + 8.9 = 53.2 mV positive-path drop. Using 63–80 mΩ for U6 gives about **4.83–4.85 V** at J9 from 5.00 V, or **4.58–4.60 V** from 4.75 V, before ground and cable losses. [Silergy's SY6280 data](https://www.silergy.com/download/downloadFile?ftype=note&id=4369&type=product#page=4) give typical 63 mΩ, the parts listing gives 80 mΩ. R11 gives a nominal 6800/3900 = 1.74 A limit. Test spread, inrush and stability at the advertised 1.5 A. Also check the SY6280's shutdown discharge path when an external host drives its output. The 120 Ω typical path would draw about 42 mA at 5 V if active.

**Change** the CC and VBUS interaction in hardware. A [TUSB320-family controller](https://www.ti.com/lit/ds/symlink/tusb320.pdf) is a starting point for evaluating role, Rd/Ra and VBUS detection. Verify reset defaults, power direction, reverse blocking, discharge, ESD and advertised current against the exact implementation. An alternative for a first experiment is a dedicated source-only phone port with proper attach logic, plus SWD and an independent service interface. Remove the A-to-C service instruction from the silk and guide until validated. Keep J9 disconnected on the existing design. J10 SWD can flash and debug the MCU. The current CLI still needs a working data transport.

## 2. Bias converter, shutdown and fault containment

[Boost and protection circuit](../kicad/circuit.py#L83-L107) · [Bias model](../sim/tri_bias.py) · [Limit model](../sim/tri_limit.py) · [Fuse model](../sim/tri_fuse.py)

**Q1 drive and D2 reverse stress.** U10 is a [TI MC34063A](https://www.ti.com/lit/ds/symlink/mc34063a.pdf). Its switch emitter drives the gate through 330 Ω with a 1 kΩ pull-down on the driver side. The simulated 2 Ω ideal switch and instant turn-off omit output swing, gate charge, turn-off tail, inductor saturation and switch-node ringing. [C78755, BSS123LT1G](https://www.onsemi.com/pdf/datasheet/bss123lt1-d.pdf#page=2) specifies 6 Ω maximum at 10 V drive. The actual gate gets less than 5 V. Threshold voltage gives no on-resistance guarantee. A modeled 94.5 V **raw rail** leaves 5.5 V to the 100 V drain limit before diode drop and ringing. The two 100 V reservoir capacitors also have little fault margin.

The [selected YONGYUTAI LL4148](https://atta.szlcsc.com/upload/public/pdf/source/20250113/14D6866EAFB8F43A6787CAFA34DC2A5D.pdf#page=1) has 75 V reverse and 100 V peak reverse ratings. With 83.7 V raw and the switching node resting near 5 V between bursts, D2 can see about **78.7 V sustained**, approaching raw during on-time. Change D2 to a fast rectifier with DC and transient margin, verify recovery, capacitance and leakage. [BAV21WS C22632](https://www.lcsc.com/product-detail/C22632.html) is a candidate to evaluate, with a different package and slower recovery. D3 on the low-voltage feedback input has a different duty. Select a switch and drive pair specified together at the available voltage, leave a provision for measured ringing suppression and add accessible raw, gate, drain and local return test points.

**F1 alone leaves a damaging fault plausible.** The [BHFUSE table, row BSMD0805-020-9V](../parts/C883102/datasheet.pdf#page=2) gives 0.20 A hold, 0.50 A trip and **20 ms at 8 A**. That time cannot be applied to 0.50 A. The normal fuse model is encouraging at 5.7–7.2 mA mean. The fault calculation keeps 2 Ω even for a shorted Q1 and rounds 0.495 A up to 0.50 A. With 5 V, R20 = 2.2 Ω, the model's 2.4 Ω winding and the two assumed F1 resistances, the initial steady electrical values before thermal response are

| Q1 condition | F1 = 0.5 Ω, current / R20 power | F1 = 3.5 Ω, current / R20 power |
|---|---|---|
| Hard short, 0 Ω | 0.980 A / 2.115 W | 0.617 A / 0.838 W |
| Simulation, 2 Ω | 0.704 A / 1.091 W | 0.495 A / 0.539 W |
| Illustrative partial conduction, 6 Ω | 0.450 A / 0.446 W | 0.355 A / 0.277 W |

These exceed [R20's 0.125 W continuous rating](https://www.lcsc.com/de/product-detail/C17521.html). [L1 C135260](https://www.lcsc.com/product-detail/Power-Inductors_SXN-Shun-Xiang-Nuo-Elec-SMNR4018-151MT_C135260.html) is listed at 42 mA rated and 310 mA saturation. A normal 136 mA peak is not an RMS measurement. Verify start-up and steady winding RMS. Use a current-limited, latching disconnect upstream of 5VB, or otherwise demonstrate clearing time and pulse energy within the actual R20, L1, Q1 and PCB limits across temperature. The existing model does not simulate thermal trip.

**Independent inhibit.** U18 compares HV_RAW with 3V3A through a divider. `tri_limit` starts precharged, uses a 12 µs response ramp and still turns the switch off during its “driver stuck” pulses, capped at 0.52 A. It does not bound a welded switch. It tests loss of 3V3A, while loss of digital 3V3 alone also removes the R33/D3 off bias and the PWM pull-up. With 5VB and 3V3A present the converter can then run toward its high setting. Provide a hardware default-off inhibit that survives controller reset and missing rails. Verify the limiter with minimum supply headroom and component spread. Its nominal 91 V threshold protects the converter only within these assumptions and cannot enforce a particular SiPM's limit.

**Switch-off can raise a trimmed channel.** [The 100 ms task](../firmware/src/main.c#L38-L48) zeros trim with boost disable. The trim filter can decay faster than stored rail voltage. I modeled an ideal boost disconnect, divider loads, the trim transistor, 0.3 µA per channel, two untrimmed channels and one near maximum trim. With 70.00 V shared, the trimmed jack starts at 64.56 V. The first 100 ms give

| Effective µF, raw / shared / each jack | Peak with immediate release | Rise | Rise retaining trim |
|---|---:|---:|---:|
| 0.44 / 0.40 / 0.10 | 67.24 V | 2.68 V | 0.00 V |
| 1.10 / 1.00 / 0.10 | 68.90 V | 4.33 V | 0.00 V |
| 0.20 / 0.20 / 0.04 | 65.36 V | 0.79 V | 0.00 V |

These are modeled jack voltages with the control rails alive. Actual avalanche current may limit the voltage and stress the sensor instead. Retain trim until measured HV is low enough, add controlled discharge for reset and loss of power, and check differential sensor voltage during every transition. See [shutdown test](station_checks.py).

## 3. What each sensor actually sees

[Bias plan and servo](../firmware/src/core.c#L18-L91) · [Threshold and trim drive](../firmware/src/analog.c) · [Real firmware cases](firmware_cases.c)

**Define Vop across the sensor.** The guide calls `vop25` the tile's operating voltage. R27/R28/R29 measure the shared HV rail ahead of the individual 47 kΩ feeds. The amplifier holds each anode near +1.5 V. For a bare SiPM at normal operating point,

`V(K−A) ≈ HV − trim drop − 47 kΩ × tile current − 1.5 V`

The documented `68.1, 67.9, 68.4` example at 25 °C gives **66.6, 66.4, 66.9 V** ideally, with another 47 mV lost per µA. A 1.5 V difference matters at the few volts of overbias discussed in the [sPHENIX detector study](https://lss.fnal.gov/archive/2017/pub/fermilab-pub-17-091-ppd.pdf#page=7). If the historic numbers already describe a station rail with this exact front end, document that convention. Otherwise derive the setpoint from the measured terminal voltage and Vbr at temperature. Do not blindly add 1.5 V. Include load and trim headroom in the range check. The raw maximum of 83.67 V must also cover the shared 10 kΩ drop. In the loaded 80 V run with two full trims and 10 µA per channel the shared rail reached 76.96 V.

**Reject unsafe settings before enabling.** The host tests link directly to `core.c`. The following cases expose gaps beyond its existing passing tests.

| Input or fault | Observed behavior | Mitigation |
|---|---|---|
| 65, 75, 75 V at 25 °C | Plan accepted with trim warning. The first channel gets 75 − 5.5 − 1.5 = 68 V ideally, 3 V above request. | Reject any out-of-range channel or trim saturation over the declared temperature range. Match tile groups. |
| All thermistors missing | The plan stays valid at an assumed 25 °C. With one missing it uses the other temperatures. | Inhibit automatic operation on invalid temperature, flag the full interval and allow explicitly supervised bench mode only. |
| Shared monitor reads 7.5% low | With the simplified plant and 68 V request, after 120 s the state is ON, reading 68.00 V with actual shared HV 73.51 V and ideal sensor 72.01 V. | Calibrate readback with an independent measurement. Bound correction against expected loading and protect against plausible nonzero sense errors. |
| One `vop25` left zero | Configuration stores successfully but the plan cannot enable. [Scan save](../firmware/src/main.c#L100-L116) requires all three fits to succeed. | Support an explicit active-channel mask for bench use. Unused jacks still become live on this PCB. Never enter invented tile voltages to bypass the check. |
| Changing `vop25` while running | [set_value](../firmware/src/main.c#L142-L155) accepts one channel at a time. Trims can change before the slow shared rail follows. | Stage and validate all three settings together with HV off, then ramp and requalify. Latch serious faults instead of repeatedly restarting. |

The normal counting flag in [end_minute](../firmware/src/main.c#L68-L82) can remain true with bias warnings. A deviation below the fault threshold can persist after settling. Check measured error continuously, require a fresh in-tolerance settling interval, and exclude all affected time from accumulated exposure.

## 4. Can a muon be detected and counted?

**DC leakage is the main unresolved tile dependency.** The 39 kΩ parallel 4.7 pF feedback is DC coupled. A steady 1 µA pushes the output down 39 mV, about eight nominal photoelectrons (p.e.). At 10 p.e. the nominal gap is 48.9 mV. A constant 1.25 µA consumes that gap before offsets and hysteresis. With about 135 mV maximum threshold range, preserving the whole 48.9 mV gap runs out of adjustment near 2.2 µA even if offset is tracked. `config_ok` accepts up to 60 p.e. while `thr_duty` silently clamps above about 27.6 at nominal gain.

I superposed a 36 p.e. pulse on a steady input current in the project's [ngspice front end](../sim/tri_afe.py), at VTH = 1.4511 V. The idealized op-amp contributes a small idle error even at zero current.

| Steady µA | Idle TIA V | HIT before / peak / after, V |
|---:|---:|---|
| 0 | 1.4985 | 0 / 3.3 / 0 |
| 0.30 | 1.4868 | 0 / 3.3 / 0 |
| 1.00 | 1.4595 | 0 / 3.3 / 0 |
| 1.50 | 1.4401 | 3.3 / 3.3 / 3.3 |
| 10.00 | 1.1089 | 3.3 / 3.3 / 3.3 |

**An already-high HIT yields no new edge.** A constant current is a stress case. Actual dark avalanches can instead drive high singles rates, chatter and dead time. The [existing dark simulation](../sim/tri_dark.py) subtracts the mean and uses a 450 ns accidental window. Neither assumption matches the fixed DC threshold and the modeled PIO window. A separate seeded 40 ms superposition test at 20 MHz using the ngspice 1 p.e. response, 4 ns bins and 10% geometric crosstalk gave a 31.78 mV mean shift and **12,937 fixed versus 91 mean-following crossings**. These numbers illustrate sensitivity. They cannot forecast field rates. The test excludes electronic noise, afterpulsing, comparator delay, sensor feedback and PIO losses.

Before fixing this front end for production, measure dark current, TIA baseline and singles on representative tiles at the intended differential bias and warmest operating point. For an uncompensated ±1 p.e. baseline budget, the current variation alone must stay under about 0.125 µA. If the population is unknown, provide per-channel baseline sensing or a slow DC cancellation path, adequate adjustment, stuck-high and stuck-low diagnostics, and independent test access. Recheck stability, noise and pulse charge after that change. Never infer low noise from a zero event rate alone.

**Calibration is sensitive to offset.** The local [C20613263 metadata](../parts/C20613263/part.json) points at an unrelated onsemi NCS2191x op-amp PDF. The [correct HGSEMI LMV7219M5/TR datasheet, pp. 2–5](https://atta.szlcsc.com/upload/public/pdf/source/20240202/F57A2784D560A47DC40D7A67BAC6D0A9.pdf#page=2) confirms U13/U15/U17 pins 1 OUT, 2 V−, 3 +IN, 4 −IN, 5 V+, which match the copper. At 2.7 V it lists 7 mV typical hysteresis and 6 mV maximum offset at 25 °C. The actual board uses 3.3 V. The [fit](../firmware/src/core.c) uses only a cosine term. For identical synthetic 4.89 mV periods the result was 4.96 at zero shift, 5.58 at +2 mV and rejected at −3 mV. Fit phase and spacing jointly, store an offset as well as a slope, reject ambiguous scans, and test with real dark staircases. Replace the cached reference.

**Timing.** The default `tri_afe.pulse` uses 30 mV, and its AND-gate coincidence experiment predates the PIO. At the actual nominal 48.9 mV setting, 10 p.e. gave no complete hit, 10.5 p.e. crossed at 142.1 ns and 36 p.e. at 39.9 ns. Simultaneous events then differ by 102.2 ns, just 1.8 ns inside the 104 ns always-accepted range tested by [tri_pio](../sim/tri_pio.py). Measure efficiency versus amplitude, relative timing, cable length, threshold and temperature before trusting the simulated 120 ns window. The common INJ path checks all three together and cannot establish individual timing skew or single-to-neighbor pickup.

## 5. Routed board and assembly

**Fix U9 before routing again.** [The generator](../kicad/make_pcb.py#L58) removes *all* footprint zones. The saved PCB has SDA, SCL and ground copper inside the 1.5 mm SHT40 body outside the pin lands. At board-relative (26.4, 40.6) mm, SDA traverses x = 26.157 and SCL runs diagonally from (26.541, 40.344) to (26.840, 40.643). This conflicts with [Sensirion `5, Fig. 17](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf#page=16) and can affect assembly or the shared I²C bus. No short is proven. Preserve other footprint rules, scope a track/via/pour keepout to the non-pad area and escape outward. Verify the filled top copper again. Leaving U9 unpopulated is a prototype fallback.

**Improve these routes in the same revision.** Findings use [exported polygons](layout_checks.py), including pours. They are margin concerns. Actual failure rates are unknown.

| Location | Measurement | Change |
|---|---|---|
| U1 ground | Within a 10 mm square around pad 57 only one via connects locally through the top copper, 2.87 mm from center. Pin 19 is TESTEN. | Add several short local paths to L2. Keep open holes clear of paste, or specify an approved filled-via process. Check exposed-pad paste coverage. |
| U4 flash | QD2 28.41 mm vs QCK 10.60 and QD0 8.24. The 26.64 mm bottom segment crosses 3V3 and 5V regions on L3. | Shorten the detour and keep clock and data over continuous return copper. Exercise flash reads, long erases, boot and logging under load. |
| Y1 | XIN 10.05 mm with two vias. C18 and C19 give 16.5 pF in series before stray capacitance for the 20 pF load crystal. | Shorten high-impedance routing. Check start margin and frequency on cold and warm starts. |
| J9 data | UDM/UDP 29.95/30.87 mm to the 27 Ω resistors, two vias each. PDM/PDP total copper 25.32/19.09 mm including branches, three vias each. | Put R9/R10 close to U1 and use a short paired route through U5 at J9 over a continuous reference. Branch totals do not measure end-to-end skew. |
| Mechanics | The nearest 3.2 mm radius boss clearances to courtyard rectangles are 0.275 mm at C22 and 0.375 mm at R36. No bottom pad intersects the modeled J10 clip. | Check printed tolerances, connector access, mounting hardware, light sealing, cable strain relief and the assembled lid. |

**Checks that passed**

* KiCad 10.0.6 ERC reported zero errors and 519 warnings. There were 316 missing library symbol checks, 199 footprint links, 3 off-grid items and one U8 SDO versus U2 OUT warning. The address strap is intentional for the MS part. DRC with refill, all track errors and parity gave zero errors, zero opens and zero footprint mismatches. Of 209 warnings, 199 were library checks, four silk edge clips, one silk over copper and five back silk overlaps. Improve the U1 marker and probe labels. Missing courtyard and footprint filter/type checks were among disabled checks.
* The board has 1,467 segments, 300 vias and 577 numbered pads. The approximate minimum via drill edge to SMD land is 0.1002 mm. The HV net group measures about 0.4005 mm to other copper on each layer, consistent with the 0.4 mm rule. This is a geometric check only. Assess insulation, contamination, touch access and the enclosure separately before public use.
* [Channel comparison](../kicad/check_cells.py) matched 187 items per channel with the intended shared bus endings. All SIG traces measure 10.54 mm on top, without vias. GPIO assignments agree with [board.h](../firmware/src/board.h) and the HIT edge counters use separate PWM slices from the drive outputs.
* Fresh export from a scratch copy reproduced BOM, CPL and board JSON byte for byte. All 12 single-board Gerber/drill archive members matched after ignoring creation timestamps. Archive integrity passed. The optional 10-up PCB passed error-level DRC and connectivity. All 1,840 panel placements matched the single-board transforms. This does not independently validate component orientation in the assembler's library.

**After the revision, ordering checklist**

1. Regenerate a single matched release from [station](../kicad/station/). Pin the modified and untracked source inputs, including `cell.py`, `cell.json`, `check_cells.py`, `silk.py` and `logo.json`. `hw/out/tri` is ignored and can contain older files. [route.sh](../kicad/route.sh) pipes failures through output filters without `pipefail`, and [panel.py](../kicad/panel.py#L75-L77) prints DRC results without enforcing them. Require independent ERC, parity and DRC exit codes before packaging.
2. For the planned five, use the new **single-board** Gerber ZIP, BOM and CPL together. Confirm 79 × 46 mm if unchanged, four layers F / GND / PWR / B, 1.6 mm, 0.3 mm vias, green, top assembly, Economic, Remove Mark. Keep the custom J1/J9 peg holes and plated 0.60 × 1.70 / 1.40 mm shell slots. Inspect paste and drill preview.
3. Current export has **184 unique placements, 54 order codes**, all named pad nets consistent with the generator. All 54 codes were listed Economic and stocked for five in the 22 Dec parts snapshot, before attrition. This is neither a reservation nor a live quote. Recheck availability and the revised count. Ensure U7 is selected. Keep C50385411 LIS2DW12TR-MS at U8. The ST variant has a different pinout. C2286 is **red** on D1/D7–D9 despite the green LED description.
4. Check the assembly preview against the pin-1 pads below, viewed from the top with J2–J4 above. Coordinates in mm are measured right/down from the upper left on this revision. CPL Y uses the opposite origin. Inspect the U7 pressure opening at the pin-4 corner, plus Q1–Q6, U5/U6, all LEDs and USB orientation. D2's band goes to HV_RAW.

| Reference | Pad 1 x, y | Reference | Pad 1 x, y |
|---|---|---|---|
| U1 | 41.94, 33.80 | U4 | 53.69, 40.51 |
| U7 | 33.75, 39.90 | U8 | 36.74, 40.25 |
| U9 | 25.70, 40.20 | U19 | 27.95, 33.55 |
| U10 | 62.12, 13.49 | D2 | 66.15, 5.90 |

J5 and J7 accept the same four-pin JST-SH housing. Mark the harnesses distinctly. J5 is NTC0 / NTC1 / NTC2 / GND, J7 is GND / 3V3 / SDA / SCL. The modeled [case route](../case/tri/render.py) gives optimistic bottom/middle/top lower bounds of 116 / 46 / 61 mm before bends and service slack. Test-fit the longer production harness. The bench leads do not block PCB release.

## 6. Simulation coverage and limits

| Evidence | Result and interpretation |
|---|---|
| Reran `tri_afe`, `tri_trim` | 4.89 mV per p.e., 176.19 mV at 36 p.e., 42.8 µV threshold ripple near 10 p.e., estimated noise 0.094 p.e., 5.67 V trim range. The cable delay sweep from 0.5 to 10 ns gives 4.92 to 4.45 mV per p.e. with a lumped model. The zero-hit 6/100/6 logic case has missing crossing measurements. The legacy bias deck is not the final 470 pF controller. |
| Reran `tri_bias`, `tri_limit`, `tri_fuse` | Raw target 53.07–83.67 V, simulated rail-only pickup below 0.002 p.e. in normal chip cases. Use the limit model for modeled faults. The free-running stress case in `tri_bias` omits that limiter. None verifies real startup, device stress or thermal trip. |
| Reran `tri_dark`, `tri_pio` | At 10 p.e. the baseline-subtracted model counted zero crossings in 6 s at 1 and 2 MHz. PIO effective window 119.7 ns, 0/2,100 wrong patterns in the 60 ns test, 99.919% edges captured at 3 kHz per channel and 97.396% at 100 kHz. Include dead time and DMA overflow in validation. |
| Reran `tri_traces`, `tri_thermal2d` | With 30 °C air and modeled 0.27 / 1.21 W, board maxima 35.4 / 54.4 °C. Higher-load U6/U2 junction estimates 77.6 / 73.1 °C. Compare against measured loss and actual enclosure air. `tri_thermal.py` has older part assignments and omits U6. |
| Reviewed stored pickup, RF and airflow | 0.14791 fF worst channel in the nominal pickup geometry implies about 0.28 p.e. for the modeled converter edge. The old ESP32 RF result cannot validate a nearby transmitting phone. Airflow files show mean rises 19.9 K vented and 27.7 K sealed versus 18.5 / 23 K in the guide. Check input power, geometry and convergence before combining temperatures. |
| Reviewed stored Geant4 results and [analysis](../../sim/geant4/scripts/run_stack3.py#L47-L51) | 111–181 selected optical events per shape. 40/80 summary rows have `eff3 > 1`, maximum 1.0084. Count accepted triples **within** the truth selection in the numerator. In the tile 01, 75 mm, no-roof, 10 p.e. case, C01 = 109.39, C12 = 110.12 and C012 = 61.68 per minute. The adjacent union is 157.82/min after removing duplicate triples. This ideal yield omits the measured bias, discriminator and PIO efficiencies still needed. |
| Reran host C and Python client tests, inspected [emulator](../firmware/test/emulate.mts) | 316/316 C checks passed and pseudo-terminal client tests passed. No fresh Pico SDK build, emulator run, phone enumeration or physical bench test. Synthetic comparator and CC states cannot validate the analog behavior. |

## 7. First-article acceptance sequence

1. **Unpowered.** Photograph both sides. Inspect pin 1s, USB legs, U1 exposed-pad assembly and solder bridges. Verify continuity and isolation of power rails, each center and both HV sleeve tabs. Use a protected fixture, suitable rated differential probes and current-limited power. Never place an earth-referenced scope ground on a bias sleeve. Disconnect power and measure discharge on HV_RAW, HV and every HVJ before touching or changing connections.
2. **Logic only.** Leave tiles and J9 disconnected, isolate the boost feed for initial checks and power from J1. Verify 3V3, 3V3A, 1V1, VREF near 1.5 V, RUN and default-off behavior. J10 pins 1–6 are VTref / SWDIO / RUN / SWCLK / GND / NC. Verify cable mapping with the Debug Probe. Check repeated cold starts, flash ID, readback and logging across reset. Confirm I²C at 0x76, 0x44, 0x19 and 0x53. Verify each NTC channel with a 10 kΩ standard and open/short tests.
3. **No tiles, no bias.** Use a validated service link or diagnostic build for the pulse test. The nominal 1 pF × 0.30 V injection is about 8 p.e., below the default 10 p.e. threshold. Sweep through it. Require a low idle HIT, one edge per pulse at a suitable threshold, return to idle and correct patterns. Test each input independently and in delayed pairs with a calibrated fixture.
4. **Dummy loads only.** On the revised protected board, log raw, shared, all sleeve voltages, anode reference, VGS, VDS, winding current and temperature from cold start. Sweep load, trim and supply. Check shutdown, reset, brownout, missing rails and sensor failures. Use controlled, energy-limited fault emulation. Require no unintended enable, no excursion beyond component or tile limits, demonstrated fault clearing and verified discharge. Do not short a live converter to test F1.
5. **USB on the revised design.** Use a Type-C analyzer and dummy load first. Test open, Ra only, Rd both ways, pre-powered VBUS, unplug, rapid swaps, resets and worst supported cable. Require no unintended VBUS drive, backfeed or out-of-range GPIO. Then test real PC service and Android accessory data while charging, including reconnects.
6. **Real tiles last.** Confirm each sensor's Vbr, operating overvoltage, safe current and temperature coefficient. Measure actual K−A, dark current, gain and baseline versus temperature. Check the coincidence plateau and time-shifted accidental rate, compare boost and phone quiet/active, then soak with the case closed. Verify no unflagged count loss, clipping, temperature excursions, flash corruption or false valid minutes. Do this before authorizing a larger run.

## Reproduce the review

Run from the repository root with the exported files present. Use KiCad 10, Python 3.9+, ngspice, a C compiler, Shapely 2 and NumPy/SciPy for the optional noise run. The report's [recorded output](results.txt) captures the extra tests. These are diagnostic experiments, so a zero script exit status can still show a design failure.

```sh
shasum -a 256 -c hw/review/reviewed.sha256
work=$(mktemp -d)
station=hw/kicad/station/station
kicad-cli sch erc --severity-all -o "$work/erc.txt" "$station.kicad_sch"
kicad-cli pcb drc --refill-zones --all-track-errors --schematic-parity --severity-all -o "$work/drc.txt" "$station.kicad_pcb"
kicad-cli pcb drc --refill-zones --severity-error --exit-code-violations -o "$work/panel.txt" hw/out/tri/panel_kicad/panel.kicad_pcb
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 -B hw/kicad/check_cells.py
python3 -B hw/review/layout_checks.py
python3 -B hw/review/station_checks.py --panel --noise
cc -O2 -Wall -Wextra -Ihw/firmware/src hw/review/firmware_cases.c hw/firmware/src/core.c -lm -o "$work/cases"
"$work/cases"
cc -O2 -Wall -Wextra -Ihw/firmware/src hw/firmware/test/test_core.c hw/firmware/src/core.c -lm -o "$work/core"
"$work/core"
python3 -B hw/firmware/test/test_client.py
```

Run the original `hw/sim/tri_*.py` studies individually in a scratch copy containing the export. They write generated files. The reviewed checks and manifest apply to this snapshot only. Refill, re-export, inspect the assembler's preview and repeat verification after changes.
