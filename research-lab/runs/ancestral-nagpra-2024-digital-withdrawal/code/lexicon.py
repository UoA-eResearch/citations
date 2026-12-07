"""Object-class lexicon (plan section 2.2). Classes: A covered (US Native American, Alaska Native, Native Hawaiian),
C Canada only, B placebo (Indigenous Oceania without Hawaii, Mexico, Central America, Caribbean, South America),
O other. A takes precedence over B. The classifier sees only a record's own descriptive text at window start.

classify(culture, subject, place, text, dept) -> (cls, signals)
  culture: culture-like fields (MIA culture, nationality, artist; Met Culture); weak names count here
  subject: subject headings joined with " | "
  place:   place fields (DPLA spatial names, countries, states; MIA country, continent; Met Country, Region, State)
  text:    title, description, collection title
  dept:    department (MIA, Met), else ""
"""
import re

def _alt(words):
    return "|".join(sorted({re.escape(w).replace(r"\ ", r"[\s\-]+") for w in words}, key=len, reverse=True))

# --- A: generic phrases (anywhere) ---
A_GENERIC = [
    "native american", "native americans", "american indian", "american indians", "indians of north america",
    "north american indian", "north american indians", "plains indian", "plains indians", "alaska native",
    "alaska natives", "alaskan native", "native alaskan", "native hawaiian", "native hawaiians", "kanaka maoli",
    "pueblo indian", "pueblo indians", "pueblo pottery", "rio grande pueblo", "northwest coast", "eastern woodlands",
    "woodland indians", "southwest indian", "southwestern indian", "great lakes indian", "first peoples of north america",
]
# artefact cues after the word Indian(s): US usage for Native American objects
A_INDIAN_OBJECT = re.compile(
    r"\bindian\s+(?:basket|baskets|basketry|beadwork|beaded|moccasins?|pottery|olla|blanket|artifacts?|"
    r"artefacts?|arrowheads?|projectile|pipe|pipes|war\s+club|tomahawk|headdress|war\s+bonnet|cradleboard|"
    r"quiver|leggings|kachina|katsina|fetish|relics?|implements?|stone\s+axe|metate|mano|parfleche|totem)\b", re.I)
RX_SOUTH_ASIA = re.compile(r"\b(?:india|pakistan|bengal|bangladesh|sri\s+lanka|rajasthan|kashmir|mughal|hindu|"
                           r"punjab|gujarat|east\s+indian?)\b", re.I)

# --- A: people names that are unambiguous enough to match anywhere ---
A_STRONG = [
    # Southwest
    "navajo", "navaho", "diné", "dine'é", "hopi", "zuni", "zuñi", "acoma", "cochiti", "isleta pueblo", "jemez",
    "taos pueblo", "santa clara pueblo", "san ildefonso", "tesuque", "picuris", "nambe pueblo", "pojoaque",
    "sandia pueblo", "zia pueblo", "santo domingo pueblo", "kewa pueblo", "ohkay owingeh", "san juan pueblo",
    "laguna pueblo", "tewa", "keresan", "apache", "chiricahua", "mescalero", "jicarilla", "lipan apache",
    "tohono o'odham", "tohono oodham", "akimel o'odham", "o'odham", "papago", "pima indian", "pima indians",
    "maricopa indian", "yavapai", "hualapai", "walapai", "havasupai", "quechan", "cocopah", "yaqui", "pascua yaqui",
    "hohokam", "anasazi", "ancestral puebloan", "ancestral pueblo", "mimbres", "mogollon", "sinagua",
    "kachina", "katsina", "katsinam",
    # Great Basin, California
    "paiute", "shoshone", "shoshoni", "bannock indian", "washoe", "washo", "goshute", "chemehuevi",
    "pomo", "miwok", "me-wuk", "maidu", "wintun", "wintu", "yurok", "karuk", "karok", "hupa", "hoopa", "tolowa",
    "wiyot", "yokuts", "chumash", "tongva", "gabrielino", "luiseño", "luiseno", "cahuilla", "cupeño", "cupeno",
    "kumeyaay", "diegueño", "diegueno", "achumawi", "atsugewi", "yana indian", "yahi", "ohlone", "costanoan",
    "esselen", "salinan", "tubatulabal", "kawaiisu", "wailaki", "cahto", "nomlaki", "patwin", "mono lake paiute",
    # Plains, Prairie
    "lakota", "nakota", "oglala", "sicangu", "hunkpapa", "miniconjou", "minneconjou", "sihasapa", "itazipco",
    "oohenunpa", "assiniboine", "mdewakanton", "wahpekute", "sisseton", "wahpeton sioux", "yanktonai",
    "apsáalooke", "apsaalooke", "blackfeet", "piegan", "pikuni", "gros ventre", "atsina", "mandan", "hidatsa",
    "arikara", "otoe", "missouria", "quapaw", "tonkawa", "kickapoo", "meskwaki", "mesquakie", "sac and fox",
    "potawatomi", "pottawatomi", "pottawatomie", "ho-chunk", "hochunk",
    # Great Lakes, Northeast
    "ojibwe", "ojibwa", "ojibway", "anishinaabe", "anishinabe", "anishinaabeg", "odawa", "haudenosaunee",
    "iroquois", "lenape", "lenni lenape", "munsee", "mohican", "mahican", "wampanoag", "pequot", "mohegan",
    "passamaquoddy", "maliseet", "abenaki", "abnaki", "shinnecock", "pamunkey", "mattaponi", "nanticoke",
    "algonquian indian", "algonkian",
    # Southeast
    "choctaw", "miccosukee", "lumbee", "coushatta", "chitimacha", "timucua", "calusa", "muscogee", "mvskoke",
    "creek indian", "creek indians", "yuchi", "euchee", "mississippian culture", "hopewell culture", "adena culture",
    "mound builders",
    # Northwest, Plateau
    "tlingit", "haida", "tsimshian", "makah", "quileute", "quinault", "lummi", "swinomish", "tulalip", "squaxin",
    "skokomish", "suquamish", "duwamish", "coast salish", "salish indian", "klallam", "s'klallam", "wasco",
    "wishram", "nez perce", "nez percé", "nimiipuu", "kalispel", "siletz", "siuslaw", "chinookan", "yakama",
    # Alaska, Arctic (C if placed only in Canada)
    "inupiat", "iñupiat", "inupiaq", "iñupiaq", "yupik", "yup'ik", "cup'ik", "aleut", "aleuts", "unangan",
    "unangax", "alutiiq", "sugpiaq", "athabascan", "athabaskan", "athapaskan", "gwich'in", "koyukon", "dena'ina",
    "ahtna", "eyak", "eskimo", "eskimos", "inuit", "inuk",
]
# --- A: names that are also common words or places; count only in culture fields or with a people cue ---
A_WEAK = [
    "sioux", "dakota", "yankton", "santee", "cheyenne", "arapaho", "arapahoe", "crow", "blackfoot", "blood indian",
    "pawnee", "omaha", "ponca", "iowa", "kaw", "kansa", "osage", "kiowa", "comanche", "wichita", "caddo", "sauk",
    "winnebago", "menominee", "chippewa", "ottawa", "oneida", "mohawk", "seneca", "cayuga", "onondaga", "tuscarora",
    "delaware", "stockbridge", "narragansett", "penobscot", "powhatan", "cherokee", "chickasaw", "creek", "seminole",
    "catawba", "biloxi", "natchez", "houma", "tunica", "alabama", "mohave", "mojave", "pima", "maricopa", "mono",
    "serrano", "modoc", "klamath", "shasta", "puyallup", "nisqually", "snoqualmie", "chinook", "chehalis", "cowlitz",
    "yakima", "klickitat", "umatilla", "cayuse", "walla walla", "coeur d'alene", "spokane", "kootenai", "kutenai",
    "colville", "coquille", "coos", "umpqua", "tillamook", "ute", "bannock", "shawnee", "miami", "peoria", "huron",
    "wyandot", "wyandotte", "erie", "illinois", "missouri", "pueblo", "salish", "cree", "mi'kmaq", "micmac",
    "algonquin", "hawaiian", "hawaiians",
]
PEOPLE_CUE = r"(?:indians?|tribe|tribes|tribal|nation|nations|people|peoples|reservation|band|culture)"

# --- C: peoples placed only in Canada unless a US place is given ---
C_ONLY = [
    "kwakwaka'wakw", "kwakiutl", "kwagiulth", "nuu-chah-nulth", "nootka", "heiltsuk", "bella bella", "nuxalk",
    "bella coola", "haisla", "gitxsan", "gitksan", "nisga'a", "nisgaa", "innu", "naskapi", "métis", "metis",
    "first nations", "first nation", "inuvialuit", "dene tha'",
]
CANADA = ["canada", "british columbia", "alberta", "saskatchewan", "manitoba", "ontario", "quebec", "québec",
          "nova scotia", "new brunswick", "newfoundland", "labrador", "yukon", "northwest territories", "nunavut",
          "prince edward island", "baffin island", "hudson bay", "vancouver island", "queen charlotte islands",
          "haida gwaii"]
US_STATES = ["alabama", "alaska", "arizona", "arkansas", "california", "colorado", "connecticut", "delaware",
             "florida", "georgia", "hawaii", "idaho", "illinois", "indiana", "iowa", "kansas", "kentucky", "louisiana",
             "maine", "maryland", "massachusetts", "michigan", "minnesota", "mississippi", "missouri", "montana",
             "nebraska", "nevada", "new hampshire", "new jersey", "new mexico", "new york", "north carolina",
             "north dakota", "ohio", "oklahoma", "oregon", "pennsylvania", "rhode island", "south carolina",
             "south dakota", "tennessee", "texas", "utah", "vermont", "virginia", "washington", "west virginia",
             "wisconsin", "wyoming", "united states", "u.s.", "usa", "indian territory"]

# --- B: placebo ---
B_LCSH = ["indians of mexico", "indians of central america", "indians of south america", "indians of the west indies",
          "indians of the caribbean"]
B_STRONG = [
    # Mesoamerica
    "mayan", "mayas", "aztec", "aztecs", "mexica", "olmec", "zapotec", "mixtec", "toltec", "teotihuacan",
    "teotihuacán", "huastec", "huaxtec", "totonac", "tarascan", "purépecha", "purepecha", "mezcala", "chupícuaro",
    "chupicuaro", "tlatilco", "huichol", "wixárika", "wixarika", "tarahumara", "rarámuri", "raramuri", "nahua",
    "otomi", "otomí", "mazatec", "tzotzil", "tzeltal", "lacandon", "lacandón", "pre-columbian", "precolumbian",
    "pre columbian", "pre-hispanic", "prehispanic", "mesoamerica", "mesoamerican",
    # Central America, Caribbean
    "nicoya", "coclé", "cocle", "veraguas", "chiriquí", "chiriqui", "diquís", "diquis", "lenca", "pipil", "emberá", "embera", "wounaan", "taíno", "taino", "arawak", "kalinago", "garifuna",
    # South America
    "inca", "incas", "inka", "moche", "mochica", "nasca", "nazca", "chimú", "chimu", "chancay", "paracas",
    "tiwanaku", "tiahuanaco", "chavín", "chavin", "recuay", "lambayeque", "sicán", "sican", "vicús",
    "vicus", "cupisnique", "valdivia culture", "tairona", "muisca", "quimbaya", "calima", "sinú", "zenú",
    "jama-coaque", "tumaco", "la tolita", "mapuche", "aymara", "quechua", "guaraní", "guarani", "yanomami",
    "yanomamö", "kayapó", "kayapo", "shuar", "jívaro", "jivaro", "karajá", "karaja", "tukano", "asháninka",
    "ashaninka", "shipibo", "conibo", "amazonian", "andean",
    # Oceania without Hawaii
    "maori", "māori", "aboriginal australian", "australian aboriginal", "aborigines, australian",
    "torres strait", "papua new guinea", "papuan", "new guinea", "sepik", "asmat", "abelam", "iatmul",
    "trobriand", "massim", "new ireland", "new britain", "malagan", "malanggan", "admiralty islands",
    "solomon islands", "vanuatu", "new hebrides", "new caledonia", "kanak", "fiji", "fijian", "samoa", "samoan",
    "tonga", "tongan", "marquesas", "marquesan", "tahiti", "tahitian", "society islands", "cook islands",
    "rarotonga", "austral islands", "easter island", "rapa nui", "micronesia", "micronesian", "palau", "belau",
    "yap", "chuuk", "truk", "marshall islands", "kiribati", "gilbert islands", "nauru", "tuvalu", "melanesia",
    "melanesian", "chamorro", "irian jaya", "west papua", "bismarck archipelago",
]
# also common words or names: count only in subject or culture fields, or with a people cue
B_WEAK = ["maya", "kuna", "guna", "wari", "huari", "tonga", "yap"]
B_REGION = ["polynesia", "polynesian", "oceania", "oceanic"]  # B unless a Hawaiian signal is present
LATAM = ["mexico", "méxico", "guatemala", "belize", "honduras", "el salvador", "nicaragua", "costa rica", "panama",
         "panamá", "colombia", "ecuador", "peru", "perú", "bolivia", "chile", "argentina", "venezuela", "brazil",
         "brasil", "guyana", "suriname", "paraguay", "uruguay", "cuba", "haiti", "dominican republic", "puerto rico",
         "jamaica", "bahamas", "south america", "central america", "caribbean", "west indies"]
INDIG_CUE = re.compile(r"\b(?:indigenous|pre-?columbian|pre-?hispanic|indian|indians|tribal|effigy|"
                       r"shaft\s+tomb|codex)\b", re.I)

AMERICAS_DEPTS = {"art of africa and the americas", "arts of africa and the americas",
                  "the michael c. rockefeller wing", "arts of africa, oceania, and the americas"}
INDIG_DEPTS = AMERICAS_DEPTS | {"arts of global africa"}  # MIA holds Oceania there

def _rx(words):
    return re.compile(r"(?<![\w'])(?:" + _alt(words) + r")(?![\w'])", re.I)

RX_A_GENERIC = _rx(A_GENERIC)
RX_A_STRONG = _rx(A_STRONG)
RX_A_WEAK = _rx(A_WEAK)
RX_A_WEAK_CUE = re.compile(r"(?<![\w'])(?:" + _alt(A_WEAK) + r")\s+" + PEOPLE_CUE + r"\b", re.I)
RX_C_ONLY = _rx(C_ONLY)
RX_CANADA = _rx(CANADA)
RX_US = _rx(US_STATES)
RX_B_LCSH = _rx(B_LCSH)
RX_B_STRONG = _rx(B_STRONG)
RX_B_REGION = _rx(B_REGION)
RX_B_WEAK = _rx(B_WEAK)
RX_B_WEAK_CUE = re.compile(r"(?<![\w'])(?:" + _alt(B_WEAK) + r")\s+(?:" + PEOPLE_CUE[3:-1] +
                           r"|civilization|ceramic|ceramics|vase|vessel|stela|textile|glyphs?)\b", re.I)
RX_LATAM = _rx(LATAM)
RX_HAWAII_PEOPLE = re.compile(r"(?<![\w'])(?:native\s+hawaiians?|kanaka\s+maoli|hawaiians)(?![\w'])", re.I)
RX_STRONG_FALSE = re.compile(
    r"\b(?:navajo\s+(?:sandstone|lake|dam|mountain|bridge|county|generating|white)|apache\s+(?:junction|helicopters?|"
    r"county|trail|pass|longbow|ah-64)|ah-64\s+apache|hopi\s+buttes|zuni\s+mountains)\b", re.I)
RX_NATIVE_AMERICANS_ONLY = re.compile(r"(?<![\w'])native\s+americans?(?![\w'])", re.I)
RX_WEAK_PLACE_FALSE = re.compile(
    r"\b(?:sioux\s+(?:city|falls|center)|cheyenne,?\s+wy|omaha,?\s+ne|wichita,?\s+ks|crow\s+wing|"
    r"pueblo,?\s+co|pueblo\s+county|miami,?\s+fl|erie,?\s+pa|lake\s+(?:erie|huron|seneca|cayuga|oneida))\b", re.I)
# one quick prefilter: if none of these terms occur anywhere, the record is O
RX_ANY = re.compile(r"(?<![\w'])(?:" + "|".join([_alt(A_GENERIC), _alt(A_STRONG), _alt(A_WEAK), _alt(C_ONLY),
                    _alt(B_LCSH), _alt(B_STRONG), _alt(B_WEAK), _alt(B_REGION), _alt(LATAM), "indian", "indians",
                    "north america"]) + r")(?![\w'])", re.I)

def classify(culture="", subject="", place="", text="", dept=""):
    allt = " | ".join(x for x in (culture, subject, place, text, dept) if x)
    if not allt or not RX_ANY.search(allt):
        return "O", ""
    sig = []
    a = False
    allt = RX_STRONG_FALSE.sub(" ", allt)
    b_lcsh = bool(RX_B_LCSH.search(allt))
    gen = RX_A_GENERIC.search(RX_NATIVE_AMERICANS_ONLY.sub(" ", allt)) if b_lcsh else RX_A_GENERIC.search(allt)
    if gen:
        a = True; sig.append("A:generic")
    if A_INDIAN_OBJECT.search(subject + " | " + text) and not RX_SOUTH_ASIA.search(allt):
        a = True; sig.append("A:indian-object")
    if RX_A_STRONG.search(allt):
        a = True; sig.append("A:strong")
    if not a:
        weak_ctx = RX_WEAK_PLACE_FALSE.sub(" ", subject + " | " + text)
        if (culture and RX_A_WEAK.search(culture)) or RX_A_WEAK_CUE.search(weak_ctx):
            a = True; sig.append("A:weak")
    hawaii = bool(RX_HAWAII_PEOPLE.search(allt)) or (culture and re.search(r"\bhawaiian\b", culture, re.I))
    if hawaii:
        a = True; sig.append("A:hawaiian")
    d = re.sub(r"\s*&\s*", " and ", dept.lower()).strip()
    if not a and d in AMERICAS_DEPTS:
        pl = place.lower()
        if ("north america" in pl or RX_US.search(pl)) and not RX_LATAM.search(pl) and not RX_B_STRONG.search(allt):
            a = True; sig.append("A:dept-north-america")
    c_only = bool(RX_C_ONLY.search(allt))
    canada = bool(RX_CANADA.search(place + " | " + subject))
    us = bool(RX_US.search(place + " | " + subject))
    if a or c_only:
        if (canada or c_only) and not us and not hawaii:
            return "C", ";".join(sig + ["C:canada"])
        if a:
            return "A", ";".join(sig)
    b = False
    if RX_B_LCSH.search(allt):
        b = True; sig.append("B:lcsh")
    if RX_B_STRONG.search(allt):
        b = True; sig.append("B:strong")
    if not b and ((culture and RX_B_WEAK.search(culture)) or (subject and RX_B_WEAK.search(subject))
                  or RX_B_WEAK_CUE.search(text)):
        b = True; sig.append("B:weak")
    if not b and (RX_B_REGION.search(" | ".join((culture, subject, text))) or
                  (d in INDIG_DEPTS and RX_B_REGION.search(place))):
        b = True; sig.append("B:region")
    if not b and RX_LATAM.search(place) and (INDIG_CUE.search(subject + " | " + text) or d in AMERICAS_DEPTS):
        b = True; sig.append("B:latam-place")
    if b:
        return "B", ";".join(sig)
    return "O", ";".join(sig)
