#!/usr/bin/env python3
"""Ortsseiten „Abriss & Rückbau in <Ort>“ aus amtlichen Zahlen erzeugen.

Liest src/ortsdaten.json (Destatis-Gemeindeverzeichnis 31.12.2025, Zensus 2022, Hamburger Stadtteil-Profile 2024)
und schreibt für jeden Ort ohne eigene, von Hand geschriebene Seite:
  - src/content/<slug>.json  (Texte aus den Zahlen des Ortes: Bauweise, Baujahre, Landesbauordnung, Lage, Nachbarorte)
  - src/ortsseiten.json      (Liste der erzeugten Seiten für build.py; "im_index" steuert noindex)
Von Hand geschriebene Seiten werden nie überschrieben. Aufruf: python3 src/gen_ortsseiten.py
Keine erfundenen Angaben: Zahlen nur aus ortsdaten.json, Regeln nur mit Paragraf, Leistungen wie auf der Website.
"""
import hashlib
import json
import re
from pathlib import Path

SRC = Path(__file__).resolve().parent
CONTENT = SRC / "content"
OD = json.loads((SRC / "ortsdaten.json").read_text(encoding="utf-8"))
LISTE = SRC / "ortsseiten.json"

# ---------- kleine Helfer ----------


def wahl(slug, key, optionen):
    """Feste, aber je Ort andere Auswahl (gleiches Ergebnis bei jedem Lauf)."""
    h = int(hashlib.md5(f"{slug}|{key}".encode()).hexdigest(), 16)
    return optionen[h % len(optionen)]


def zahl(n):
    return f"{round(n):,}".replace(",", ".")


def pz(x):
    """Prozent ohne Nachkomma, als Wort: '62 Prozent'."""
    return f"{round(x)} Prozent"


def aufzaehlung(teile, und="und"):
    teile = [t for t in teile if t]
    if len(teile) <= 1:
        return "".join(teile)
    return ", ".join(teile[:-1]) + f" {und} " + teile[-1]


def gross(s):
    return s[:1].upper() + s[1:]


def anteil_satz(s):
    """Anteil in Prozent als Bruch in Worten, vorsichtig gerundet."""
    if s >= 50:
        return "mehr als die Hälfte der Gebäude hat"
    for grenze, wort in ((33, "dritte"), (25, "vierte"), (20, "fünfte")):
        if s >= grenze:
            return f"etwa jedes {wort} Gebäude hat"
    return f"{round(s)} Prozent der Gebäude haben"


def link(slug, text):
    return f'<a href="{slug}.html">{text}</a>'


def ext(url, text):
    return f'<a href="{url}" rel="noopener">{text}</a>'


def kreis_dativ(kreis):
    if kreis.startswith(("Kreis ", "Landkreis ")):
        return "im " + kreis
    if kreis.startswith("Hansestadt"):
        return "in der " + kreis
    return "in " + kreis


ART_NOM = {"Gemeinde": "eine Gemeinde", "Stadt": "eine Stadt", "Hansestadt": "eine Hansestadt",
           "Flecken": "ein Flecken", "Klosterflecken": "ein Klosterflecken"}
ART_GEN = {"Gemeinde": "der Gemeinde", "Stadt": "der Stadt", "Hansestadt": "der Hansestadt",
           "Flecken": "des Fleckens", "Klosterflecken": "des Klosterfleckens"}
ART_ZU = {"Gemeinde": "zur Gemeinde", "Stadt": "zur Stadt", "Hansestadt": "zur Hansestadt",
          "Flecken": "zum Flecken", "Klosterflecken": "zum Klosterflecken"}
PERIODE = ["vor 1919", "zwischen 1919 und 1949", "in den 1950er-Jahren", "in den 1960er-Jahren", "in den 1970er-Jahren",
           "in den 1980er-Jahren", "in den 1990er-Jahren", "zwischen 2000 und 2009", "zwischen 2010 und 2015", "seit 2016"]
JAHRZEHNT = ["älter als Baujahr 1919", "aus den 1920er- bis 1940er-Jahren", "aus den 1950er-Jahren", "aus den 1960er-Jahren",
             "aus den 1970er-Jahren", "aus den 1980er-Jahren"]

Q_LBO_SH = "https://gesetze.co/SH/LBO/61"
Q_NBAUO = "https://gesetze.co/NI/NBauO/60"
Q_LBAUO_MV = "https://gesetze.co/MV/LBauO%20M-V/61"
Q_HBAUO = "https://gesetze.co/HH/HBauO/61"
Q_5A = "https://www.gesetze-im-internet.de/gefstoffv_2010/__5a.html"
Q_ASBEST = "https://www.verbraucherzentrale.de/wissen/umwelt-haushalt/wohnen/asbest-gefaehrlich-und-immer-noch-aktuell-48383"
Q_GEWABF = "https://www.gesetze-im-internet.de/gewabfv_2017/__8.html"
Q_BNATSCHG = "https://www.gesetze-im-internet.de/bnatschg_2009/__44.html"

QUELLEN_GEM = [
    {"title": "Destatis: Gemeindeverzeichnis, Gebietsstand 31.12.2025 (Fläche, Bevölkerung 31.12.2025, PLZ, Mittelpunkt)",
     "url": "https://www.destatis.de/DE/Themen/Laender-Regionen/Regionales/Gemeindeverzeichnis/Administrativ/Archiv/GVAuszugJ/31122025_Auszug_GV.xlsx?__blob=publicationFile&v=2"},
    {"title": "Zensus 2022: Regionaltabelle Gebäude und Wohnungen, Stichtag 15.05.2022 (Baujahr, Bauweise, Wohnungen je Gebäude, Leerstandsgrund)",
     "url": "https://www.destatis.de/static/DE/zensus/gitterdaten/Regionaltabelle_Gebaeude_Wohnungen.xlsx"},
]
QUELLEN_HH = [{"title": "Statistikamt Nord: Hamburger Stadtteil-Profile, Berichtsjahr 2024",
               "url": "https://www.statistik-nord.de/fileadmin/user_upload/Stadtteilprofile2025.xlsx"}]
QUELLEN_RECHT = {
    "Schleswig-Holstein": {"title": "§ 61 Abs. 3 LBO Schleswig-Holstein (Beseitigung von Anlagen)", "url": Q_LBO_SH},
    "Niedersachsen": {"title": "§ 60 NBauO (verfahrensfreier Abbruch, Abbruchanzeige)", "url": Q_NBAUO},
    "Mecklenburg-Vorpommern": {"title": "§ 61 Abs. 3 LBauO M-V (Beseitigung von Anlagen)", "url": Q_LBAUO_MV},
    "Hamburg": {"title": "§ 61 HBauO und Anlage (verfahrensfreie Beseitigung)", "url": Q_HBAUO},
}
QUELLEN_ALLG = [{"title": "§ 5a GefStoffV (Informationspflichten des Veranlassers)", "url": Q_5A},
                {"title": "Verbraucherzentrale: Asbest – gefährlich und immer noch aktuell (Verbot 1993, Fundorte)", "url": Q_ASBEST},
                {"title": "§ 8 GewAbfV (Getrennthaltung von Bau- und Abbruchabfällen)", "url": Q_GEWABF}]


# ---------- Kennzahlen eines Ortes ----------
def kennzahlen(d):
    g = d["gebiete"][0]
    z = g.get("zensus") or {}
    k = {"ew": g.get("ew"), "G": z.get("gebaeude"), "W": z.get("wohnungen"), "L": z.get("leer_abriss") or 0}
    bj = z.get("baujahr")
    if bj:
        s = sum(bj)
        k.update(p90=100 * sum(bj[:6]) / s, p49=100 * sum(bj[:2]) / s, p00=100 * sum(bj[7:]) / s,
                 top=max(range(10), key=lambda i: bj[i]), bj=bj)
    ty = z.get("typ")
    if ty and sum(ty):
        s = sum(ty)
        k.update(pf=100 * ty[0] / s, pd=100 * ty[1] / s, pr=100 * ty[2] / s)
    wz = z.get("wz")
    if wz and sum(wz):
        k["p12"] = 100 * (wz[0] + wz[1]) / sum(wz)
    k["laendlich"] = k.get("pf", 0) >= 70
    k["reihe"] = k.get("pr", 0) >= 15 or k.get("pd", 0) >= 20
    k["mfh"] = k.get("p12", 100) <= 80
    k["dorf"] = g.get("verst") == "gering besiedelt"
    return k


def bauweise_text(k):
    if "pf" not in k:
        return ""
    teile = [f"{pz(k['pf'])} davon frei stehende Häuser"]
    if k["pr"] >= 8:
        teile.append(f"{pz(k['pr'])} Reihenhäuser")
    if k["pd"] >= 8:
        teile.append(f"{pz(k['pd'])} Doppelhaushälften")
    return ", " + aufzaehlung(teile)


# ---------- Textbausteine Umland (Gemeinde, Ortsteil) ----------
def verwaltung_satz(d):
    v = d.get("verwaltung")
    if not v:
        return ""
    return f" und gehört zum {v}" if v.startswith("Amt ") else f" und gehört zur {v}"


def s_einleitung(slug, d, k):
    ort, kreis = d["name"], d["kreis"]
    bw = bauweise_text(k)
    if d["typ"] == "ortsteil":
        gem = f"{ART_ZU.get(d['gemeinde_art'], 'zur Gemeinde')} {d['gemeinde']}"
        v = d.get("verwaltung")
        vk = f" ({v})" if v else ""
        p1 = wahl(slug, "ein", [
            f"{ort} gehört {gem}{vk} {kreis_dativ(kreis)}. Für die ganze Gemeinde zählte der Zensus 2022 {zahl(k['G'])} Gebäude mit Wohnraum{bw}.",
            f"{ort} liegt {kreis_dativ(kreis)} und gehört {gem}{vk}. In der ganzen Gemeinde stehen laut Zensus 2022 {zahl(k['G'])} Gebäude mit Wohnraum{bw}.",
            f"Der Ort {ort} ist Teil {ART_GEN.get(d['gemeinde_art'], 'der Gemeinde')} {d['gemeinde']}{vk} {kreis_dativ(kreis)}. Der Zensus 2022 zählte in der ganzen Gemeinde {zahl(k['G'])} Gebäude mit Wohnraum{bw}.",
        ])
    else:
        art = ART_NOM.get(d["gemeinde_art"], "eine Gemeinde")
        ew = f" mit {zahl(k['ew'])} Einwohnern" if k.get("ew") else ""
        p1 = wahl(slug, "ein", [
            f"{ort} ist {art} {kreis_dativ(kreis)}{verwaltung_satz(d)}. Laut Zensus 2022 stehen hier {zahl(k['G'])} Gebäude mit Wohnraum{bw}.",
            f"{gross(kreis_dativ(kreis))} liegt {ort}, {art}{ew}. Der Zensus 2022 zählte {zahl(k['G'])} Gebäude mit Wohnraum{bw}.",
            f"{ort} {kreis_dativ(kreis)} hat {zahl(k['ew'])} Einwohner und {zahl(k['G'])} Gebäude mit Wohnraum (Zensus 2022){bw}."
            if k.get("ew") else
            f"{ort} ist {art} {kreis_dativ(kreis)}. Laut Zensus 2022 stehen hier {zahl(k['G'])} Gebäude mit Wohnraum{bw}.",
        ])
    teile = [f"<p>{p1}</p>"]
    if k["laendlich"]:
        teile.append("<p>" + wahl(slug, "land", [
            f"Auf Grundstücken mit frei stehenden Häusern geht es beim Abriss meist um Nebengebäude: Garage, Carport, Schuppen, Gartenhaus oder einen alten Anbau. Das übernehmen wir als {link('kleinabriss-hamburg', 'Kleinabriss')}.",
            f"Wo frei stehende Häuser überwiegen, stehen auf vielen Grundstücken Garagen, Schuppen, Carports oder Gartenhäuser, die irgendwann weg sollen. Solche Nebengebäude reißen wir als {link('kleinabriss-hamburg', 'Kleinabriss')} ab.",
            f"Bei frei stehenden Häusern reißen wir vor allem ab, was neben dem Haus steht: Garage, Carport, Schuppen, Gartenhaus oder Anbau ({link('kleinabriss-hamburg', 'Kleinabriss')}).",
        ]) + " Fehlt eine Zufahrt, zerlegen wir von Hand und tragen das Material heraus.</p>")
        if k["dorf"]:
            teile.append("<p>" + wahl(slug, "dorf", [
                f"Auch alte {link('scheune-abreissen-hamburg', 'Scheunen, Ställe und Schuppen')} auf Hofstellen reißen wir ab. Fledermäuse und Vogelnester sind dabei nach {ext(Q_BNATSCHG, '§ 44 Bundesnaturschutzgesetz')} geschützt, deshalb sehen wir vorher nach.",
                f"Steht auf dem Hof eine {link('scheune-abreissen-hamburg', 'Scheune oder ein Stall')}, der nicht mehr gebraucht wird, reißen wir auch den ab. Vorher prüfen wir auf Nester und Fledermäuse, die nach {ext(Q_BNATSCHG, '§ 44 Bundesnaturschutzgesetz')} geschützt sind.",
            ]) + "</p>")
    if k["reihe"]:
        teile.append("<p>" + wahl(slug, "reihe", [
            f"In Reihen- und Doppelhäusern teilen sich Nachbarn eine Wand. Hier geht es oft um den Rückbau innen: Bad, Küche, Bodenbeläge und nichttragende Wände ({link('innenabbruch-hamburg', 'Innenabbruch')}). Eine tragende Wand öffnen wir nur mit Statiker ({link('wanddurchbruch-hamburg', 'Wanddurchbruch')}).",
            f"Bei Reihen- und Doppelhäusern bauen wir meist innen zurück, etwa Bäder, Küchen, Böden und leichte Trennwände ({link('innenabbruch-hamburg', 'Innenabbruch')}). Soll eine tragende Wand weg, plant das ein Statiker mit ({link('wanddurchbruch-hamburg', 'Wanddurchbruch')}).",
        ]) + "</p>")
    if k["mfh"] and "p12" in k:
        teile.append("<p>" + wahl(slug, "mfh", [
            f"{pz(100 - k['p12'])} der Gebäude haben drei oder mehr Wohnungen. Für Vermieter und {link('hausverwaltung-gewerbe-hamburg', 'Hausverwaltungen')} {link('entkernung-hamburg', 'entkernen')} wir Wohnungen vor der Sanierung, mit Entsorgung und besenrein.",
            f"In {d['name'] if d['typ'] != 'ortsteil' else d['gemeinde']} {anteil_satz(100 - k['p12'])} drei oder mehr Wohnungen. Wohnungen vor einer Sanierung {link('entkernung-hamburg', 'entkernen')} wir auch im Auftrag von {link('hausverwaltung-gewerbe-hamburg', 'Hausverwaltungen')}.",
        ]) + "</p>")
    if not (k["laendlich"] or k["reihe"] or k["mfh"]):
        teile.append("<p>" + wahl(slug, "allg", [
            f"Wir reißen ab, was weg soll, vom Gartenhaus bis zum Anbau ({link('kleinabriss-hamburg', 'Kleinabriss')}), und bauen innen zurück, was vor einer Sanierung raus muss ({link('entkernung-hamburg', 'Entkernung')}).",
            f"Ob Schuppen, Garage oder alter Anbau: wir reißen ab ({link('kleinabriss-hamburg', 'Kleinabriss')}) und bauen vor Sanierungen innen zurück ({link('innenabbruch-hamburg', 'Innenabbruch')}).",
        ]) + "</p>")
    teile.append("<p>" + wahl(slug, "schutt", [
        f"Liegt nur Bauschutt herum, holen wir ihn auch ohne Abriss ab ({link('schuttabholung-hamburg', 'Schuttabholung')}).",
        f"Und wenn nur ein Haufen Bauschutt weg muss: den holen wir auch ohne Abriss ab ({link('schuttabholung-hamburg', 'Schuttabholung')}).",
        f"Auch reinen Bauschutt aus einer Eigenleistung holen wir ab ({link('schuttabholung-hamburg', 'Schuttabholung')}).",
    ]) + "</p>")
    h2 = wahl(slug, "h2a", [f"Abriss und Rückbau in {d['name']}", f"Was wir in {d['name']} abreißen und zurückbauen",
                            f"Unsere Arbeit in {d['name']}"])
    return {"h2": h2, "html": "".join(teile)}


def s_baujahre(slug, d, k):
    if "p90" not in k:
        return None
    gem = d["name"] if d["typ"] != "ortsteil" else d["gemeinde"]
    top_n = k["bj"][k["top"]]
    s1 = wahl(slug, "bj1", [
        f"{pz(k['p90'])} der Gebäude mit Wohnraum in {gem} stammen aus der Zeit vor 1990. Am meisten gebaut wurde {PERIODE[k['top']]} ({zahl(top_n)} Gebäude).",
        f"In {gem} wurden {pz(k['p90'])} der Gebäude mit Wohnraum vor 1990 gebaut. Die meisten entstanden {PERIODE[k['top']]}, nämlich {zahl(top_n)}.",
        f"Laut Zensus 2022 ist in {gem} die Bauzeit {PERIODE[k['top']]} am häufigsten ({zahl(top_n)} Gebäude). Insgesamt stammen {pz(k['p90'])} der Gebäude mit Wohnraum aus der Zeit vor 1990.",
    ])
    extra = []
    if k["p49"] >= 20:
        extra.append(f"{pz(k['p49'])} sind sogar vor 1949 entstanden.")
    if k["p00"] >= 25:
        extra.append(wahl(slug, "bj00", [f"Gleichzeitig ist viel dazugekommen: {pz(k['p00'])} der Gebäude wurden ab 2000 gebaut.",
                                         f"Seit 2000 sind {pz(k['p00'])} der heutigen Gebäude neu entstanden."]))
    s2 = wahl(slug, "asb", [
        f"Bis zum Verbot 1993 wurde Asbest in vielen Baustoffen verarbeitet, etwa in Fassaden- und Dachplatten, Bodenbelägen, Klebern und Spachtelmassen ({ext(Q_ASBEST, 'Verbraucherzentrale')}). Deshalb achten wir schon bei der Besichtigung auf Verdachtsstellen. Asbesthaltige Teile baut nur ein dafür zugelassener Fachbetrieb aus, danach machen wir weiter.",
        f"In Häusern aus der Zeit vor dem Asbestverbot von 1993 kann Asbest stecken, zum Beispiel in Dach- und Fassadenplatten, alten Bodenbelägen oder Klebern ({ext(Q_ASBEST, 'Verbraucherzentrale')}). Wir achten bei der Besichtigung darauf. Den Ausbau übernimmt ein zugelassener Fachbetrieb, den Rest reißen wir ab.",
        f"Je älter das Haus, desto eher stecken Schadstoffe in den Baustoffen. Asbest war bis 1993 erlaubt und findet sich etwa in Wellplatten, Fassadenplatten, Bodenbelägen und Klebern ({ext(Q_ASBEST, 'Verbraucherzentrale')}). Bei Verdacht kommt erst ein zugelassener Fachbetrieb, dann wir.",
    ])
    s3 = (f"Seit Dezember 2024 müssen Auftraggeber dem ausführenden Betrieb vor Beginn das Baujahr mitteilen, bei Bauten aus "
          f"den Jahren 1993 bis 1996 den Baubeginn ({ext(Q_5A, '§ 5a Gefahrstoffverordnung')}).")
    h2 = wahl(slug, "h2b", [f"Baujahre in {gem}: worauf wir beim Abriss achten", f"Wie alt die Häuser in {gem} sind",
                            f"Baualter und Asbest in {gem}"])
    return {"h2": h2, "html": f"<p>{s1} {' '.join(extra)}</p><p>{s2}</p><p>{s3}</p>".replace(" </p>", "</p>")}


def recht_absatz(land):
    if land == "Schleswig-Holstein":
        return (f"In Schleswig-Holstein regelt {ext(Q_LBO_SH, '§ 61 Absatz 3 der Landesbauordnung (LBO)')}, wann ein Abriss ohne Verfahren "
                "möglich ist: bei Anlagen, die auch ohne Genehmigung gebaut werden dürfen, bei frei stehenden Gebäuden der "
                "Gebäudeklassen 1 und 3 und bei sonstigen Anlagen bis 10 m Höhe, die keine Gebäude sind. Kulturdenkmale sind "
                "ausgenommen. Alles andere muss mindestens einen Monat vorher bei der Bauaufsicht angezeigt werden.")
    if land == "Niedersachsen":
        return (f"In Niedersachsen ist der Abbruch einer baulichen Anlage nach {ext(Q_NBAUO, '§ 60 der Niedersächsischen Bauordnung (NBauO)')} "
                "grundsätzlich verfahrensfrei. Anzeigen muss man ihn bei Hochhäusern und wenn Teile einer Anlage abgebrochen "
                "werden, die der Anhang der NBauO nicht nennt. Dann gehört die Bestätigung eines Tragwerksplaners dazu, und "
                "losgehen darf es erst einen Monat nach der Eingangsbestätigung.")
    if land == "Mecklenburg-Vorpommern":
        return (f"In Mecklenburg-Vorpommern regelt {ext(Q_LBAUO_MV, '§ 61 Absatz 3 der Landesbauordnung (LBauO M-V)')} den Abriss: "
                "Ohne Verfahren dürfen Anlagen weg, die auch verfahrensfrei gebaut werden dürfen, frei stehende Gebäude der "
                "Gebäudeklassen 1 und 3 und sonstige Anlagen bis 10 m Höhe, die keine Gebäude sind. Alles Übrige zeigen Sie "
                "mindestens einen Monat vorher bei der Bauaufsicht an. Bei angebauten Gebäuden muss ein Tragwerksplaner die "
                "Standsicherheit der Nachbargebäude beurteilen.")
    raise ValueError(land)


def s_recht(slug, d, k):
    land = d["land"]
    zust = wahl(slug, "zust", [
        "Zuständig ist die untere Bauaufsichtsbehörde, meist der Kreis, in einigen größeren Städten die Stadt selbst.",
        "Ansprechpartner ist die untere Bauaufsichtsbehörde. Das ist meist der Kreis, in manchen größeren Städten die Stadt.",
    ]).replace("der Kreis", "der Landkreis" if land != "Schleswig-Holstein" else "der Kreis")
    denkmal = wahl(slug, "denk", [
        "Steht ein Gebäude unter Denkmalschutz, braucht es außerdem eine Genehmigung der Denkmalschutzbehörde.",
        "Für ein Baudenkmal ist zusätzlich die Genehmigung der Denkmalschutzbehörde nötig.",
    ])
    schluss = wahl(slug, "rschl", [
        "Was davon für Ihr Vorhaben gilt, klären wir bei der kostenlosen Besichtigung.",
        "Welche Gebäudeklasse Ihr Gebäude hat und ob eine Anzeige nötig ist, sehen wir uns bei der Besichtigung an."
        if land != "Niedersachsen" else "Ob Ihr Vorhaben anzeigepflichtig ist, sehen wir uns bei der Besichtigung an.",
    ])
    h2 = wahl(slug, "h2c", [f"Abriss anzeigen in {land}: was in {d['name']} gilt",
                            f"Genehmigung oder Anzeige? Die Regeln in {land}",
                            f"Bauordnung {land}: Abriss in {d['name']}"])
    return {"h2": h2, "html": f"<p>{recht_absatz(land)}</p><p>{zust} {denkmal} {schluss}</p>"}


def s_entsorgung(slug, d, k):
    trenn = wahl(slug, "trenn", [
        f"Abbruchmaterial trennen wir nach Sorten, wie es die {ext(Q_GEWABF, 'Gewerbeabfallverordnung (§ 8)')} vorschreibt: zum Beispiel Beton und Ziegel, Holz, Metall, Glas und Dämmstoffe.",
        f"Was wir abbauen, sortieren wir schon vor Ort: Beton und Ziegel, Holz, Metall, Glas und Dämmstoffe kommen getrennt zur Entsorgung ({ext(Q_GEWABF, '§ 8 Gewerbeabfallverordnung')}).",
    ])
    lage = ""
    if d.get("km") and d.get("richtung"):
        lage = wahl(slug, "lage", [
            f"{d['name']} liegt rund {d['km']} km {d['richtung']} des Hamburger Rathauses (Luftlinie).",
            f"Von der Hamburger Innenstadt aus liegt {d['name']} rund {d['km']} km Luftlinie {d['richtung']}.",
        ]) + " "
    termin = wahl(slug, "termin", [
        "Zur Besichtigung kommen wir montags bis freitags ab 16:30 Uhr und samstags ab 9:00 Uhr, auf Wunsch auch per Video. Danach bekommen Sie einen Festpreis, Anfahrt und Entsorgung inklusive.",
        "Besichtigen können wir unter der Woche ab 16:30 Uhr, samstags ab 9:00 Uhr oder per Video. Den Festpreis schicken wir Ihnen danach, Anfahrt und Entsorgung sind eingerechnet.",
    ])
    h2 = wahl(slug, "h2d", [f"Entsorgung, Anfahrt und Termin in {d['name']}", f"Anfahrt nach {d['name']} und Entsorgung",
                            "Entsorgung und Besichtigung"])
    return {"h2": h2, "html": f"<p>{trenn}</p><p>{lage}{termin}</p>"}


def s_nachbarn(slug, d, k, namen):
    nb = [x for x in d.get("nachbarn", []) if x in namen][:6]
    if not nb:
        return None
    links = aufzaehlung([link(x, namen[x]) for x in nb])
    if d["typ"] == "ortsteil":
        txt = wahl(slug, "nb", [f"Auch in den anderen Orten der Gemeinde {d['gemeinde']} sind wir im Einsatz: {links}.",
                                f"Weitere Orte in der Gemeinde {d['gemeinde']}: {links}."])
        h2 = f"Weitere Orte in {d['gemeinde']}" if d["gemeinde"] != d["name"] else f"Rund um {d['name']}"
    else:
        txt = wahl(slug, "nb", [f"Auch in der Nachbarschaft sind wir im Einsatz, zum Beispiel in {links}.",
                                f"Ganz in der Nähe von {d['name']} arbeiten wir ebenso: {links}."])
        h2 = wahl(slug, "h2e", [f"In der Nähe von {d['name']}", f"Rund um {d['name']}"])
    return {"h2": h2, "html": f"<p>{txt}</p>"}


def faq_recht(land, ort):
    if land == "Niedersachsen":
        return (f"Muss ich den Abriss in {ort} anzeigen?",
                "Meist nicht. In Niedersachsen ist der Abbruch grundsätzlich verfahrensfrei (§ 60 NBauO). Eine Anzeige mit "
                "Bestätigung eines Tragwerksplaners braucht es bei Hochhäusern und bei Teilen einer Anlage, die der Anhang "
                "der NBauO nicht nennt. Für ein Baudenkmal ist eine Genehmigung nach Denkmalrecht nötig.")
    paragraf = "§ 61 LBO" if land == "Schleswig-Holstein" else "§ 61 LBauO M-V"
    return (f"Muss ich den Abriss in {ort} anmelden?",
            f"Das hängt vom Gebäude ab. Nach {paragraf} dürfen etwa frei stehende Gebäude der Gebäudeklassen 1 und 3 ohne "
            "Verfahren weg. Andere Anlagen zeigen Sie mindestens einen Monat vorher bei der Bauaufsicht an. Was für Ihr "
            "Gebäude gilt, klären wir bei der Besichtigung.")


def faqs_umland(slug, d, k):
    ort = d["name"]
    liste = [faq_recht(d["land"], ort)]
    pool = []
    if "top" in k and k["top"] <= 5:
        pool.append((f"Unser Haus ist {JAHRZEHNT[k['top']]}. Kann Asbest drin sein?",
                     "Möglich ist es, denn Asbest wurde bis 1993 verbaut, etwa in Platten, Bodenbelägen und Klebern. Wir "
                     "achten bei der Besichtigung darauf. Besteht ein Verdacht, baut ein dafür zugelassener Fachbetrieb die "
                     "Teile aus, danach machen wir weiter."))
    pool.append((f"Was kostet ein Abriss in {ort}?",
                 "Das hängt von Größe, Material, Zugang und möglichen Schadstoffen ab. Nach der kostenlosen Besichtigung "
                 "bekommen Sie einen Festpreis, Anfahrt und Entsorgung inklusive. Einen Überblick gibt unser Ratgeber "
                 f"{link('abriss-kosten-hamburg', 'Abriss-Kosten')}."))
    pool.append((f"Kommen Sie zur Besichtigung nach {ort}?",
                 "Ja. Montags bis freitags ab 16:30 Uhr, samstags ab 9:00 Uhr oder per Video. Die Anfahrt ist im "
                 "Festpreis enthalten."))
    pool.append((f"Holen Sie in {ort} auch nur Bauschutt ab?",
                 "Ja, auch ohne vorherigen Abriss. Nach der Besichtigung bekommen Sie einen Festpreis, die Entsorgung "
                 "nach Sorten ist eingerechnet."))
    start = int(hashlib.md5(f"{slug}|faq".encode()).hexdigest(), 16) % len(pool)
    for i in range(2):
        liste.append(pool[(start + i) % len(pool)])
    return [{"q": q, "a": a} for q, a in liste]


# ---------- Hamburger Stadtteile ----------
HH = OD.get("_hamburg", {}).get("zensus") or {}


def s_hh_einleitung(slug, d, h):
    st, bz = d["name"], d["bezirk_name"]
    teile = []
    gebiet = st if h["name"] == st else h["name"]
    vorsatz = "" if h["name"] == st else f"Die Statistik weist {h['name']} gemeinsam aus. "
    haben = "hat" if gebiet == st else "haben zusammen"
    p = (f"{st} gehört zum Bezirk {bz}. {vorsatz}" + wahl(slug, "ein", [
        f"{gebiet} {haben} {zahl(h['ew'])} Einwohner, {zahl(h['wohngebaeude'])} Wohngebäude und {zahl(h['wohnungen'])} Wohnungen (Statistikamt Nord, 2024).",
        f"In {gebiet} leben {zahl(h['ew'])} Menschen. Es gibt {zahl(h['wohngebaeude'])} Wohngebäude mit {zahl(h['wohnungen'])} Wohnungen (Statistikamt Nord, 2024).",
    ])) if h.get("ew") and h.get("wohnungen") and h.get("wohngebaeude") else f"{st} gehört zum Bezirk {bz}."
    efh = h.get("anteil_efh")
    if isinstance(efh, (int, float)):
        p += (f" {pz(efh)} der Wohnungen liegen in Ein- und Zweifamilienhäusern." if efh >= 1 else
              " Wohnungen in Ein- und Zweifamilienhäusern gibt es hier so gut wie keine.")
    teile.append(f"<p>{p}</p>")
    if isinstance(efh, (int, float)) and efh >= 40:
        teile.append("<p>" + wahl(slug, "efh", [
            f"Wo Ein- und Zweifamilienhäuser überwiegen, geht es oft um Nebengebäude: Garage, Carport, Schuppen, Gartenhaus oder Anbau. Das reißen wir als {link('kleinabriss-hamburg', 'Kleinabriss')} ab, auch wenn alles von Hand durch den Garten muss.",
            f"Auf den Grundstücken mit Ein- und Zweifamilienhäusern reißen wir vor allem Garagen, Carports, Schuppen und alte Anbauten ab ({link('kleinabriss-hamburg', 'Kleinabriss')}). Ohne Zufahrt zerlegen wir von Hand.",
        ]) + "</p>")
    if not isinstance(efh, (int, float)) or efh < 40:
        teile.append("<p>" + wahl(slug, "mfh", [
            f"In Mehrfamilienhäusern bauen wir vor allem innen zurück: Bäder, Küchen, Bodenbeläge und nichttragende Wände ({link('innenabbruch-hamburg', 'Innenabbruch')}). Ganze Wohnungen {link('entkernung-hamburg', 'entkernen')} wir vor der Sanierung, auch für {link('hausverwaltung-gewerbe-hamburg', 'Hausverwaltungen')}.",
            f"Bei Wohnungen und Läden geht es meist um Rückbau innen: {link('entkernung-hamburg', 'Entkernung')} vor der Sanierung, Bad raus, Wand auf ({link('wanddurchbruch-hamburg', 'Wanddurchbruch')}, tragend nur mit Statiker).",
        ]) + "</p>")
    if isinstance(h.get("bezugsfertig"), (int, float)) and h["bezugsfertig"] >= 100:
        teile.append(f"<p>Gebaut wird viel: 2024 wurden in {gebiet} {zahl(h['bezugsfertig'])} Wohnungen bezugsfertig. Vor einem Neubau "
                     f"reißen wir ab, was auf dem Grundstück im Weg steht.</p>")
    teile.append(f"<p>Liegt nur Bauschutt herum, holen wir ihn auch ohne Abriss ab ({link('schuttabholung-hamburg', 'Schuttabholung')}).</p>")
    h2 = wahl(slug, "h2a", [f"Abriss und Rückbau in {st}", f"Was wir in {st} abreißen und zurückbauen"])
    return {"h2": h2, "html": "".join(teile)}


def s_hh_recht(slug, d):
    bz = d["bezirk_name"]
    html = (f"<p>In Hamburg gilt die Hamburgische Bauordnung in der Fassung ab 1. Januar 2026. Gebäude der Gebäudeklassen 1 und 2 "
            f"dürfen ohne Antrag abgerissen werden ({ext(Q_HBAUO, 'Anlage zu § 61 HBauO')}), Gebäude der Klassen 3 bis 5 brauchen "
            "eine Abbruchgenehmigung. Ausnahme: Ein angebautes Gebäude der Klasse 2 grenzt an ein Gebäude der Klassen 3 bis 5.</p>"
            f"<p>Zuständig ist das Fachamt Bauprüfung im Bezirksamt {bz}. Mehr dazu in unserem Ratgeber "
            f"{link('abriss-genehmigung-hamburg', 'Abriss-Genehmigung in Hamburg')}.</p>")
    return {"h2": wahl(slug, "h2c", [f"Abriss in {d['name']}: Genehmigung oder nicht?", "Hamburger Regeln vor dem Abriss"]),
            "html": html}


def s_hh_asbest(slug, d):
    if not HH.get("baujahr"):
        return None
    bj = HH["baujahr"]
    p90 = 100 * sum(bj[:6]) / sum(bj)
    html = (f"<p>Für einzelne Stadtteile weist die Statistik das Baujahr nicht aus. Für ganz Hamburg zählte der Zensus 2022 "
            f"{zahl(HH['gebaeude'])} Gebäude mit Wohnraum, {pz(p90)} davon wurden vor 1990 gebaut. In Häusern aus der Zeit vor "
            f"dem Asbestverbot von 1993 kann Asbest stecken, etwa in Platten, Bodenbelägen und Klebern ({ext(Q_ASBEST, 'Verbraucherzentrale')}). "
            "Wir achten bei der Besichtigung darauf, ausbauen darf ihn nur ein zugelassener Fachbetrieb.</p>"
            f"<p>Seit Dezember 2024 müssen Auftraggeber dem ausführenden Betrieb vor Beginn das Baujahr mitteilen, bei Bauten aus "
            f"den Jahren 1993 bis 1996 den Baubeginn ({ext(Q_5A, '§ 5a Gefahrstoffverordnung')}).</p>")
    return {"h2": wahl(slug, "h2b", ["Altbau, Nachkriegsbau, Asbest", f"Asbest in {d['name']}: worauf wir achten"]), "html": html}


def s_hh_termin(slug, d):
    html = ("<p>Abbruchmaterial trennen wir nach Sorten (" + ext(Q_GEWABF, "§ 8 Gewerbeabfallverordnung") + "). "
            "Unser Betrieb sitzt in Altona. Zur Besichtigung kommen wir montags bis freitags ab 16:30 Uhr und samstags "
            "ab 9:00 Uhr, auf Wunsch auch per Video. Danach bekommen Sie einen Festpreis mit Entsorgung.</p>")
    return {"h2": wahl(slug, "h2d", [f"Entsorgung und Termin in {d['name']}", "Entsorgung und Besichtigung"]), "html": html}


def s_hh_nachbarn(slug, d, namen):
    nb = [x for x in d.get("nachbarn", []) if x in namen][:8]
    if not nb:
        return None
    return {"h2": f"Weitere Stadtteile im Bezirk {d['bezirk_name']}",
            "html": f"<p>Auch hier sind wir im Einsatz: {aufzaehlung([link(x, namen[x]) for x in nb])}.</p>"}


def faqs_hh(slug, d):
    st = d["name"]
    pool = [(f"Brauche ich für den Abriss in {st} eine Genehmigung?",
             "Gebäude der Gebäudeklassen 1 und 2 dürfen in Hamburg ohne Antrag abgerissen werden, Gebäude der Klassen 3 bis 5 "
             f"brauchen eine Abbruchgenehmigung. Im Zweifel fragt man beim Fachamt Bauprüfung des Bezirksamts {d['bezirk_name']} nach."),
            (f"Wie schnell können Sie in {st} sein?",
             "Zur Besichtigung kommen wir montags bis freitags ab 16:30 Uhr und samstags ab 9:00 Uhr, oder wir sehen uns die "
             "Sache per Video an. Eine Antwort auf Ihre Anfrage bekommen Sie innerhalb eines Werktags."),
            (f"Was kostet ein Abriss in {st}?",
             "Das hängt von Größe, Material, Zugang und möglichen Schadstoffen ab. Nach der kostenlosen Besichtigung bekommen "
             f"Sie einen Festpreis mit Entsorgung. Einen Überblick gibt unser Ratgeber {link('abriss-kosten-hamburg', 'Abriss-Kosten')}."),
            ("Holen Sie auch nur Bauschutt ab?",
             "Ja, auch ohne vorherigen Abriss. Den Festpreis nennen wir nach der Besichtigung, die Entsorgung nach Sorten ist eingerechnet.")]
    start = int(hashlib.md5(f"{slug}|faq".encode()).hexdigest(), 16) % len(pool)
    return [{"q": q, "a": a} for q, a in (pool[(start + i) % len(pool)] for i in range(3))]


# ---------- Seiten bauen ----------
def kurz(text, n):
    return text if len(text) <= n else None


def seite_umland(slug, d, namen):
    k = kennzahlen(d)
    ort = d["name"]
    anz = ort if d["typ"] != "ortsteil" or d["gemeinde"] == ort else f"{ort} ({d['gemeinde']})"
    title = next(t for t in (f"Abriss & Rückbau {anz} ✓ Festpreis | T&A", f"Abriss & Rückbau {anz} | T&A",
                             f"Abriss {anz} | T&A") if len(t) <= 60 or t.startswith("Abriss " + anz + " |"))
    p90 = round(k["p90"]) if "p90" in k else None
    desc_opt = [
        f"Abriss und Rückbau in {ort}: {p90} % der Häuser vor 1990 gebaut, wir achten auf Asbest. Entsorgung inklusive."
        if p90 is not None else None,
        f"{ort}: {zahl(k['G'])} Wohngebäude, {p90} % vor 1990 gebaut. Wir reißen ab, bauen zurück, entsorgen."
        if p90 is not None and k.get("G") else None,
        f"Abriss in {ort}: Garage, Schuppen, Anbau, Innenabbruch. Festpreis nach Besichtigung, Entsorgung inklusive.",
    ]
    if d["typ"] == "ortsteil":
        desc_opt = [f"Abriss und Rückbau in {ort} ({d['gemeinde']}): Garage, Schuppen, Anbau, Innenabbruch. Festpreis inkl. Entsorgung.",
                    f"Abriss in {ort}, {ART_NOM.get(d['gemeinde_art'], 'eine Gemeinde').split(' ')[1]} {d['gemeinde']}: wir reißen ab, bauen zurück und entsorgen. Festpreis nach Besichtigung.",
                    f"Abriss in {ort}: Garage, Schuppen, Anbau, Innenabbruch. Festpreis nach Besichtigung, Entsorgung inklusive."]
    desc_opt = [x for x in desc_opt if x and len(x) <= 108] or [f"Abriss und Rückbau in {ort}. Festpreis inklusive Entsorgung."]
    desc = wahl(slug, "desc", desc_opt)
    lead_opt = []
    if k.get("G") and "p90" in k:
        meist = f", am meisten {PERIODE[k['top']]}" if k["top"] <= 5 else ""
        lead_opt.append(f"{pz(k['p90'])} der Häuser in {ort if d['typ'] != 'ortsteil' else 'der Gemeinde ' + d['gemeinde']} sind vor 1990 gebaut{meist}. "
                        "Wir reißen ab, was weg soll, bauen innen zurück und achten dabei auf Asbest. "
                        "Festpreis nach der Besichtigung, Entsorgung inklusive.")
    lead_opt.append(f"Garage, Schuppen, Anbau oder Innenausbau in {ort}: Wir reißen ab und bauen zurück, trennen das Material und "
                    "entsorgen es. Sie bekommen nach der kostenlosen Besichtigung einen Festpreis.")
    lead = wahl(slug, "lead", lead_opt)
    f1 = f"{d['km']} km {d['richtung']} von Hamburg" if d.get("km") and d.get("richtung") else "Termin Mo–Fr ab 16:30"
    f2 = f"{round(k['p90'])} % der Häuser vor 1990" if "p90" in k else "Asbest nur durch Fachbetrieb"
    if d["typ"] == "ortsteil" and "p90" in k:
        f2 = f"{d['gemeinde']}: {round(k['p90'])} % vor 1990"
        if len(f2) > 34:
            f2 = "Asbest nur durch Fachbetrieb"
    f3 = wahl(slug, "f3", ["Festpreis inkl. Entsorgung", "Besichtigung kostenlos", "Termin auch samstags"])
    if k["mfh"] and not k["laendlich"]:
        bild, form = wahl(slug, "bild", ["entkernung", "innenabbruch"]), "Entkernung"
    elif k["reihe"] and not k["laendlich"]:
        bild, form = wahl(slug, "bild", ["innenabbruch", "wanddurchbruch", "abriss"]), "Innenabbruch"
    elif k["laendlich"] and k["dorf"]:
        bild, form = wahl(slug, "bild", ["abriss", "scheune", "hausabriss"]), "Kleinabriss"
    else:
        bild, form = wahl(slug, "bild", ["abriss", "hausabriss", "schutt"]), "Kleinabriss"
    secs = [s_einleitung(slug, d, k), s_baujahre(slug, d, k), s_recht(slug, d, k), s_entsorgung(slug, d, k),
            s_nachbarn(slug, d, k, namen)]
    quellen = QUELLEN_GEM + [QUELLEN_RECHT[d["land"]]] + QUELLEN_ALLG
    return {"slug": slug, "type": "umland", "menu": anz, "title": title, "description": desc,
            "label": f"{d['kreis']} · {d['land']}", "h1": f"Abriss und Rückbau in {anz}", "lead": lead,
            "facts": [f1, f2, f3], "image": bild, "form_leistung": form, "form_ort": ort,
            "sections": [s for s in secs if s], "stadtteile": [], "faq": faqs_umland(slug, d, k), "sources": quellen}


def seite_stadtteil(slug, d, namen):
    h = d["gebiete"][0]["hh"]
    st = d["name"]
    voll = st if st.startswith("Hamburg-") else f"Hamburg-{st}"
    title = next(t for t in (f"Abriss & Rückbau {voll} ✓ Festpreis | T&A", f"Abriss & Rückbau {voll} | T&A", f"Abriss {voll} | T&A")
                 if len(t) <= 60 or t.startswith(f"Abriss {voll} |"))
    efh = h.get("anteil_efh") if isinstance(h.get("anteil_efh"), (int, float)) else None
    if efh is not None and efh >= 40:
        desc = f"Abriss in {voll}: Garage, Carport, Schuppen, Anbau. Festpreis nach Besichtigung, Entsorgung inklusive."
        bild, form = wahl(slug, "bild", ["abriss", "hausabriss"]), "Kleinabriss"
        lead = (f"In {st if h['name'] == st else h['name']} liegen {pz(efh)} der Wohnungen in Ein- und Zweifamilienhäusern. Wir reißen Garagen, Schuppen und Anbauten "
                "ab, bauen innen zurück und nehmen alles mit. Festpreis nach der kostenlosen Besichtigung.")
    else:
        desc = f"Entkernung und Rückbau in {voll}: Wohnung, Bad, Laden. Festpreis nach Besichtigung, Entsorgung inklusive."
        bild, form = wahl(slug, "bild", ["entkernung", "innenabbruch", "wanddurchbruch"]), "Entkernung"
        lead = (f"{st if h['name'] == st else h['name']} {'hat' if h['name'] == st else 'haben zusammen'} {zahl(h['wohnungen'])} Wohnungen in {zahl(h['wohngebaeude'])} Wohngebäuden. Wir entkernen Wohnungen und "
                "Läden vor der Sanierung, reißen ab und entsorgen getrennt. Festpreis nach der kostenlosen Besichtigung."
                if h.get("wohnungen") and h.get("wohngebaeude") else
                f"Wir entkernen in {st} Wohnungen und Läden vor der Sanierung, reißen ab und entsorgen getrennt. Festpreis nach der Besichtigung.")
    if len(desc) > 108:
        desc = f"Abriss und Rückbau in {voll}. Festpreis nach Besichtigung, Entsorgung inklusive."
    secs = [s_hh_einleitung(slug, d, h), s_hh_recht(slug, d), s_hh_asbest(slug, d), s_hh_termin(slug, d),
            s_hh_nachbarn(slug, d, namen)]
    return {"slug": slug, "type": "stadtteil", "menu": st, "title": title, "description": desc,
            "label": f"Stadtteil {st} · Bezirk {d['bezirk_name']}", "h1": f"Abriss und Rückbau in {voll}", "lead": lead,
            "facts": ["Sitz im Bezirk Altona", wahl(slug, "f2", ["Festpreis inkl. Entsorgung", "Besichtigung kostenlos"]),
                      "Termin Mo–Fr ab 16:30, Sa ab 9:00"],
            "image": bild, "form_leistung": form, "form_ort": st, "sections": [s for s in secs if s],
            "faq": faqs_hh(slug, d), "sources": QUELLEN_HH + [QUELLEN_RECHT["Hamburg"]] + QUELLEN_ALLG}


def main():
    site = json.loads((SRC / "site.json").read_text(encoding="utf-8"))
    namen = {x["slug"]: x["name"] for k in ("stadtteile", "umland", "bezirke") for x in site[k]}
    neu = {s: d for s, d in OD.items() if not s.startswith("_") and not d.get("alt")}
    for s, d in neu.items():
        namen[s] = d["name"] if d["typ"] != "ortsteil" or d["gemeinde"] == d["name"] else d["name"]
    alt_liste = json.loads(LISTE.read_text(encoding="utf-8")) if LISTE.exists() else {}
    alt_slugs = {x["slug"] for x in alt_liste.get("stadtteile", []) + alt_liste.get("umland", [])}
    hand = {p.stem for p in CONTENT.glob("*.json")} - alt_slugs
    st_liste, um_liste = [], []
    for slug, d in sorted(neu.items(), key=lambda kv: (kv[1].get("km") or 0, kv[0])):
        if slug in hand:
            raise SystemExit(f"{slug}: von Hand geschriebene Seite vorhanden, wird nicht überschrieben")
        if d["typ"] == "stadtteil":
            c = seite_stadtteil(slug, d, namen)
            st_liste.append({"slug": slug, "name": d["name"], "bezirk": d["bezirk"]})
        else:
            c = seite_umland(slug, d, namen)
            um_liste.append({"slug": slug, "name": c["menu"], "kreis": d["kreis"], "land": d["land"]})
        (CONTENT / f"{slug}.json").write_text(json.dumps(c, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for s in alt_slugs - {x["slug"] for x in st_liste + um_liste}:  # nicht mehr erzeugte Seiten entfernen
        p = CONTENT / f"{s}.json"
        if p.exists():
            p.unlink()
    liste = {"hinweis": "Von src/gen_ortsseiten.py erzeugt, nicht von Hand ändern. im_index: [] = alle noindex, "
                        "\"alle\" = alle in den Index, oder Liste mit Slugs.",
             "im_index": alt_liste.get("im_index", []), "stadtteile": st_liste, "umland": um_liste}
    LISTE.write_text(json.dumps(liste, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(st_liste)} Stadtteil-Seiten, {len(um_liste)} Umland-Seiten erzeugt")


if __name__ == "__main__":
    main()
