"""Sound Check 1.0 (build 1). Built by Darren Morgan. Copyright (c) 2026 Darren Morgan, PP Records UK. All rights reserved.
Double-click starter: asks the questions, then runs Sound Check."""
import sys, os, re, json, socket, struct, subprocess, time
try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # Windows consoles are not UTF-8 by default
except Exception: pass
COMPUTER = "Mac" if sys.platform == "darwin" else "computer"

models = ("XR12", "XR16", "XR18", "X18", "MR12", "MR18")
REVISION = "R12"
TITLE = "Sound Check (" + REVISION + ")"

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


# ---------- the start menu (boxes on the screen, nothing to type in Terminal) ----------
M_DEMO = "Demo - try it with no mixer"
M_MIC = "Microphone only - check the sound in this room"
M_FIND = "Find my mixer automatically"
M_IP = "Type my mixer's IP address"
LAST = os.path.join(os.path.expanduser("~"), "SoundCheck", "last_start.json")

def load_last():
    try:
        with open(LAST) as f: return json.load(f)
    except Exception: return {}

def save_last(**kw):
    try:
        os.makedirs(os.path.dirname(LAST), exist_ok=True)
        d = load_last(); d.update(kw)
        with open(LAST, "w") as f: json.dump(d, f)
    except Exception: pass

def _q(text):
    """A piece of text as an AppleScript expression (new lines become 'return')."""
    return " & return & ".join('"' + p.replace("\\", "\\\\").replace('"', '\\"') + '"' for p in text.split("\n"))

def _osa(script):
    """Runs one AppleScript command. Returns (exit code, output, error)."""
    r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()

class Cancelled(Exception): pass
class NoBoxes(Exception): pass

def _run(script):
    try: code, out, err = _osa(script)
    except OSError as e: raise NoBoxes(str(e))
    if code != 0:
        if "-128" in err or "canceled" in err.lower(): raise Cancelled()
        raise NoBoxes(err or "osascript failed")
    return out

def box_list(prompt, items, default=None, ok="Continue", cancel="Quit"):
    lst = "{" + ", ".join(_q(i) for i in items) + "}"
    d = " default items {" + _q(default) + "}" if default in items else ""
    out = _run(f'choose from list {lst} with title {_q(TITLE)} with prompt {_q(prompt)}{d} OK button name {_q(ok)} cancel button name {_q(cancel)}')
    if out in ("", "false"): raise Cancelled()
    return out

def box_ask(text, buttons, default, answer=None, cancel=None):
    """Returns (button pressed, text typed)."""
    sc = f'display dialog {_q(text)} with title {_q(TITLE)} with icon note buttons {{{", ".join(_q(b) for b in buttons)}}} default button {_q(default)}'
    if cancel: sc += f' cancel button {_q(cancel)}'
    if answer is not None: sc += f' default answer {_q(answer)}'
    out = _run(sc)
    m = re.match(r"button returned:(.*?)(?:, text returned:(.*))?$", out, re.S)
    if not m: raise NoBoxes("unexpected answer: " + out)
    return m.group(1), (m.group(2) or "").strip()

def good_ip(t):
    p = t.split(".")
    return len(p) == 4 and all(x.isdigit() and 0 <= int(x) <= 255 and len(x) <= 3 for x in p)

def menu():
    """Asks with boxes. Returns (ip, model, phone). Raises Cancelled to quit, NoBoxes if boxes are not possible."""
    last = load_last()
    while True:
        mode = box_list("How do you want to start?\n\nNo mixer to hand? Pick Demo or Microphone only.", [M_DEMO, M_MIC, M_FIND, M_IP],
                        default=last.get("mode") if last.get("mode") in (M_DEMO, M_MIC, M_FIND, M_IP) else M_DEMO, ok="Next")
        ip, model = None, "XR18"
        if mode == M_DEMO: ip = "demo"
        elif mode == M_MIC: ip = "mic"
        elif mode == M_FIND:
            while True:
                print("Searching for X Air mixers (3 seconds)...")
                found = find_mixers()
                if found: break
                b, _ = box_ask("No mixer answered.\n\nCheck that the mixer is on, and on the same Wi-Fi or network as this " + COMPUTER + ".", ["Back", "Try again"], "Try again")
                if b == "Back": break
            if not found: continue
            if len(found) == 1: pick = found[0]
            else:
                names = [f"{d['name'] or d['model']}  {d['ip']}" for d in found]
                try: pick = found[names.index(box_list("Which mixer?", names, ok="Next", cancel="Back"))]
                except Cancelled: continue
            ip, model = pick["ip"], (pick["model"] if pick["model"] in models else "")
            print(f"Found {pick['name'] or pick['model']} at {ip}.")
        else:
            model = ""
            text = last.get("ip") or "192.168."
            while True:
                b, text = box_ask("Type the mixer's IP address.\n\nYou can see it on the mixer, or in the X Air Edit app, under Setup > Network.", ["Back", "Next"], "Next", answer=text)
                if b == "Back": break
                if good_ip(text): ip = text; break
                text = text or "192.168."
                box_ask("That does not look like an IP address.\n\nIt is four numbers with dots, for example 192.168.1.50.", ["OK"], "OK")
            if not ip: continue
        if ip not in ("demo", "mic") and model not in models:
            try: model = box_list("Which mixer model is it?", list(models), default=last.get("model") if last.get("model") in models else "XR18", ok="Next", cancel="Back")
            except Cancelled: continue
        break
    b, _ = box_ask("Show Sound Check on an iPad or iPhone too?\n\nThey must be on the same Wi-Fi as this " + COMPUTER + ".", ["No", "Yes"], "Yes")
    save_last(mode=mode, ip=ip if ip not in ("demo", "mic") else last.get("ip", ""), model=model if ip not in ("demo", "mic") else last.get("model", ""))
    return ip, model, b == "Yes"

# ---------- the old way: typing in the window (used when boxes are not possible) ----------
def ask_text():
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
        elif ip not in ("demo", "mic"): model = ""
        break
    if ip not in ("demo", "mic"):
        while model not in models:
            model = input(f"Mixer model {', '.join(models)}: ").strip().upper()
    phone = input("Show it on an iPad or iPhone too? Press Return for yes, or type n for no: ").strip().lower() not in ("n", "no")
    return ip, model, phone

def main():
    ip = None
    # Boxes on a Mac when a person is sitting at it. The build test feeds answers by pipe, so it uses the typed way.
    if sys.platform == "darwin" and sys.stdin.isatty() and not os.environ.get("SOUNDCHECK_TEXT"):
        print("Sound Check " + REVISION + ". A box is about to appear asking how to start. If you cannot see it, look for it in the Dock or press Cmd+Tab.")
        try: ip, model, phone = menu()
        except Cancelled: print("Closed. Goodbye."); sys.exit(0)
        except NoBoxes as e: print("Could not show the start boxes (" + str(e)[:80] + "). Using the typed questions instead."); ip = None
    if ip is None: ip, model, phone = ask_text()
    sys.argv = ["soundcheck", ip, model] + (["--lan"] if phone else [])
    print("Keep this window open. Close it to quit.")
    import soundcheck

if __name__ == "__main__": main()
