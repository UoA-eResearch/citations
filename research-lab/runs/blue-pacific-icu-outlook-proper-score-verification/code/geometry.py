"""Island-group geometry for verification (frozen before any precipitation data are read).

Each ICU island group is represented by the inhabited islands (or main towns) listed below, as (name, lat, lon) in
degrees, lon east-positive in -180..180. A group's truth is the mean of the truth-grid cells that contain any of
its points (each cell counted once). Coordinates are checked against Natural Earth 10m polygons by
code/check_geometry.py (each point must lie within 25 km of land of the stated country or territory).

Raw table names are mapped to these canonical groups by ALIASES (keys are lower-case letters only, so pdftotext's
stray spaces and ligature damage do not matter). A name absent from ALIASES is reported and its rows are excluded
(plan section 2).
"""
GROUPS = {
    "Papua New Guinea": ("PNG", [("Port Moresby", -9.44, 147.18), ("Lae", -6.72, 147.00), ("Madang", -5.22, 145.79),
                                 ("Wewak", -3.55, 143.63), ("Mount Hagen", -5.86, 144.23), ("Daru", -9.07, 143.21),
                                 ("Alotau", -10.31, 150.46), ("Rabaul", -4.20, 152.17), ("Kavieng", -2.57, 150.80),
                                 ("Lorengau", -2.03, 147.27), ("Buka", -5.43, 154.67)]),
    "Solomon Islands": ("SLB", [("Honiara", -9.43, 159.95), ("Auki", -8.77, 160.70), ("Gizo", -8.10, 156.84),
                                ("Kirakira", -10.45, 161.92), ("Lata", -10.73, 165.84), ("Taro", -6.71, 156.40)]),
    "Vanuatu (North)": ("VUT", [("Luganville", -15.52, 167.18), ("Sola", -13.88, 167.55), ("Lakatoro", -16.11, 167.42),
                                ("Ambae", -15.40, 167.83)]),
    "Vanuatu (South)": ("VUT", [("Port Vila", -17.73, 168.32), ("Lenakel", -19.53, 169.27), ("Erromango", -18.80, 169.10),
                                ("Aneityum", -20.20, 169.78)]),
    "New Caledonia": ("NCL", [("Noumea", -22.27, 166.46), ("Kone", -21.06, 164.86), ("Poindimie", -20.94, 165.33),
                              ("Lifou", -20.92, 167.27), ("Mare", -21.50, 167.98)]),
    "Fiji": ("FJI", [("Suva", -18.14, 178.44), ("Nadi", -17.80, 177.42), ("Labasa", -16.43, 179.37),
                     ("Kadavu", -19.05, 178.18), ("Lakeba", -18.20, -178.82)]),
    "Tonga": ("TON", [("Nuku'alofa", -21.14, -175.20), ("Lifuka", -19.80, -174.35), ("Neiafu", -18.65, -173.98),
                      ("Niuatoputapu", -15.96, -173.76)]),
    "Niue": ("NIU", [("Alofi", -19.06, -169.92)]),
    "Samoa": ("WSM", [("Apia", -13.83, -171.76), ("Salelologa", -13.73, -172.21)]),
    "American Samoa": ("ASM", [("Pago Pago", -14.28, -170.70), ("Ta'u", -14.24, -169.47)]),
    "Wallis & Futuna": ("WLF", [("Mata-Utu", -13.28, -176.17), ("Leava", -14.29, -178.16)]),
    "Tuvalu": ("TUV", [("Funafuti", -8.52, 179.20), ("Nanumea", -5.67, 176.13), ("Nui", -7.21, 177.15),
                       ("Niulakita", -10.79, 179.48)]),
    "Tokelau": ("TKL", [("Atafu", -8.54, -172.52), ("Nukunonu", -9.17, -171.81), ("Fakaofo", -9.37, -171.21)]),
    "Kiribati (Gilbert Islands)": ("KIR", [("Tarawa", 1.33, 172.98), ("Butaritari", 3.07, 172.79), ("Abemama", 0.47, 173.85),
                                           ("Tabiteuea", -1.35, 174.88), ("Arorae", -2.64, 176.82)]),
    "Kiribati (Phoenix Islands)": ("KIR", [("Kanton", -2.81, -171.67), ("Enderbury", -3.13, -171.08), ("Nikumaroro", -4.67, -174.52)]),
    "Kiribati (Line Islands)": ("KIR", [("Kiritimati", 1.87, -157.43), ("Tabuaeran", 3.86, -159.34), ("Teraina", 4.68, -160.38)]),
    "Cook Islands (Northern)": ("COK", [("Tongareva", -9.01, -158.05), ("Manihiki", -10.42, -161.00), ("Rakahanga", -10.03, -161.09),
                                        ("Pukapuka", -10.88, -165.85), ("Nassau", -11.56, -165.42)]),
    "Cook Islands (Southern)": ("COK", [("Rarotonga", -21.23, -159.78), ("Aitutaki", -18.86, -159.79), ("Mangaia", -21.92, -157.93),
                                        ("Atiu", -19.99, -158.12), ("Mauke", -20.16, -157.34)]),
    "Society Islands": ("PYF", [("Papeete", -17.54, -149.57), ("Raiatea", -16.83, -151.44), ("Bora Bora", -16.50, -151.74),
                                ("Huahine", -16.73, -151.03), ("Maupiti", -16.45, -152.25)]),
    "Tuamotu Islands": ("PYF", [("Rangiroa", -15.13, -147.65), ("Takapoto", -14.63, -145.20), ("Fakarava", -16.30, -145.62),
                                ("Anaa", -17.35, -145.51), ("Makemo", -16.63, -143.57), ("Hao", -18.08, -140.95)]),
    "Marquesas": ("PYF", [("Taiohae", -8.91, -140.10), ("Atuona", -9.80, -139.03), ("Ua Pou", -9.40, -140.08)]),
    "Austral Islands": ("PYF", [("Tubuai", -23.37, -149.47), ("Rurutu", -22.45, -151.35), ("Raivavae", -23.87, -147.66),
                                ("Rapa", -27.62, -144.33)]),  # Rimatara dropped: not in Natural Earth 10m, so unverifiable
    "Pitcairn Islands": ("PCN", [("Adamstown", -25.07, -130.10)]),
    "Federated States of Micronesia": ("FSM", [("Palikir", 6.92, 158.16), ("Weno", 7.45, 151.85), ("Colonia", 9.51, 138.13),
                                               ("Kosrae", 5.32, 162.98)]),
    "Palau": ("PLW", [("Koror", 7.34, 134.48), ("Melekeok", 7.49, 134.63)]),
    "Marshall Islands": ("MHL", [("Majuro", 7.09, 171.38), ("Kwajalein", 8.72, 167.73), ("Jaluit", 5.92, 169.64),
                                 ("Wotje", 9.46, 170.24)]),
    "Nauru": ("NRU", [("Yaren", -0.55, 166.92)]),
    "Guam": ("GUM", [("Hagatna", 13.48, 144.75)]),
    "Northern Marianas": ("MNP", [("Saipan", 15.18, 145.75), ("Tinian", 15.00, 145.63), ("Rota", 14.15, 145.21)]),
}

# Composite groups used by earlier tables, defined as unions of the groups above.
COMPOSITE = {
    "Vanuatu": ["Vanuatu (North)", "Vanuatu (South)"],
    "Kiribati (Western)": ["Kiribati (Gilbert Islands)"],
    # Eastern = Line Islands: the Nov 2018 table lists "Kiribati (Eastern)" beside "Central Kiribati (Phoenix)".
    "Kiribati (Eastern)": ["Kiribati (Line Islands)"],
    "Society & Tuamotu Islands": ["Society Islands", "Tuamotu Islands"],  # one combined row in 2001-02 tables
}


def key(name):
    return "".join(ch for ch in name.lower() if ch.isalpha())


ALIASES = {key(g): g for g in list(GROUPS) + list(COMPOSITE)}
ALIASES.update({key(a): g for a, g in [
    ("Cook Islands Northern", "Cook Islands (Northern)"), ("Northern Cook Islands", "Cook Islands (Northern)"),
    ("Cook Islands Southern", "Cook Islands (Southern)"), ("Southern Cook Islands", "Cook Islands (Southern)"),
    ("Vanuatu North", "Vanuatu (North)"), ("Northern Vanuatu", "Vanuatu (North)"),
    ("Vanuatu South", "Vanuatu (South)"), ("Southern Vanuatu", "Vanuatu (South)"),
    ("Kiribati: Gilbert Islands", "Kiribati (Gilbert Islands)"), ("Gilbert Islands", "Kiribati (Gilbert Islands)"),
    ("Kiribati: Phoenix Islands", "Kiribati (Phoenix Islands)"), ("Phoenix Islands", "Kiribati (Phoenix Islands)"),
    ("Kiribati: Line Islands", "Kiribati (Line Islands)"), ("Line Islands", "Kiribati (Line Islands)"),
    ("Western Kiribati", "Kiribati (Western)"), ("Eastern Kiribati", "Kiribati (Eastern)"),
    ("FSM", "Federated States of Micronesia"), ("Micronesia", "Federated States of Micronesia"),
    ("Pitcairn Island", "Pitcairn Islands"), ("Pitcairn", "Pitcairn Islands"),
    ("Wallis and Futuna", "Wallis & Futuna"), ("Marquesas Islands", "Marquesas"),
    ("Tuamotu", "Tuamotu Islands"), ("Tuamotu Archipelago", "Tuamotu Islands"), ("Tuamotu/Gambier Islands", "Tuamotu Islands"),
    ("Austral", "Austral Islands"), ("Society", "Society Islands"), ("PNG", "Papua New Guinea"),
    ("Northern Mariana Islands", "Northern Marianas"), ("CNMI", "Northern Marianas"), ("Naoero", "Nauru"),
    ("Solomons", "Solomon Islands"), ("Central Kiribati (Phoenix)", "Kiribati (Phoenix Islands)"),
    ("Central Kiribati", "Kiribati (Phoenix Islands)"), ("Kiribati (Central)", "Kiribati (Phoenix Islands)"),
    ("N. Marianas", "Northern Marianas"),
    # spelling variants and typos printed in the tables themselves
    ("Austral Island", "Austral Islands"), ("Society Island", "Society Islands"), ("Tuamotu Island", "Tuamotu Islands"),
    ("Marquesas Island", "Marquesas"), ("Maquesas", "Marquesas"), ("Papua New Guniea", "Papua New Guinea"),
    ("Papua-New Guinea", "Papua New Guinea"), ("Tokelau Islands", "Tokelau"), ("Nothern Cook Islands", "Cook Islands (Northern)"),
    ("Society & Tuamoto Islands", "Society & Tuamotu Islands"), ("Society and Tuamotu Islands", "Society & Tuamotu Islands"),
    ("Wallis Futuna", "Wallis & Futuna"), ("Tuamoto Islands", "Tuamotu Islands"), ("Kiribati (Phoenix)", "Kiribati (Phoenix Islands)"),
    ("Kiribati (Gilbert)", "Kiribati (Gilbert Islands)"), ("Kiribati (Line)", "Kiribati (Line Islands)"),
]})


def points(group):
    """All (name, lat, lon) points of a canonical or composite group."""
    if group in GROUPS:
        return GROUPS[group][1]
    return [p for g in COMPOSITE[group] for p in GROUPS[g][1]]
