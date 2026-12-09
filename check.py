import json
import os
import re
import urllib.request

URL = ("https://www.playstation.com/fr-fr/accessories/dualsense-wireless-controller/"
       "buy-now/product/grand-theft-auto-vi-black-limited-edition/")

WEBHOOK = os.environ["DISCORD_WEBHOOK"]
MANUEL = os.environ.get("MANUEL") == "true"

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
        discord(f"⚠️ Test manuel : impossible de lire la page PlayStation ({e}).")
    raise SystemExit(0)

# La page est bien celle du produit (évite les fausses alertes si la page est incomplète)
page_ok = "grand-theft-auto-vi" in html and "mfeCtaMain" in html

# Signal 1 : les données du produit passent en stock
en_stock = re.search(r"schema\.org/(InStock|LimitedAvailability|PreOrder|BackOrder|OnlineOnly)",
                     html)

# Signal 2 : texte du bouton d'achat
m = re.search(r'mfeCtaMain#offer0#finalPrice"[^>]*>(.*?)</span>', html, re.S)
bouton = re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else None
bouton_indispo = bool(bouton) and re.search(r"non\s+disponible|indisponible|[ée]puis", bouton, re.I)

print("page_ok:", page_ok, "| en_stock:", bool(en_stock), "| bouton:", bouton)

if page_ok and en_stock:
    discord(f"🚨 **DualSense GTA VI DISPO !** Fonce : {URL}")
elif page_ok and bouton and not bouton_indispo:
    discord(f"🚨 **Le bouton a changé, probablement DISPO !** Texte : « {bouton} ». Fonce : {URL}")
elif MANUEL:
    discord(f"✅ Test OK. Page lue ({len(html)} octets), produit reconnu : {page_ok}. "
            f"Bouton : « {bouton} ». Toujours indisponible.")
