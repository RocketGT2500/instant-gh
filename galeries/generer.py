"""Régénérer les dix pages depuis la racine avec python3 galeries/generer.py."""
import json
import re
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SITE = "https://instant-gh.fr/"
# Fichier, nombre attendu, titre SEO et description.
GALERIES = {
    "animalier": (
        "faune-et-regards-sauvages.html", 46,
        "Faune et regards sauvages — Photographie animalière à Cholet et en Pays de la Loire | Instant.GH",
        "Regards, oiseaux, félins et rencontres avec le monde animal : 46 photos animalières de Gallien Humez, photographe de terrain entre Cholet, Clisson et Nantes.",
    ),
    "paysages-patrimoine": (
        "paysages-et-patrimoine.html", 28,
        "Paysages et patrimoine — Photos de nature et de lieux de mémoire en Pays de la Loire | Instant.GH",
        "Du rivage aux grands espaces, pierres, lieux de mémoire et saisons : 28 photos de paysages et de patrimoine par Gallien Humez, entre Cholet, Clisson et Nantes.",
    ),
    "moto-mecanique": (
        "motos-et-esprit-biker.html", 33,
        "Motos et esprit biker — Photos moto et rassemblements en Pays de la Loire | Instant.GH",
        "Rendez-vous motards, routes, portraits et liberté en mouvement : 33 photos moto de Gallien Humez, photographe de terrain à Cholet et Clisson.",
    ),
    "automobiles-circuit": (
        "automobiles-et-circuit.html", 20,
        "Automobiles et circuit — Photos de sportives et de course automobile | Instant.GH",
        "Machines de caractère, sportives et action sur la piste : 20 photos automobiles et circuit de Gallien Humez, photographe entre Cholet, Clisson et Nantes.",
    ),
    "sport-collectifs": (
        "hockey-vie-de-glace.html", 16,
        "Hockey, vie de glace — Photos de hockey sur glace à Cholet | Instant.GH",
        "Avant le match, regards, gestes et intensité collective sur la glace : 16 photos de hockey de Gallien Humez, photographe à Cholet.",
    ),
    "aviation": (
        "aviation-et-defense.html", 23,
        "Aviation et défense — Photos d'avions, de voltige et de blindés | Instant.GH",
        "Avions d'histoire, couleurs du ciel, hélicoptères et mémoire des blindés : 23 photos d'aviation et de défense de Gallien Humez, photographe en Pays de la Loire.",
    ),
    "evenementiel": (
        "musiques-concerts-et-hellfest.html", 8,
        "Musiques, concerts et Hellfest — Photos de concerts et de scène | Instant.GH",
        "Voix, guitares, lumières de scène et univers du Hellfest : 8 photos de concerts de Gallien Humez, photographe entre Cholet, Clisson et Nantes.",
    ),
    "portrait": (
        "portraits-et-rencontres.html", 26,
        "Portraits et rencontres — Portraits de motards et de passionnés | Instant.GH",
        "Complicités, rencontres motardes, ombres et présences : 26 portraits de Gallien Humez, photographe de terrain entre Cholet, Clisson et Nantes.",
    ),
    "arts-legendes": (
        "arts-legendes-et-curiosites.html", 9,
        "Arts, légendes et curiosités — Photos d'imaginaire et de détails insolites | Instant.GH",
        "Quand l'imaginaire prend vie, entre personnages et détails insolites : 9 photos de Gallien Humez, photographe à Cholet et en Pays de la Loire.",
    ),
    "lumieres-nuits": (
        "lumieres-et-nuits.html", 12,
        "Lumières et nuits — Photos de nuit et de lumières de fête | Instant.GH",
        "Ciels nocturnes, lumières de fête et instants après la tombée du jour : 12 photos de nuit de Gallien Humez, photographe entre Cholet, Clisson et Nantes.",
    ),
}


def photo_link(photo):
    small, medium = photo["small"], photo["medium"]
    label = escape(photo["title"] or photo["alt"])
    return (
        f'            <a class="gallery-photo" href="../{escape(photo["full"]["src"])}" '
        f'aria-label="Agrandir : {label}"><img src="../{escape(small["src"])}" '
        f'srcset="../{escape(small["src"])} {small["width"]}w, '
        f'../{escape(medium["src"])} {medium["width"]}w" '
        f'sizes="(max-width: 600px) 80vw, 340px" width="{small["width"]}" '
        f'height="{small["height"]}" alt="{escape(photo["alt"])}" '
        'loading="lazy" decoding="async" /></a>'
    )


def image_object(photo):
    full = photo["full"]
    return {
        "@type": "ImageObject", "contentUrl": SITE + full["src"],
        "thumbnailUrl": SITE + photo["medium"]["src"],
        "caption": photo["title"], "description": photo["alt"],
        "width": full["width"], "height": full["height"],
    }


def navigation(index):
    files = [row[0] for row in GALERIES.values()]
    links = []
    if index:
        links.append(f'<a href="{files[index-1]}">← Galerie précédente</a>')
    links.append('<a href="../index.html#series">Toutes les galeries</a>')
    if index + 1 < len(files):
        links.append(f'<a href="{files[index+1]}">Galerie suivante →</a>')
    return "\n        ".join(links)


def render(template, category, index):
    key = category["id"]
    filename, count, title, description = GALERIES[key]
    url = SITE + "galeries/" + filename
    photos = category["photos"]
    preview = photos[:8]
    cover_id = category.get("coverPhotoId") or photos[0]["id"]
    cover = next((p for p in photos if p["id"] == cover_id), None)
    if not cover:
        raise ValueError(f"{key} : couverture introuvable ({cover_id})")
    full = cover["full"]
    # Dimensions Open Graph confirmées dans le tableau du § 8.
    dimensions = ""
    if key in ("animalier", "automobiles-circuit"):
        dimensions = "".join(
            f'\n    <meta property="og:image:{size}" content="{full[size]}" />'
            for size in ("width", "height")
        )
    data = {
        "@context": "https://schema.org", "@type": "ImageGallery",
        "name": category["title"], "description": category["text"], "url": url,
        "author": {"@type": "Person", "name": "Gallien Humez", "url": SITE},
        "inLanguage": "fr", "numberOfItems": count,
        "keywords": ", ".join(category["tags"]),
        "image": [image_object(p) for p in preview],
    }
    fields = {
        "ID": escape(key), "TITLE": escape(title), "DESCRIPTION": escape(description),
        "URL": url, "NAME": escape(category["title"]), "TEXT": escape(category["text"]),
        "COVER": escape(SITE + full["src"]), "ALT": escape(cover["alt"]),
        "DIMENSIONS": dimensions, "COUNT": str(count), "NAV": navigation(index),
        "TAGS": "".join(f"<span>{escape(t)}</span>" for t in category["tags"]),
        "JSON": json.dumps(data, ensure_ascii=False, indent=2).replace("<", "\\u003c"),
        "PHOTOS": "\n".join(map(photo_link, preview)),
    }
    return re.sub(r"{{([A-Z]+)}}", lambda m: fields[m[1]], template)


def main():
    catalogue = json.loads((ROOT / "catalogue.json").read_text(encoding="utf-8"))
    categories = catalogue["categories"]
    if [c["id"] for c in categories] != list(GALERIES):
        raise SystemExit("ÉCHEC : vérifier les identifiants et l’ordre dans GALERIES")
    for c in categories:
        expected = GALERIES[c["id"]][1]
        if len(c["photos"]) != expected:
            raise SystemExit(f'ÉCHEC {c["id"]} : {len(c["photos"])} photos au lieu de {expected}')
    if sum(len(c["photos"]) for c in categories) != catalogue["total"] or catalogue["total"] != 221:
        raise SystemExit("ÉCHEC : 221 photos attendues")
    template = (HERE / "_modele.html").read_text(encoding="utf-8")
    for index, c in enumerate(categories):
        path = HERE / GALERIES[c["id"]][0]
        path.write_bytes(render(template, c, index).encode("utf-8"))

    sitemap = ET.parse(ROOT / "sitemap.xml")
    urls = [e.text for e in sitemap.findall("{*}url/{*}loc")]
    ok = len(urls) == len(set(urls)) == 12 and {SITE, SITE + "mentions.html"} <= set(urls)
    print("Sitemap XML (12 URL distinctes) :", "OK" if ok else "ÉCHEC")
    titles, descriptions = set(), set()
    for c in categories:
        filename, count, title, desc = GALERIES[c["id"]]
        page = (HERE / filename).read_text(encoding="utf-8")
        url = SITE + "galeries/" + filename
        match = re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
        data = json.loads(match[1]) if match else {}
        checks = {
            "H1": page.count("<h1>") == 1 and f'<h1>{escape(c["title"])}</h1>' in page,
            "titre": title not in titles and f"<title>{escape(title)}</title>" in page,
            "description": desc not in descriptions and f'name="description" content="{escape(desc)}"' in page,
            "canonical": f'rel="canonical" href="{url}"' in page,
            "JSON-LD": data.get("@type") == "ImageGallery" and data.get("url") == url
                       and data.get("numberOfItems") == count
                       and data.get("image") == list(map(image_object, c["photos"][:8])),
            "aperçu": page.count('class="gallery-photo"') == 8,
            "sitemap": url in urls,
        }
        titles.add(title)
        descriptions.add(desc)
        errors = [name for name, result in checks.items() if not result]
        print(filename, "ÉCHEC " + ", ".join(errors) if errors else "OK")
        ok = ok and not errors
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
