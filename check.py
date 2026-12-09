import json
import os
import re
import urllib.request

URL = ("https://www.playstation.com/fr-fr/accessories/dualsense-wireless-controller/"
       "buy-now/product/grand-theft-auto-vi-black-limited-edition/")

WEBHOOK = os.environ["DISCORD_WEBHOOK"]
MANUEL = os.environ.get("MANUEL") == "true"

INDISPO = [r"non\s+disponible", r"indisponible", r"[ée]puis[ée]", r"rupture\s+de\s+stock",
           r"out\s*of\s*stock", r"OutOfStock", r"SoldOut", r"bient[oô]t\s+disponible"]
DISPO = [r"InStock", r"ajouter\s+au\s+panier", r"add\s+to\s+(cart|basket)",
         r"acheter\s+maintenant"]

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
    "Accept-Language": "fr-FR,fr;q=0.9",
}


def discord(msg):
    req = urllib.request.Request(
        WEBHOOK, data=json.dumps({"content": msg}).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "stock-alert/1.0"})
    urllib.request.urlopen(req, timeout=15).read()


try:
    req = urllib.request.Request(URL, headers=HEADERS)
    html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", errors="ignore")
except Exception as e:
    print("Erreur de lecture :", e)
    if MANUEL:
        discord(f"⚠️ Test manuel : impossible de lire la page PlayStation ({e}). "
                "Le site bloque peut-être GitHub.")
    raise SystemExit(0)

dispo = [p for p in DISPO if re.search(p, html, re.I)]
indispo = [p for p in INDISPO if re.search(p, html, re.I)]
print("dispo:", dispo, "| indispo:", indispo, "| taille:", len(html))

if dispo and not indispo:
    discord(f"🚨 **DualSense GTA VI semble DISPO !** Fonce : {URL}")
elif MANUEL:
    discord(f"✅ Test OK. Page lue ({len(html)} octets), toujours indisponible. "
            f"Signaux trouvés : {indispo or 'aucun'}")
