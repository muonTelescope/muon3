"""Runs ../muon3.py against a pretend station on a pseudo-terminal."""
import json, os, pty, subprocess, sys, tempfile, threading, tty
H = os.path.dirname(os.path.abspath(__file__)); a, b = pty.openpty(); tty.setraw(b); rows = [["1", "x"], ["2", "y"]]; got = []
def serve():
    buf = b""
    while True:
        try: buf += os.read(a, 4096)
        except OSError: return
        while b"\n" in buf:
            l, buf = buf.split(b"\n", 1); m = json.loads(l); got.append(m); say = lambda o: os.write(a, (json.dumps(o) + "\n").encode()); say({"type": "live"})
            bad = m["op"] == "set" and m.get("value") == 95.0; say({"type": "reply", "id": m["id"], "ok": not bad, "first": 0, "next": len(rows), **({"error": "value out of range"} if bad else {})})
            if m["op"] == "read":
                say({"type": "header", "csv": "n,v"}); [say({"type": "row", "index": i, "csv": ",".join(r)}) for i, r in enumerate(rows)]; say({"type": "row", "index": 9, "csv": None}); say({"type": "end", "next": len(rows)})
threading.Thread(target=serve, daemon=True).start()
run = lambda *q: subprocess.run([sys.executable, H + "/../muon3.py", "--port", os.ttyname(b), *q], capture_output=True, text=True, timeout=20)
f = tempfile.mkdtemp() + "/o.csv"; r = run("download", f); assert "2 new" in r.stdout and "1 unreadable" in r.stdout, r
assert open(f).read().split() == ["n,v", "1,x", "2,y"]; rows.append(["3", "z"]); r = run("download", f); assert "1 new" in r.stdout, r; assert open(f).read().split() == ["n,v", "1,x", "2,y", "3,z"]
r = run("setup", "68", "69", "66.5"); assert r.returncode == 0 and [m["value"] for m in got if m.get("key") == "vop25"] == [68, 69, 66.5], r
got.clear(); r = run("setup", "68", "-", "66.5"); assert r.returncode == 0 and [(m["key"], m["tile"], m["value"]) for m in got if m["op"] == "set"] == [("present", 0, 1), ("vop25", 0, 68), ("present", 2, 1), ("vop25", 2, 66.5), ("present", 1, 0)], (r, got)
r = run("set", "vop25", "95", "0"); assert r.returncode and "out of range" in r.stderr, r; r = run("set", "label", "Lab 3"); assert got[-1]["value"] == "Lab 3"; print("client: all checks passed")
