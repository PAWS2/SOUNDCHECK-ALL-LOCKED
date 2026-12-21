"""Sound Check 1.0 (build 1). Built by Darren Morgan. Copyright (c) 2026 Darren Morgan, PP Records UK. All rights reserved.
Double-click starter: asks the questions, then runs Sound Check."""
import sys, os, socket, struct, time
try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # Windows consoles are not UTF-8 by default
except Exception: pass
COMPUTER = "Mac" if sys.platform == "darwin" else "computer"

models = ("XR12", "XR16", "XR18", "X18", "MR12", "MR18")

def _osc(addr):
    a = addr.encode() + b"\0"; a += b"\0" * (-len(a) % 4); t = b",\0\0\0"; return a + t

def find_mixers(seconds=3.0):
    """Asks every X Air mixer on the network to say who it is."""
    found = {}
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1); s.bind(("", 0)); s.settimeout(0.2)
    targets = os.environ.get("SOUNDCHECK_DISCOVER", "255.255.255.255").split(",")
    try:
        p = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); p.connect(("10.255.255.255", 9)); ip = p.getsockname()[0]; p.close()
        if not ip.startswith(("127.", "169.254.")) and "SOUNDCHECK_DISCOVER" not in os.environ: targets.append(ip.rsplit(".", 1)[0] + ".255")
    except OSError: pass
    end, sent = time.time() + seconds, 0.0
    while time.time() < end:
        if time.time() - sent > 0.5:
            for t in targets:
                try: s.sendto(_osc("/xinfo"), (t, 10024))
                except OSError: pass
            sent = time.time()
        try: data, (src, _) = s.recvfrom(4096)
        except OSError: continue
        if not data.startswith(b"/xinfo"): continue
        try:
            def text(i):
                e = data.index(b"\0", i); return data[i:e].decode(errors="replace"), (e // 4 + 1) * 4
            _, i = text(0); tags, i = text(i); strs = []
            for t in tags[1:]:
                if t != "s": break
                v, i = text(i); strs.append(v)
        except ValueError: continue
        found[src] = {"ip": src, "name": strs[1] if len(strs) > 1 else "", "model": (strs[2] if len(strs) > 2 else "").upper()}
    s.close()
    return list(found.values())

print("No mixer to hand? Type  mic  to do a quick sound check with this "+COMPUTER+"'s microphone, or press Return for the demo.")
print("Type  find  to search the network for your mixer automatically.")
while True:
    ip = input("Mixer IP address (or find, or mic, or Return for demo): ").strip() or "demo"
    model = "XR18"
    if ip.lower() in ("find", "auto"):
        print("Searching for X Air mixers (3 seconds)...")
        found = find_mixers()
        if not found:
            print("No mixer answered. Check that the mixer is on and on the same Wi-Fi or network as this "+COMPUTER+". You can also type its IP address."); continue
        if len(found) == 1: pick = found[0]
        else:
            for i, d in enumerate(found, 1): print(f"  {i}. {d['name'] or d['model']}  {d['ip']}")
            n = input("Which one? Type its number: ").strip()
            pick = found[int(n) - 1] if n.isdigit() and 1 <= int(n) <= len(found) else found[0]
        ip, model = pick["ip"], pick["model"] if pick["model"] in models else ""
        print(f"Found {pick['name'] or pick['model']} at {ip}.")
    break
if ip not in ("demo", "mic"):
    while model not in models:
        model = input(f"Mixer model {', '.join(models)}: ").strip().upper()
phone = input("Show it on an iPad or iPhone too? Press Return for yes, or type n for no: ").strip().lower() not in ("n", "no")
sys.argv = ["soundcheck", ip, model] + (["--lan"] if phone else [])
print("Keep this window open. Close it to quit.")
import soundcheck
