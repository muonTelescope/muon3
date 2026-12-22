"""3-channel board: rail IR drop and crosstalk screen into the TIA inputs, from the routed copper (reuses bench_traces.py).
Run where ngspice is installed: python3 sim/tri_traces.py  -> out/tri/sim/traces.json"""
import json, os
os.environ["BOARD"] = "tri"
import bench_traces as S
S.LOADS.clear(); S.LOADS.update({   # peak amps per load [EST: datasheet typ/max, ESP32-S3 Wi-Fi TX burst]
    "5V": {"source": ["J1"], "C6186": 0.60, "C485517": 0.012, "C100023": 0.14},
    "3V3": {"source": ["U3"], "C2913204": 0.50, "C393941": 0.10, "C6053": 0.002, "C5362283": 0.001, "C189624": 0.001, "C2757850": 0.001},
    "3V3A": {"source": [next(p["ref"] for p in S.B["parts"] if p["lcsc"] == "C485517")], "C157721": 0.0028, "C20613263": 0.0011, "C478093": 0.0008}})
S.AGGR.update({"C0": 3.3, "C12": 3.3, "SD_": 3.3, "SCL": 3.3, "SDA": 3.3, "GNSS_": 3.3, "NTC": 0.0, "INJ": 3.3, "HV_PWM": 3.3, "HV_CT": 0.5, "HV_IPK": 0.3})
S.INJ_NODE_PF = S.inj_node_pf() - 1.0          # three channels, not four
if __name__ == "__main__":
    res = {"ir": {n: S.ir_drop(n) for n in S.LOADS}, "xtalk": S.xtalk()}
    json.dump(res, open(os.path.join(S.OUT, "traces.json"), "w"), indent=1)
    for n, r in res["ir"].items(): print(n, {k: f"{v*1e3:.1f} mV" for k, v in r["drop_V"].items()}, "hottest", r["hottest"][0] if r["hottest"] else "")
    print("INJ_D node pF", round(S.INJ_NODE_PF, 2)); print("total length SIG", {n: round(sum(S.math.dist(t["a"], t["b"]) for t in S.B["tracks"] if t["net"] == n), 1) for n in ("SIG0", "SIG1", "SIG2")})
    for r in res["xtalk"][:16]: print(r["victim"], "<-", r["aggressor"], r["Cm_fF"], "fF", r["swing_V"], "V", r["pe"], "pe", r["where"])
