"""Publishes the public "Try it" page for Sound Check Pro at soundcheck.pprecords.co.uk.

RELEASE DAY: when Google has approved the app, change no to yes on the next line, then press Commit changes.
The button changes from "Tell me when it's out" to "Get it on Google Play".
"""
ON_SALE = "no"

import os, sys, zipfile
out = sys.argv[1] if len(sys.argv) > 1 else "site"
os.makedirs(out, exist_ok=True)
with zipfile.ZipFile("try-it.zip") as z:
    z.extractall(out)
p = os.path.join(out, "index.html")
page = open(p, encoding="utf-8").read()
assert page.count('data-on-sale="no"') == 1
state = "yes" if ON_SALE.strip().lower() == "yes" else "no"
open(p, "w", encoding="utf-8").write(page.replace('data-on-sale="no"', f'data-on-sale="{state}"'))

# The old phone page saved itself on people's phones. This clears it, so they get the new page.
open(os.path.join(out, "sw.js"), "w").write("""self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.map(x=>caches.delete(x)))).then(()=>self.registration.unregister()).then(()=>self.clients.matchAll({type:'window'})).then(l=>l.forEach(c=>c.navigate(c.url)))));
""")
# Old links to /demo/ go to the new page. The publishing steps copy this file to /demo/.
open("SoundCheck-Demo.html", "w", encoding="utf-8").write('<!doctype html><meta charset="utf-8"><title>Sound Check Pro</title><link rel="canonical" href="https://soundcheck.pprecords.co.uk/"><meta http-equiv="refresh" content="0;url=../"><p><a href="../">Try Sound Check Pro</a></p>')
print("built", out, "on sale:", state)
