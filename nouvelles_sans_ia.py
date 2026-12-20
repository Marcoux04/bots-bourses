"""Version sans IA : rassemble les titres du jour de 100 compagnies dans nouvelles.csv
et estime un ton (-1, 0, 1) avec des mots-clés. Estimation grossière, à vérifier."""
import csv
import datetime as dt
import re
import sys
import time

import yfinance as yf

SORTIE = "nouvelles.csv"
COMPAGNIES = {
    "GMIN.TO": "G Mining",
    "AEM.TO": "Agnico Eagle",
    "ABX.TO": "Barrick",
    "WPM.TO": "Wheaton",
    "FNV.TO": "Franco-Nevada",
    "K.TO": "Kinross",
    "LUG.TO": "Lundin Gold",
    "PAAS.TO": "Pan American Silver",
    "AGI.TO": "Alamos",
    "EQX.TO": "Equinox Gold",
    "EDV.TO": "Endeavour",
    "IMG.TO": "IAMGOLD",
    "BTO.TO": "B2Gold",
    "ELD.TO": "Eldorado",
    "OR.TO": "OR Royalties",
    "TXG.TO": "Torex",
    "DPM.TO": "DPM Metals",
    "TECK-B.TO": "Teck",
    "FM.TO": "First Quantum",
    "IVN.TO": "Ivanhoe",
    "LUN.TO": "Lundin Mining",
    "HBM.TO": "Hudbay",
    "CS.TO": "Capstone Copper",
    "CCO.TO": "Cameco",
    "NTR.TO": "Nutrien",
    "CNQ.TO": "Canadian Natural",
    "SU.TO": "Suncor",
    "CVE.TO": "Cenovus",
    "IMO.TO": "Imperial Oil",
    "TOU.TO": "Tourmaline",
    "WCP.TO": "Whitecap",
    "ENB.TO": "Enbridge",
    "TRP.TO": "TC Energy",
    "PPL.TO": "Pembina",
    "KEY.TO": "Keyera",
    "PEY.TO": "Peyto",
    "TVE.TO": "Tamarack Valley",
    "BTE.TO": "Baytex",
    "ATH.TO": "Athabasca Oil",
    "NVA.TO": "NuVista",
    "POU.TO": "Paramount",
    "FRU.TO": "Freehold",
    "TPZ.TO": "Topaz",
    "PSK.TO": "PrairieSky",
    "XOM": "Exxon Mobil",
    "CVX": "Chevron",
    "COP": "ConocoPhillips",
    "EOG": "EOG Resources",
    "OXY": "Occidental",
    "SLB": "SLB",
    "SHOP.TO": "Shopify",
    "CSU.TO": "Constellation Software",
    "GIB-A.TO": "CGI",
    "OTEX.TO": "OpenText",
    "DSG.TO": "Descartes",
    "KXS.TO": "Kinaxis",
    "CLS.TO": "Celestica",
    "BB.TO": "BlackBerry",
    "LSPD.TO": "Lightspeed",
    "DCBO.TO": "Docebo",
    "MSFT": "Microsoft",
    "AAPL": "Apple",
    "NVDA": "Nvidia",
    "GOOGL": "Alphabet",
    "AMZN": "Amazon",
    "META": "Meta",
    "AVGO": "Broadcom",
    "AMD": "AMD",
    "TSM": "TSMC",
    "ASML": "ASML",
    "ORCL": "Oracle",
    "CRM": "Salesforce",
    "ADBE": "Adobe",
    "MU": "Micron",
    "PLTR": "Palantir",
    "RY.TO": "Banque Royale",
    "TD.TO": "Banque TD",
    "BMO.TO": "BMO",
    "BNS.TO": "Scotia",
    "CM.TO": "CIBC",
    "NA.TO": "Banque Nationale",
    "EQB.TO": "EQB",
    "MFC.TO": "Manuvie",
    "SLF.TO": "Sun Life",
    "GWO.TO": "Great-West",
    "IAG.TO": "iA Groupe financier",
    "IFC.TO": "Intact",
    "FFH.TO": "Fairfax",
    "DFY.TO": "Definity",
    "BN.TO": "Brookfield",
    "BAM.TO": "Brookfield Asset Mgmt",
    "POW.TO": "Power Corporation",
    "IGM.TO": "IGM",
    "X.TO": "Groupe TMX",
    "JPM": "JPMorgan",
    "BAC": "Bank of America",
    "GS": "Goldman Sachs",
    "MS": "Morgan Stanley",
    "V": "Visa",
    "MA": "Mastercard",
    "LMT": "Lockheed Martin",
    "RTX": "RTX",
    "NOC": "Northrop Grumman",
    "GD": "General Dynamics",
    "LHX": "L3Harris",
    "HII": "Huntington Ingalls",
    "LDOS": "Leidos",
    "BAH": "Booz Allen Hamilton",
    "TXT": "Textron",
    "HWM": "Howmet Aerospace",
    "TDG": "TransDigm",
    "CW": "Curtiss-Wright",
    "BWXT": "BWX Technologies",
    "CACI": "CACI International",
    "KTOS": "Kratos Defense",
    "AVAV": "AeroVironment",
    "MRCY": "Mercury Systems",
    "DRS": "Leonardo DRS",
    "RKLB": "Rocket Lab",
    "SAIC": "SAIC",
    "CAE.TO": "CAE",
    "MDA.TO": "MDA Space",
    "MAL.TO": "Magellan Aerospace",
    "CGY.TO": "Calian",
    "BBD-B.TO": "Bombardier",
}

POSITIFS = r"beat|beats|surge|surges|soar|soars|jump|jumps|rally|rallies|record|upgrade|upgrades|upgraded|raises|raised|growth|profit|gains|strong|outperform|dividend increase|buyback|approval|approved|wins|win"
NEGATIFS = r"miss|misses|missed|plunge|plunges|falls|fall|drop|drops|slump|downgrade|downgrades|downgraded|loss|losses|lawsuit|probe|recall|layoffs|warning|warns|weak|decline|declines|halts|halt|fraud|investigation|investigate|cuts? (?:forecast|outlook|guidance)|lowers? (?:forecast|outlook|guidance)"
RE_POS = re.compile(rf"(?<!\bno )(?<!\bnot )\b(?:{POSITIFS})\b", re.I)
RE_NEG = re.compile(rf"(?<!\bno )(?<!\bnot )\b(?:{NEGATIFS})\b", re.I)

maintenant = dt.datetime.now(dt.timezone.utc)
depuis = maintenant - dt.timedelta(hours=72 if maintenant.weekday() == 0 else 36)


def articles(symbole):
    trouves = []
    for item in yf.Ticker(symbole).news or []:
        c = item.get("content") or {}
        date = c.get("pubDate")
        url = (c.get("canonicalUrl") or {}).get("url", "")
        if date and c.get("title") and dt.datetime.fromisoformat(date.replace("Z", "+00:00")) >= depuis:
            trouves.append((c["title"], url))
    return trouves[:5]


def ton(titres):
    score = sum(len(RE_POS.findall(t)) - len(RE_NEG.findall(t)) for t in titres)
    return 1 if score > 0 else -1 if score < 0 else 0


lignes, echecs = [], []
for symbole in COMPAGNIES:
    try:
        liste = articles(symbole)
        if liste:
            titres = [t for t, _ in liste]
            resume = " | ".join(titres)[:600]
            url, t = liste[0][1], ton(titres)
        else:
            resume, url, t = "Aucune nouvelle récente trouvée.", "", 0
    except Exception as e:
        print(f"{symbole} : {e}")
        echecs.append(symbole)
        resume, url, t = "Collecte impossible aujourd'hui.", "", ""
    lignes.append([symbole, maintenant.date().isoformat(), resume, url, t])
    time.sleep(1)

if len(echecs) > len(COMPAGNIES) / 2:
    sys.exit(f"{len(echecs)} échecs : nouvelles.csv non modifié.")

with open(SORTIE, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Symbole", "Date", "Résumé quotidien", "Source (lien)", "Ton (-1, 0, 1)"])
    w.writerows(lignes)
print(f"Terminé : {len(lignes) - len(echecs)} réussites, {len(echecs)} échecs.")
