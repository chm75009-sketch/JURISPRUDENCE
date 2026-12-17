#!/usr/bin/env python3
"""RASSEMBLER LE SITE MULTI-CLIENTS.

Lancé par Cloudflare à chaque construction (« python3 assembler.py »), ou à la
main pour essayer. Il fabrique le dossier « site » :

1. une copie des pages de l'application (../docs), sans y toucher dans docs ;
2. les fichiers propres à la version multi-clients (dossier « propres ») :
   la porte (entrer.html), l'administration (admin.html), les accès de
   l'équipe (acces.html), les comptes (compte.js), et le partage, le verrou
   et sans-cache.js, repris du site de T.E.C ;
3. sur chaque page, les lignes qui appellent le verrou, sans-cache.js et le
   partage, comme synchroniser.py le fait pour T.E.C ;
4. quelques retouches, écrites ci-dessous, faites dans la copie seulement ;
5. un suffixe de version (?v=empreinte) sur chaque script et feuille de style.

Rien n'est jamais écrit dans ../docs ni dans le dépôt Tec-direction.
"""

import hashlib
import pathlib
import re
import shutil
import sys

ici = pathlib.Path(__file__).resolve().parent
source = (ici / ".." / "docs").resolve()
propres = ici / "propres"
site = ici / "site"

JAMAIS = {"sw.js"}
SANS_VERROU = {"entrer.html", "admin.html"}
LIGNES = [
    ('<script src="verrou.js"></script>', SANS_VERROU),
    ('<script src="sans-cache.js"></script>', set()),
    # Posé en dernier, il se retrouve en tête : il voit passer toutes les
    # écritures de la page.
    ('<script src="synchro.js"></script>', SANS_VERROU),
]

# LES RETOUCHES, dans la copie seulement. Chacune doit trouver son texte une
# fois exactement, sinon l'assemblage s'arrête : une retouche qui ne
# s'applique plus en silence serait une erreur invisible.
RETOUCHES = [
    # Le nom de celui qui valide une fiche : celui de la personne connectée.
    ("flotte.js",
     'var qv = ""; try { qv = window.localStorage.getItem("journal-qui") || ""; } catch (e) {}\n'
     '      fv.validee = { id: fv.recue.id, le: iso(new Date()), par: QUI_VALIDE[qv] || quiControle() };',
     'var qv = ""; try { qv = window.localStorage.getItem("journal-qui") || ""; } catch (e) {}\n'
     '      var nomSeance = ""; try { nomSeance = window.sessionStorage.getItem("seance-nom") || ""; } catch (e) {}\n'
     '      fv.validee = { id: fv.recue.id, le: iso(new Date()), par: nomSeance || QUI_VALIDE[qv] || quiControle() };'),
]


def copier():
    if site.exists():
        shutil.rmtree(site)
    site.mkdir()
    n = 0
    for f in sorted(source.iterdir()):
        if f.name in JAMAIS:
            continue
        if f.is_dir():
            shutil.copytree(f, site / f.name)
        else:
            shutil.copy2(f, site / f.name)
            n += 1
    for f in sorted(propres.iterdir()):
        shutil.copy2(f, site / f.name)
    shutil.copy2(propres / "sw-min.js", site / "sw.js")
    print("copiés :", n, "fichiers de l'application,", len(list(propres.iterdir())), "fichiers propres")


def retoucher():
    for nom, avant, apres in RETOUCHES:
        f = site / nom
        t = f.read_text(encoding="utf-8")
        if t.count(avant) != 1:
            print("RETOUCHE IMPOSSIBLE dans", nom, ": le texte attendu n'y est pas une fois exactement")
            sys.exit(1)
        f.write_text(t.replace(avant, apres), encoding="utf-8")
    print("retouches :", len(RETOUCHES))


def poser():
    total, sans = 0, []
    for f in sorted(site.glob("*.html")):
        t = f.read_text(encoding="utf-8")
        avant = t
        for ligne, epargnees in LIGNES:
            nom = re.search(r'src="([^"]+)"', ligne).group(1)
            if f.name in epargnees or re.search(r'<script src="' + re.escape(nom) + r'(\?v=[0-9a-f]+)?"></script>', t):
                continue
            i = t.find('<meta name="viewport"')
            fin = t.find(">", i) if i >= 0 else -1
            if fin < 0:
                sans.append(f.name)
                continue
            t = t[:fin + 1] + "\n" + ligne + t[fin + 1:]
            total += 1
        if t != avant:
            f.write_text(t, encoding="utf-8")
    print("lignes posées :", total)
    if sans:
        print("SANS REPÈRE :", ", ".join(sorted(set(sans))))
        sys.exit(1)


SRC_JS = re.compile(r'(<script\b[^>]*\ssrc=")([^"?:]+\.js)(?:\?v=[0-9a-f]+)?(")')
HREF_CSS = re.compile(r'(<link\b[^>]*\shref=")([^"?:]+\.css)(?:\?v=[0-9a-f]+)?(")')


def versionner():
    liens = 0

    def remplacer(m):
        nonlocal liens
        f = site / m.group(2)
        if not f.is_file():
            return m.group(0)
        liens += 1
        return m.group(1) + m.group(2) + "?v=" + hashlib.md5(f.read_bytes()).hexdigest()[:8] + m.group(3)

    for f in sorted(site.glob("*.html")):
        t = f.read_text(encoding="utf-8")
        neuf = HREF_CSS.sub(remplacer, SRC_JS.sub(remplacer, t))
        if neuf != t:
            f.write_text(neuf, encoding="utf-8")
    print("versionnés :", liens, "liens")


copier()
retoucher()
poser()
versionner()
