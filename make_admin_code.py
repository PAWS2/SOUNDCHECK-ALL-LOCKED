#!/usr/bin/env python3
"""Makes a new Sound Check admin or gift code.
Run:  python3 make_admin_code.py "Name or reason"
It prints the code (give it to the person, keep it private) and ONE line to paste into
soundcheck.py inside ADMIN_CODES = { ... }. Only the fingerprint goes in the app, never the code.
Sound Check version 1.0 (build 1). Built by Darren Morgan. Copyright (c) 2026 Darren Morgan, PP Records UK."""
import secrets, hashlib, re, sys
label = " ".join(sys.argv[1:]).strip() or "Gift code"
alpha = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
raw = "".join(secrets.choice(alpha) for _ in range(16))
code = "SCA-" + "-".join(raw[i:i+4] for i in range(0, 16, 4))
h = hashlib.sha256(("soundcheck-admin|" + re.sub(r"[^A-Z0-9]", "", code.upper())).encode()).hexdigest()
print("CODE (keep private):  " + code)
print("\nPaste this line inside ADMIN_CODES in soundcheck.py:\n")
print('    "%s": "%s",' % (h, label.replace('"', "'")))
