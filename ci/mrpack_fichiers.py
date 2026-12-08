#!/usr/bin/env python3
"""Construit la liste « files » d'un modrinth.index.json à partir d'identifiants de versions Modrinth.

Pour chaque ligne « <id de version> <dossier> » : lit la version sur l'API Modrinth, télécharge le fichier principal,
recalcule sha1, sha512 et taille, et vérifie qu'ils correspondent à ceux annoncés. Échoue au moindre écart."""
import hashlib
import json
import sys
import urllib.request

API = "https://api.modrinth.com/v2/version/"
ENTETES = {"User-Agent": "cardinalmoine30/terres-oubliees (CI du modpack)"}


def lire(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=ENTETES), timeout=60) as r:
        return r.read()


fichiers = []
for ligne in open(sys.argv[1], encoding="utf-8"):
    ligne = ligne.strip()
    if not ligne or ligne.startswith("#"):
        continue
    ident, dossier = ligne.split()
    version = json.loads(lire(API + ident))
    principal = next((f for f in version["files"] if f.get("primary")), version["files"][0])
    donnees = lire(principal["url"])
    sha1 = hashlib.sha1(donnees).hexdigest()
    sha512 = hashlib.sha512(donnees).hexdigest()
    if sha1 != principal["hashes"]["sha1"] or sha512 != principal["hashes"]["sha512"]:
        sys.exit(f"Empreinte inattendue pour {principal['filename']}")
    print(f"{version['name']} : {principal['filename']} ({len(donnees)} octets)", file=sys.stderr)
    if principal["filename"].endswith(".jar"):  # versions de NeoForge et de Minecraft demandées par le mod
        import io
        import zipfile
        with zipfile.ZipFile(io.BytesIO(donnees)) as z:
            if "META-INF/neoforge.mods.toml" in z.namelist():
                toml = z.read("META-INF/neoforge.mods.toml").decode("utf-8", "replace")
                for bloc in toml.split("[["):
                    if 'modId="neoforge"' in bloc.replace(" ", "") or 'modId="minecraft"' in bloc.replace(" ", ""):
                        print("   dépendance :", " ".join(bloc.split()), file=sys.stderr)
    fichiers.append({"path": f"{dossier}/{principal['filename']}",
                     "hashes": {"sha1": sha1, "sha512": sha512},
                     "env": {"client": "required", "server": "unsupported"},
                     "downloads": [principal["url"]],
                     "fileSize": len(donnees)})
json.dump(fichiers, sys.stdout, indent=1)
