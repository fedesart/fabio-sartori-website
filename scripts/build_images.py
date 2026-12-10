#!/usr/bin/env python3
"""Resize source photos into web-ready WebP files and write site/js/photos.js.

Edit the PHOTOS list below to add/remove/retitle pictures, then run:
    python3 scripts/build_images.py
"""
import json
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "img"
SIZES = {"s": 900, "l": 2000}  # longest edge in px

# (id, source path relative to project, title, subtitle, category, year, note, featured)
P = "pictures/"
PHOTOS = [
    # --- Macro & nature ---
    ("swept-away", P+"bugs world/2025-D4-sartori fabio-Mary Poppins-2025.jpg", "Swept Away", "An ant clinging to a seed's pappus", "macro", 2025, "Highly Commended · Wildlife Photographer of the Year 2026", True),
    ("night-creature", P+"bugs world/P9222219.jpg", "Night Creature", "Mantis silhouette against a rising moon", "macro", 2021, "Jury Prize · Città di Cavriglia 2022", True),
    ("night-creature-2", P+"bugs world/sartori fabio-051073-night creature 2-2021-NA4.jpg", "Night Creature II", "", "macro", 2021, "", True),
    ("rhagonycha", P+"bugs world/Rhagonycha fulva  2026.jpg", "Rhagonycha fulva", "Soldier beetle over an iris", "macro", 2026, "Highly Commended · Asferico 2026", True),
    ("intruso", P+"bugs world/P7150858.jpg", "L'intruso", "The intruder", "macro", 2023, "Medal · Città di Chiavari 2023", False),
    ("libelloides", P+"bugs world/P5041626.jpg", "Libelloides", "Owlfly on a poppy bud", "macro", 2024, "", True),
    ("prigione", P+"bugs world/P5180639.jpg", "La prigione", "The prison", "macro", 2021, "Honourable Mention · Fotonoja 2021", False),
    ("ragno-volante", P+"bugs world/Sartori Fabio-051073-Ragno volante-2023-NA3.jpg", "Ragno volante", "Flying spider", "macro", 2023, "", False),
    ("fly", P+"bugs world/Fly 2025.jpg", "Fly", "Take-off among the grasses", "macro", 2025, "", False),
    ("open-closed", P+"bugs world/sartori fabio-051073-open, semiopem, closed-2024-LB2.jpg", "Open, semi-open, closed", "Damselflies", "macro", 2024, "", False),
    ("windows-bug", P+"bugs world/sartori fabio-051073-windows-2018.JPG", "Windows", "", "macro", 2018, "Finalist · FIAF Photo of the Year", False),
    ("vortici", P+"bugs world/Sartori Fabio-051073-vortici colorati-2024.jpg", "Vortici colorati", "Coloured vortex", "macro", 2024, "", False),
    ("walk-light", P+"bugs world/walk on the light 2024.jpg", "Walk on the Light", "", "macro", 2024, "", False),
    ("flying-ant", "fabiosar1962/2023-11-16_08-01-35_UTC_1.webp", "Flying Ant", "", "macro", 2021, "Gold · Bucovina 2023 · 1st prize · Trofeo Cupolone 2023", True),
    ("lanterne-rosse", "fabiosar1962/2024-03-02_08-58-35_UTC_2.jpg", "Lanterne rosse", "Red lanterns", "macro", 2023, "1st · Fotografare il Parco 2024", False),
    ('equilibristi', 'fabiosar1962/2023-06-09_08-55-09_UTC.webp', 'Gli equilibristi', 'The tightrope walkers', 'macro', 2023, '', True),
    ('ponte', 'fabiosar1962/2022-05-18_10-20-02_UTC.jpg', 'Il ponte', 'The bridge', 'macro', 2022, '', False),
    ('empusa', 'fabiosar1962/2025-08-16_08-20-44_UTC.jpg', 'Empusa pennata', 'Silhouette at sunset', 'macro', 2025, '', True),
    ('ameles', 'fabiosar1962/2023-09-11_09-15-25_UTC.jpg', 'Ameles', 'Mantis silhouette', 'macro', 2023, '', False),
    ('silhouette-mantids', 'fabiosar1962/2024-01-03_14-01-34_UTC.webp', 'Silhouette', '', 'macro', 2024, 'Winner · Photocrowd "Predators and Prey" 2023', False),
    ('deep-blue', 'fabiosar1962/2023-10-05_09-49-43_UTC.webp', 'Deep Blue', '', 'macro', 2023, '', False),
    ('brimstone', 'fabiosar1962/2023-06-01_14-14-21_UTC.webp', 'Cedronella', 'Brimstone butterfly', 'macro', 2023, '', False),
    ('ladybug', 'fabiosar1962/2024-02-26_10-16-16_UTC.webp', 'Aspettando la primavera', 'Waiting for spring', 'macro', 2024, '', False),
    ('colors', 'fabiosar1962/2024-03-12_07-18-31_UTC.webp', 'Colors', '', 'macro', 2024, '', False),
    ('flower-green', 'fabiosar1962/2024-04-08_09-09-15_UTC.webp', 'Flower', '', 'macro', 2024, '', False),
    ('snake', 'fabiosar1962/2024-07-10_08-20-26_UTC.webp', "Era un po' arrabbiato…", 'He was a little angry…', 'macro', 2024, '', False),
    ('profili', 'fabiosar1962/2024-08-05_09-28-09_UTC.webp', 'Profili', 'Profiles', 'macro', 2024, '', False),
    ('trumpet-ant', 'fabiosar1962/2024-11-10_10-22-46_UTC.jpg', 'Formica trombettiera', 'The trumpeter ant', 'macro', 2024, '', True),
    ('flying-ants', 'fabiosar1962/2025-02-04_08-18-46_UTC.jpg', 'Flying Ants', '', 'macro', 2025, '', True),
    ('spider-red', 'fabiosar1962/2025-05-31_09-46-21_UTC.jpg', 'Spider on Red', '', 'macro', 2025, '', False),
    ('damselfly', 'fabiosar1962/2025-06-18_09-55-30_UTC.jpg', 'Tanto non mi vedi…', "You can't see me anyway…", 'macro', 2025, '', False),
    ('ray-light', 'fabiosar1962/2024-02-03_15-09-27_UTC.webp', 'Under a Ray of Light', '', 'macro', 2024, '', False),
    ('bubbles', 'fabiosar1962/2026-06-08_08-47-13_UTC.webp', 'Ladybug', '', 'macro', 2026, '', False),
    ('calle', 'fabiosar1962/2025-05-24_08-34-11_UTC.jpg', 'Calle', 'Calla lilies', 'macro', 2025, '', False),
    # --- Night woods (studio sets) ---
    ("bosco-notte-3", P+"aurore boreali nel bosco/2024M23-B3-Sartori Fabio-nel bosco di notte 3 -2024.jpg", "Nel bosco di notte 3", "In the woods at night", "night", 2024, "FIAF Photo of the Year 2024", True),
    ("bosco-1", P+"nel bosco di notte/Copia di P3063502.jpg", "Nel bosco di notte", "", "night", 2024, "", True),
    ("bosco-2", P+"nel bosco di notte/Copia di P3073883.jpg", "Nel bosco di notte", "", "night", 2024, "", False),
    ("bosco-3", P+"nel bosco di notte/Copia di PA043154.jpg", "Nel bosco di notte", "", "night", 2024, "", False),
    ("bosco-4", P+"nel bosco di notte/Copia di PA214388.jpg", "Nel bosco di notte", "", "night", 2024, "", True),
    ("bosco-5", P+"nel bosco di notte/Copia di PA275233.jpg", "Nel bosco di notte", "", "night", 2024, "", False),
    ("bosco-6", P+"nel bosco di notte/PA244761.jpg", "Nel bosco di notte", "", "night", 2024, "", False),
    ("bosco-7", P+"nel bosco di notte/PB217044.jpg", "Nel bosco di notte", "", "night", 2024, "", False),
    ("bosco-8", P+"nel bosco di notte/Copia di PA103602.jpg", "Nel bosco di notte", "", "night", 2024, "", False),
    ("bosco-9", P+"nel bosco di notte/Copia di PA083456.jpg", "Nel bosco di notte", "", "night", 2024, "", False),
    ("bosco-10", P+"nel bosco di notte/Copia di P6070734.jpg", "Nel bosco di notte", "", "night", 2024, "", False),
    ("aurore-1", P+"aurore boreali nel bosco/Sartori Fabio-051073-aurore boreali-2025-portfolio1.jpg", "Aurore boreali", "Northern lights in the woods", "night", 2025, "2nd prize (portfolio) · Piano del Quercione 2026", True),
    ("aurore-2", P+"aurore boreali nel bosco/Sartori Fabio-051073-aurore boreali-2025-portfolio2.jpg", "Aurore boreali", "", "night", 2025, "", True),
    ("aurore-3", P+"aurore boreali nel bosco/Sartori Fabio-051073-aurore boreali-2025-portfolio3.jpg", "Aurore boreali", "", "night", 2025, "", False),
    ("aurore-6", P+"aurore boreali nel bosco/Sartori Fabio-051073-aurore boreali-2025-portfolio6.jpg", "Aurore boreali", "", "night", 2025, "", False),
    ("aurore-8", P+"aurore boreali nel bosco/Sartori Fabio-051073-aurore boreali-2025-portfolio8.jpg", "Aurore boreali", "", "night", 2025, "", False),
    ("aurore-9", P+"aurore boreali nel bosco/Sartori Fabio-051073-aurore boreali-2025-portfolio9.jpg", "Aurore boreali", "", "night", 2025, "", False),
    ("aurore-10", P+"aurore boreali nel bosco/Sartori Fabio-051073-aurore boreali-2025-portfolio10.jpg", "Aurore boreali", "", "night", 2025, "", False),
    ("aurore-11", P+"aurore boreali nel bosco/Sartori Fabio-051073-aurore boreali-2025-portfolio11.jpg", "Aurore boreali", "", "night", 2025, "", False),
    ("aurore-12", P+"aurore boreali nel bosco/Sartori Fabio-051073-aurore boreali-2025-portfolio12.jpg", "Aurore boreali", "", "night", 2025, "", False),
    ('red-lamps', 'fabiosar1962/2023-11-08_11-40-00_UTC.webp', 'Red Lamps', '', 'night', 2023, '', False),
    ('astronavi', 'fabiosar1962/2023-11-29_08-20-56_UTC.webp', 'Astronavi', 'Spaceships', 'night', 2023, '', False),
    ('radar', 'fabiosar1962/2024-10-19_08-39-29_UTC.webp', 'Il radar', '', 'night', 2024, '', False),
    ('green-light', 'fabiosar1962/2025-10-08_11-10-46_UTC.jpg', 'Green Light', '', 'night', 2025, '', True),
    ('bosco-2025', 'fabiosar1962/2025-12-18_08-18-13_UTC.jpg', 'Nel bosco di notte', '', 'night', 2025, '', False),
    ('duel', 'fabiosar1962/2026-07-06_16-00-40_UTC.jpg', 'Duel in the Woods', '', 'night', 2026, '', False),
    # --- Geothermal / industrial ---
    ("cathedral", P+"geothermal world/GEOTERMIA (14).jpg", "The Cathedral", "Inside a cooling tower", "geo", 2019, "Gold & 2nd place, Architecture · MIFA 2020", True),
    ("scalatore", P+"geothermal world/2023C3-A1-Sartori Fabio-lo scalatore-2022.jpg", "Lo scalatore", "The climber", "geo", 2022, "", True),
    ("tower-geometry", P+"geothermal world/GEOTERMIA (16).jpg", "Geometrie", "Looking up inside the tower", "geo", None, "", True),
    ("cloud-window", P+"geothermal world/GEOTERMIA (84).jpg", "Una nuvola", "A cloud framed by the tower", "geo", None, "", False),
    ("looking-up", P+"geothermal world/GEOTERMIA (160).jpg", "Sguardo in alto", "Looking up", "geo", None, "", False),
    ("three-men", P+"geothermal world/S62B0634.jpg", "Nella cattedrale", "Inside the cathedral", "geo", None, "", False),
    ("wellhead", P+"geothermal world/GEOTERMIA (142).jpg", "Il pozzo", "Working on a wellhead", "geo", None, "", True),
    ("pipes", P+"geothermal world/GEOTERMIA (133).jpg", "Torri e tubi", "Towers and pipes", "geo", None, "", False),
    ("tower-rainbow", P+"geothermal world/GEOTERMIA (169).jpg", "La torre e l'arcobaleno", "Tower and rainbow", "geo", None, "", False),
    ("soffione", P+"geothermal world/GEOTERMIA (28).jpg", "Soffione", "Steam vent in the hills", "geo", None, "", False),
    ("door", P+"geothermal world/P9200331.jpg", "The Door", "", "geo", 2018, "", False),
    ("maintenance", P+"geothermal world/PA171745.jpg", "Manutenzione", "Maintenance", "geo", None, "", False),
    ("welder", P+"geothermal world/PC021843.jpg", "Il saldatore", "The welder", "geo", None, "", False),
    ("drone", P+"geothermal world/DJI_0026.jpg", "Dall'alto", "Fumaroles from above", "geo", None, "", False),
    ("sunrise-steam", P+"geothermal world/PB050128.jpg", "Alba di vapore", "Steam at dawn", "geo", None, "", False),
    ("steam-valley", P+"geothermal world/PB169115-.jpg", "Terre del vapore", "Lands of steam", "geo", None, "", False),
    ("golden-steam", P+"geothermal world/PB220562.jpg", "Controluce", "Backlit vapours", "geo", None, "", False),
    ("blue-steam", P+"geothermal world/PB300690.jpg", "Ora blu", "Blue hour", "geo", None, "", False),
    ("san-federigo", P+"geothermal world/San Federigo6.jpg", "San Federigo", "", "geo", None, "", False),
    ('milky-tower', 'fabiosar1962/2023-11-28_13-30-19_UTC.webp', 'La torre e la Via Lattea', 'The tower and the Milky Way', 'geo', 2023, '', True),
    ('biancane', 'fabiosar1962/2025-02-24_08-22-14_UTC.jpg', 'Le Biancane', '', 'geo', 2025, '', False),
    # --- Landscape ---
    ("crete", P+"paesaggi/crete 2024.jpg", "Crete", "Crete Senesi", "land", 2024, "", True),
    ("greggi-1", P+"paesaggi/sartori fabio-051073-greggi nelle crete 1-2020.jpg", "Greggi nelle crete I", "Flocks in the Crete", "land", 2020, "", False),
    ("greggi-2", P+"paesaggi/sartori fabio-051073-greggi nelle crete 2-2020.jpg", "Greggi nelle crete II", "", "land", 2020, "", False),
    ("boccale", P+"paesaggi/Boccale_2023_S62B8954.jpg", "Boccale", "", "land", 2023, "", False),
    ("casa-rossa", P+"paesaggi/Casa Rossa 2024.jpg", "Casa Rossa", "", "land", 2024, "", False),
    ("hills", P+"paesaggi/P4101746.jpg", "Colline", "Tuscan hills", "land", None, "", False),
    ("belvedere", P+"paesaggi/P9210866 Belvedere 2025.jpg", "Belvedere", "", "land", 2025, "", False),
    ("morning", P+"paesaggi/PA234030.jpg", "Mattino in Toscana", "Tuscan morning", "land", None, "", False),
    ("sea-dusk", P+"paesaggi/S62B0928.jpg", "Crepuscolo", "Dusk on the sea", "land", None, "", False),
    ("perelli", P+"paesaggi/Sartori Fabio-051073- Perelli-2024.jpg", "Perelli", "", "land", 2024, "", False),
    # --- Street & urban ---
    ("mascagni", P+"street & urban/A3-geotermico-Terrazza Mascagni.jpg", "Terrazza Mascagni", "Livorno", "street", None, "", True),
    ("red-blue", P+"street & urban/sartori fabio-051073-red & blue-2018.jpg", "Red & Blue", "", "street", 2018, "", True),
    ("accordion", P+"street & urban/PA180661.jpg", "La fisarmonica", "The accordionist", "street", None, "", False),
    ("parakeets", P+"street & urban/PA123783-.jpg", "Parrocchetti", "Feeding the parakeets", "street", None, "", False),
    ("bench", P+"street & urban/PA123847-.jpg", "City", "", "street", None, "", False),
    ("three", P+"street & urban/PA154506.jpg", "Righe", "Stripes", "street", None, "", False),
    ("riflessi-1", P+"street & urban/PA181292.jpg", "Riflessi I", "Reflections", "street", 2025, "", False),
    ("riflessi-2", P+"street & urban/PA181328.jpg", "Riflessi II", "Reflections", "street", 2025, "", False),
    ("shopping", P+"street & urban/P3210219.jpg", "Vetrina", "Window shopping", "street", None, "", False),
    ("pause", P+"street & urban/P5220461.jpg", "Pausa", "", "street", None, "", False),
    ("gallery", P+"street & urban/PA133944.jpg", "Galleria", "", "street", None, "", False),
    ("old-new", P+"street & urban/PA134024-.jpg", "Vecchio e nuovo", "Old and new", "street", None, "", False),
    ("shard", P+"street & urban/PA134034.jpg", "Southbank", "London", "street", None, "", False),
    ("finestre", P+"street & urban/WINDOWS.jpg", "Finestre", "Windows", "street", None, "", False),
]

# Italian subtitle and award note, by photo id: id -> (subtitle_it, note_it).
# Missing ids fall back to "" (no subtitle / no note) on the Italian pages.
IT = {
    "swept-away": ("Una formica aggrappata al pappo di un seme", "Highly Commended · Wildlife Photographer of the Year 2026"),
    "night-creature": ("Silhouette di mantide contro la luna", "Premio della giuria · Città di Cavriglia 2022"),
    "rhagonycha": ("Coleottero sopra un iris", "Highly Commended · Asferico 2026"),
    "intruso": ("", "Medaglia · Città di Chiavari 2023"),
    "libelloides": ("Ascalafo su un bocciolo di papavero", ""),
    "prigione": ("", "Menzione d'onore · Fotonoja 2021"),
    "fly": ("Decollo tra le erbe", ""),
    "open-closed": ("Damigelle", ""),
    "windows-bug": ("", "Finalista · Foto dell'Anno FIAF"),
    "flying-ant": ("", "Oro · Bucovina 2023 · 1° premio · Trofeo Cupolone 2023"),
    "lanterne-rosse": ("", "1° classificato · Fotografare il Parco 2024"),
    "empusa": ("Silhouette al tramonto", ""),
    "ameles": ("Silhouette di mantide", ""),
    "silhouette-mantids": ("", "Vincitore · Photocrowd \"Predators and Prey\" 2023"),
    "deep-blue": ("", ""),
    "brimstone": ("", ""),
    "spider-red": ("Ragno sul rosso", ""),
    "calle": ("", ""),
    "bosco-notte-3": ("", "Foto dell'Anno FIAF 2024"),
    "aurore-1": ("", "2° premio portfolio · Piano del Quercione 2026"),
    "red-lamps": ("Lanterne rosse", ""),
    "green-light": ("Luce verde", ""),
    "duel": ("Duello nel bosco", ""),
    "cathedral": ("All'interno di una torre di raffreddamento", "Oro e 2° posto, Architettura · MIFA 2020"),
    "tower-geometry": ("Lo sguardo verso l'alto, dentro la torre", ""),
    "cloud-window": ("Una nuvola incorniciata dalla torre", ""),
    "wellhead": ("Al lavoro su una testa di pozzo", ""),
    "tower-rainbow": ("", ""),
    "soffione": ("Vapore tra le colline", ""),
    "door": ("La porta", ""),
    "drone": ("Fumarole viste dall'alto", ""),
    "crete": ("Crete Senesi", ""),
    "hills": ("Colline toscane", ""),
    "sea-dusk": ("", ""),
    "mascagni": ("Livorno", ""),
    "parakeets": ("Pranzo per i parrocchetti", ""),
    "bench": ("", ""),
    "riflessi-1": ("Valencia", ""),
    "riflessi-2": ("Valencia", ""),
    "shard": ("Londra", ""),
    "fly": ("Decollo tra le erbe", ""),
}

# Non-gallery images used on pages
EXTRA = [
    ("portrait", "fabiosar1962/2026-10-14_08-39-42_UTC_1.jpg"),
]


def export(img_id, src):
    im = Image.open(ROOT / src)
    im = ImageOps.exif_transpose(im).convert("RGB")
    w, h = im.size
    for key, edge in SIZES.items():
        out = OUT / f"{img_id}-{key}.webp"
        c = im.copy()
        c.thumbnail((edge, edge), Image.LANCZOS)
        if not out.exists():
            c.save(out, "WEBP", quality=82 if key == "l" else 78, method=6)
    return w, h


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = []
    for pid, src, title, sub, cat, year, note, feat in PHOTOS:
        w, h = export(pid, src)
        data.append({"id": pid, "t": title, "s": sub, "c": cat, "y": year,
                     "n": note, "f": feat, "r": round(w / h, 4),
                     "si": IT.get(pid, ("", ""))[0], "ni": IT.get(pid, ("", ""))[1]})
        print("ok", pid)
    for pid, src in EXTRA:
        export(pid, src)
    js = "// Generated by scripts/build_images.py — edit the list there, not here.\nwindow.PHOTOS = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n"
    (ROOT / "site" / "js" / "photos.js").write_text(js, encoding="utf-8")


if __name__ == "__main__":
    main()
