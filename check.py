import json
import os
import re
import time
import urllib.request

BASE = ("https://www.playstation.com/fr-fr/accessories/dualsense-wireless-controller/"
        "buy-now/product/")

PRODUITS = {
    "noire": BASE + "grand-theft-auto-vi-black-limited-edition/",
    "blanche": BASE + "grand-theft-auto-vi-white-limited-edition/",
}

WEBHOOK = os.environ["DISCORD_WEBHOOK"]
MANUEL = os.environ.get("MANUEL") == "true"

DUREE_TOTALE = 270   # secondes de surveillance par exécution (environ 4 min 30)
INTERVALLE = 60      # une vérification par minute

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


def verifier(nom, url):
    """Retourne True si une alerte a été envoyée pour ce produit."""
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", errors="ignore")
    except Exception as e:
        print(nom, "| erreur de lecture :", e)
        if MANUEL:
            discord(f"⚠️ Test manuel ({nom}) : impossible de lire la page ({e}).")
        return False

    page_ok = "grand-theft-auto-vi" in html and "mfeCtaMain" in html

    en_stock = re.search(
        r"schema\.org/(InStock|LimitedAvailability|PreOrder|BackOrder|OnlineOnly)", html)

    m = re.search(r'mfeCtaMain#offer0#finalPrice"[^>]*>(.*?)</span>', html, re.S)
    bouton = re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else None
    bouton_indispo = bool(bouton) and re.search(
        r"non\s+disponible|indisponible|[ée]puis", bouton, re.I)

    print(time.strftime("%H:%M:%S"), nom, "| page_ok:", page_ok,
          "| en_stock:", bool(en_stock), "| bouton:", bouton)

    if page_ok and en_stock:
        discord(f"🚨 **DualSense GTA VI {nom.upper()} DISPO !** Fonce : {url}")
        return True
    if page_ok and bouton and not bouton_indispo:
        discord(f"🚨 **Manette {nom.upper()} : le bouton a changé, probablement DISPO !** "
                f"Texte : « {bouton} ». Fonce : {url}")
        return True
    if MANUEL:
        discord(f"✅ Test OK ({nom}). Page lue ({len(html)} octets), produit reconnu : "
                f"{page_ok}. Bouton : « {bouton} ». Toujours indisponible.")
    return False


def tour(deja_alertes):
    for nom, url in PRODUITS.items():
        if nom not in deja_alertes and verifier(nom, url):
            deja_alertes.add(nom)


alertes = set()
if MANUEL:
    tour(alertes)
else:
    fin = time.time() + DUREE_TOTALE
    while True:
        tour(alertes)
        if len(alertes) == len(PRODUITS):
            break
        if time.time() + INTERVALLE > fin:
            break
        time.sleep(INTERVALLE)
