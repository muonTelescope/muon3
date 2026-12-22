#!/usr/bin/env python3
"""Talk to a Muon3 station from a computer (macOS or Linux, Python 3.8+, no packages needed).
Connect the port marked PHONE with a USB-A to USB-C cable, and power the board from its other port.

  muon3.py status                       settings and state
  muon3.py live                         one line per second and per minute; Ctrl-C stops
  muon3.py download out.csv             the stored minutes; run it again to add only the new ones
  muon3.py setup 68.1 67.9 68.4         operating voltage of tiles 0, 1, 2 at 25 C, from their labels; - for a missing tile
  muon3.py bias on|off
  muon3.py pulse                        test pulses: amplifier heights and threefold coincidences, needs no tile
  muon3.py scan [--save]                size of one photoelectron, in the dark with the bias on
  muon3.py set KEY VALUE [TILE]         label, vop25, present, mv_pe, thr_pe, trim_vbe, tc, autostart, hv_measured
Add --port /dev/... if the station is not found by itself. The clock is set on every connection."""
import csv, glob, json, os, select, sys, termios, time, tty

class Station:
    def __init__(s, port=None):
        ports = [port] if port else sorted(glob.glob("/dev/cu.usbmodem*") + glob.glob("/dev/serial/by-id/*Muon3*") or glob.glob("/dev/ttyACM*"))
        if not ports: sys.exit("No station found. Is it powered, and connected with a USB-A to USB-C cable?")
        if len(ports) > 1: sys.exit("Several serial ports: choose one with --port\n  " + "\n  ".join(ports))
        s.f = os.open(ports[0], os.O_RDWR | os.O_NOCTTY); tty.setraw(s.f, termios.TCSANOW); s.buf, s.id = b"", 0; s.ask("time", epoch=int(time.time()))
    def line(s, timeout):
        end = time.time() + timeout
        while b"\n" not in s.buf:
            left = end - time.time()
            if left <= 0 or not select.select([s.f], [], [], left)[0]: return None
            data = os.read(s.f, 65536)
            if not data: sys.exit("The station disconnected.")
            s.buf += data
        raw, s.buf = s.buf.split(b"\n", 1)
        try: return json.loads(raw)
        except ValueError: return {}                    # a line cut off by connecting halfway
    def send(s, op, **kw): s.id += 1; os.write(s.f, (json.dumps(dict(id=s.id, op=op, **kw)) + "\n").encode())
    def wait(s, test, timeout, what):
        end = time.time() + timeout
        while time.time() < end:
            m = s.line(end - time.time())
            if m and test(m): return m
        sys.exit(f"No answer from the station ({what}).")
    def ask(s, op, **kw):
        s.send(op, **kw); r = s.wait(lambda m: m.get("type") == "reply" and m.get("id") == s.id, 5, op)
        if not r.get("ok"): sys.exit(f"{op}: {r.get('error', 'refused')}")
        return r

def download(st, path):
    old, head = {}, None
    if os.path.exists(path):
        with open(path, newline="") as f:
            rows = list(csv.reader(f))
        if rows: head, old = rows[0], {tuple(r) for r in rows[1:]}
    span = st.ask("log"); st.send("read"); new, bad = [], 0
    while True:
        m = st.wait(lambda m: m.get("type") in ("header", "row", "end"), 10, "read")
        if m["type"] == "end": break
        if m["type"] == "header":
            h = m["csv"].split(",")
            if head and h != head: sys.exit(f"{path} has other columns. Choose a new file name.")
            new_head = h
        elif m["csv"] is None: bad += 1
        else:
            r = tuple(m["csv"].split(","))
            if r not in old: new.append(r)
        if m["type"] == "row" and m["index"] % 2000 == 0: print(f"\r{m['index'] - span['first']} of {span['next'] - span['first']}", end="", file=sys.stderr)
    if new or not old:
        with open(path, "a", newline="") as f:
            w = csv.writer(f)
            if not head and span["next"]: w.writerow(new_head)
            w.writerows(new)
    print(f"\r{len(new)} new minutes added to {path}, {len(old)} were there already" + (f", {bad} unreadable" if bad else ""))

def main(a):
    port = None; save = "--save" in a; a = [x for x in a if x != "--save"]
    if "--port" in a: i = a.index("--port"); port = a[i + 1]; del a[i:i + 2]
    if not a or a[0] in ("-h", "--help"): print(__doc__); return
    op, a = a[0], a[1:]; need = dict(download=1, setup=3, bias=1, set=2)
    if op not in ("status", "live", "download", "setup", "bias", "pulse", "scan", "set") or len(a) < need.get(op, 0): sys.exit(__doc__)
    st = Station(port)
    if op == "status": print(json.dumps(st.ask("status"), indent=1))
    elif op == "live":
        while True:
            m = st.line(5)
            if m: print(json.dumps(m))
    elif op == "download": download(st, a[0])
    elif op == "setup": volts = [None if v == "-" else float(v) for v in a[:3]]; [(st.ask("set", key="present", tile=i, value=1), st.ask("set", key="vop25", tile=i, value=v)) for i, v in enumerate(volts) if v is not None]; [st.ask("set", key="present", tile=i, value=0) for i, v in enumerate(volts) if v is None]; print("Stored.")
    elif op == "bias": st.ask("hv", on=int(a[0] == "on")); print("Bias " + ("starting: it ramps for about half a minute, then settles for 30 s." if a[0] == "on" else "off."))
    elif op == "pulse": st.ask("pulse"); print(json.dumps(st.wait(lambda m: m.get("type") == "pulse_result", 60, "pulse")))
    elif op == "scan": st.ask("scan", save=int(save)); print("Scanning..."); print(json.dumps(st.wait(lambda m: m.get("type") == "scan_result", 900, "scan")))
    elif op == "set": st.ask("set", key=a[0], value=a[1] if a[0] == "label" else float(a[1]), **({"tile": int(a[2])} if len(a) > 2 else {})); print("Stored.")
if __name__ == "__main__":
    try: main(sys.argv[1:])
    except KeyboardInterrupt: pass
