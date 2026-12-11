"""
FloodGuard AI Pro — additional features (A1-A10, B1-B7), added 11 Dec 2026.

Built one by one from additional-features-research-2026-12-11.md.
Honest rules, enforced in this module:
- No invented shelter / school / hospital list. Shelter and facility
  sections show a curated-list template and use the village risk as a
  *place* risk, never a building survey. A facility is never called
  "safe" — only "lower risk than the village average" when the model
  actually says so, and even then with the date of the data.
- SOS never promises rescue dispatch. It composes a structured message
  (people, injuries, water level, GPS) and shows Rescue 1122 / PDMA 1129.
- No cash / BISP payment is promised. Relief info is information only.
- Community reports are labelled Unverified until 2+ independent reports
  or an official source confirm them. Reports live in session state for
  the current visit (and, if Telegram is configured, are sent via
  reports.py); they are NOT claimed to be stored durably.
- Offline / SMS: the PWA caches the shell; live risk/weather are never
  served stale. The SMS path composes a 160-char text the user can send
  themselves — no gateway is claimed until one is set up and paid for.
- Saraiki / Punjabi: gTTS has no reliable Saraiki/Punjabi voice, so text
  is shown in Urdu script (Saraiki/Punjabi wording) and read in the Urdu
  voice. Human-recorded clips are the planned upgrade, not claimed here.
"""

# ---------------------------------------------------------------------------
# A7 — Family preparedness checklist, per risk band (EASY, highest value)
# ---------------------------------------------------------------------------
CHECKLISTS = {
    "Low": {
        "en": [
            "Know your nearest high ground and the route to it.",
            "Keep identity documents in a plastic bag, ready to grab.",
            "Charge your phone and keep Rescue 1122 saved.",
            "Check FloodGuard again before the monsoon peak.",
        ],
        "ur": [
            "اپنے قریب ترین اونچی جگہ اور وہاں جانے کا راستہ جان لیں۔",
            "شناختی دستاویزات پلاسٹک کی تھیلی میں رکھیں، تاکہ فوراً اٹھائی جا سکیں۔",
            "فون چارج رکھیں اور Rescue 1122 محفوظ کریں۔",
            "مون سون کی چوٹی سے پہلے FloodGuard دوبارہ چیک کریں۔",
        ],
    },
    "Moderate": {
        "en": [
            "Pack a go-bag: documents, medicines, drinking water, torch, phone charger.",
            "Move valuables and food to a high shelf or upper floor.",
            "Plan where livestock will go on high ground (see livestock advice).",
            "Agree a family meeting point on high ground.",
            "Follow PDMA / NDMA advisories daily.",
        ],
        "ur": [
            "گو بیگ تیار کریں: دستاویزات، دوائیں، پینے کا پانی، ٹارچ، فون چارجر۔",
            "قیمتی سامان اور کھانا اونچی شیلف یا اوپر والی منزل پر رکھیں۔",
            "مویشیوں کو اونچی جگہ لے جانے کا منصوبہ بنائیں۔",
            "خاندان کے لیے اونچی جگہ پر ملنے کی جگہ طے کریں۔",
            "PDMA / NDMA کی ہدایات روزانہ دیکھیں۔",
        ],
    },
    "High": {
        "en": [
            "Move livestock to high ground TODAY — do not wait for rain.",
            "Store drinking water and dry food for 7 days.",
            "Keep medicines, baby food and documents in the go-bag.",
            "Know the nearest safe shelter and the dry route to it.",
            "Charge phones and a power bank; keep a radio if you have one.",
            "If the water rises fast, leave early — do not wait for the road to flood.",
            "Call Rescue 1122 if anyone is trapped. PDMA Punjab: 1129.",
        ],
        "ur": [
            "مویشی آج ہی اونچی جگہ لے جائیں — بارش کا انتظار نہ کریں۔",
            "7 دن کے لیے پینے کا پانی اور خشک کھانا ذخیرہ کریں۔",
            "دوائیں، بچوں کا کھانا اور دستاویزات گو بیگ میں رکھیں۔",
            "قریب ترین محفوظ پناہ گاہ اور وہاں جانے کا خشک راستہ جانیں۔",
            "فون اور پاور بینک چارج رکھیں؛ اگر ریڈیو ہے تو ساتھ رکھیں۔",
            "اگر پانی تیزی سے بڑھے تو جلدی نکل جائیں — سڑک ڈوبنے کا انتظار نہ کریں۔",
            "اگر کوئی پھنس جائے تو Rescue 1122 کو کال کریں۔ PDMA پنجاب: 1129۔",
        ],
    },
    "Very High": {
        "en": [
            "LEAVE for high ground now if officials advise it — do not wait.",
            "Take the go-bag, documents, medicines and drinking water only.",
            "Move livestock to high ground first, then leave.",
            "Do NOT cross flowing water on foot or by motorcycle.",
            "Call Rescue 1122 (PDMA Punjab: 1129) if trapped — give your GPS location.",
            "Mark yourself safe afterwards so family stops searching.",
        ],
        "ur": [
            "اگر حکام کہیں تو ابھی اونچی جگہ چلے جائیں — انتظار نہ کریں۔",
            "صرف گو بیگ، دستاویزات، دوائیں اور پینے کا پانی ساتھ لیں۔",
            "پہلے مویشی اونچی جگہ لے جائیں، پھر خود نکلیں۔",
            "بہتے پانی کو پیدل یا موٹر سائیکل پر عبور نہ کریں۔",
            "اگر پھنس جائیں تو Rescue 1122 (PDMA پنجاب: 1129) کو کال کریں — اپنی GPS جگہ بتائیں۔",
            "بعد میں خود کو محفوظ ظاہر کریں تاکہ خاندان تلاش کرنا بند کر دے۔",
        ],
    },
}

# Saraiki / Punjabi (A6) — short, high-impact lines in Urdu script.
# Read in the Urdu voice; human-recorded clips are the planned upgrade.
# HONESTY RULE (user, 11 Dec 2026): the line shown MUST match the real
# risk band of the checked place — never show the high-risk line when the
# risk is low. The "leave" line is conditional ("if you see water
# rising…"), never a claim that water is rising right now. River levels
# are read from live GloFAS data, never invented.
SARAIKI_LINES = {
    "low_risk": "تہاڈے گراں دا سیلاب دا خطرہ گھٹ اے۔ پھر وی سرکاری الرٹ تے نظر رکھو، تے دریا دا پانی ودھے تے تیار رہو۔",
    "moderate_risk": "تہاڈے گراں دا سیلاب دا خطرہ درمیانہ اے۔ سامان تے مویشی اُچی جاہ تے رکھو، تے سرکاری الرٹ سُنڑدے رہو۔",
    "high_risk": "تہاڈے گراں دا سیلاب دا خطرہ ودھ اے۔ مویشی اج ای اُچی جاہ تے لے ونجو، تے پانی ودھن توں پہلاں نکل ونجو۔",
    "leave": "اگر پانی ودھدا ڈسے تے جلدی اُچی جاہ تے چلے ونجو۔ بہندے پانی نوں پیدل پار نہ کرو۔",
    "help": "مدد چاہیدی اے تے Rescue 1122 تے کال کرو۔ PDMA پنجاب: 1129۔",
}
PUNJABI_LINES = {
    "low_risk": "تہاڈے پنڈ دا ہڑھ دا خطرہ گھٹ اے۔ پھر وی سرکاری الرٹ تے نظر رکھو، تے دریا دا پانی ودھے تے تیار رہو۔",
    "moderate_risk": "تہاڈے پنڈ دا ہڑھ دا خطرہ درمیانہ اے۔ سامان تے ڈنگر اُچی تھاں تے رکھو، تے سرکاری الرٹ سُنڑدے رہو۔",
    "high_risk": "تہاڈے پنڈ دا ہڑھ دا خطرہ ودھ اے۔ ڈنگر اج ای اُچی تھاں تے لے جاؤ، تے پانی ودھن توں پہلاں نکل جاؤ۔",
    "leave": "اگر پانی ودھدا دسے تے جلدی اُچی تھاں تے چلے جاؤ۔ وہندے پانی نوں پیدل پار نہ کرو۔",
    "help": "مدد چاہیدی اے تے Rescue 1122 تے کال کرو۔ PDMA پنجاب: 1129۔",
}


def regional_lines_for_prob(prob):
    """Band-matched Saraiki/Punjabi lines for a probability.

    Returns (band, saraiki_line, punjabi_line, show_leave): the line
    always matches the real band — Low shows the low line, never the
    high line. The conditional 'leave' advice shows only for High /
    Very High bands.
    """
    band = band_for_prob(prob)
    key = {"Low": "low_risk", "Moderate": "moderate_risk",
           "High": "high_risk", "Very High": "high_risk"}[band]
    return band, SARAIKI_LINES[key], PUNJABI_LINES[key], band in ("High", "Very High")


def band_for_prob(prob):
    """Same bands as app.py risk_band(): <30 Low, <60 Moderate, <80 High, else Very High."""
    if prob is None:
        return "Low"
    if prob < 30:
        return "Low"
    if prob < 60:
        return "Moderate"
    if prob < 80:
        return "High"
    return "Very High"


def checklist_for_prob(prob, lang="en"):
    band = band_for_prob(prob)
    items = CHECKLISTS[band].get(lang, CHECKLISTS[band]["en"])
    return band, items


# ---------------------------------------------------------------------------
# A9 — Livestock + crop flood-action advice (EASY-MEDIUM, content only)
# ---------------------------------------------------------------------------
LIVESTOCK_ADVICE = {
    "en": [
        "Move buffaloes, cows, goats and sheep to high ground today — animals drown first in a flash flood.",
        "Store dry fodder and clean water for animals for 7 days.",
        "Keep veterinary medicines and vaccination records in a plastic bag.",
        "Do not tether animals in a low field or near a nullah during monsoon.",
    ],
    "ur": [
        "بھینسیں، گائیں، بکریاں اور بھیڑیں آج ہی اونچی جگہ لے جائیں — اچانک سیلاب میں جانور سب سے پہلے ڈوبتے ہیں۔",
        "جانوروں کے لیے 7 دن کا خشک چارہ اور صاف پانی ذخیرہ کریں۔",
        "جانوروں کی دوائیں اور ویکسینیشن کا ریکارڈ پلاسٹک کی تھیلی میں رکھیں۔",
        "مون سون میں جانوروں کو نشیبی کھیت یا نالے کے قریب نہ باندھیں۔",
    ],
}
CROP_ADVICE = {
    "en": [
        "Harvest what is ready now — a standing crop in a flood is a lost crop.",
        "Do not sow in the lowest field this week if the risk is High or Very High.",
        "Move seed, fertiliser and harvested grain to a dry, high store.",
        "After the water recedes, do not sow until the field has drained — ask the Agriculture Department first.",
    ],
    "ur": [
        "جو فصل تیار ہے اسے ابھی کاٹ لیں — سیلاب میں کھڑی فصل ضائع ہو جاتی ہے۔",
        "اگر خطرہ High یا Very High ہے تو اس ہفتے سب سے نشیبی کھیت میں بوائی نہ کریں۔",
        "بیج، کھاد اور کاٹی ہوئی فصل خشک، اونچی جگہ پر رکھیں۔",
        "پانی اترنے کے بعد کھیت خشک ہونے تک بوائی نہ کریں — پہلے محکمہ زراعت سے پوچھیں۔",
    ],
}


# ---------------------------------------------------------------------------
# A5 — My-villages watchlist (max 5, session state only)
# ---------------------------------------------------------------------------
MAX_WATCHLIST = 5


def add_to_watchlist(watchlist, village, lat, lon, prob):
    """Return (new_list, message). No duplicates, max 5. No durable storage claimed."""
    for w in watchlist:
        if w.get("village") == village:
            return watchlist, "already in watchlist"
    if len(watchlist) >= MAX_WATCHLIST:
        return watchlist, "watchlist full (max 5 villages)"
    watchlist = list(watchlist) + [{
        "village": village, "lat": float(lat), "lon": float(lon),
        "prob": float(prob),
    }]
    return watchlist, "added"


# ---------------------------------------------------------------------------
# A4 — SOS message composer (never promises dispatch)
# ---------------------------------------------------------------------------
def compose_sos(village, lat, lon, people, injured, water_level):
    lines = [
        "FloodGuard SOS — help needed (this sends your location to the "
        "district list; it does NOT dispatch a rescue by itself).",
        f"Village: {village}",
        f"Location: {lat:.4f}, {lon:.4f}",
        f"People trapped: {people}",
        f"Injured: {injured}",
        f"Water level: {water_level}",
        "For immediate rescue call Rescue 1122. PDMA Punjab: 1129.",
    ]
    return "\n".join(lines)


def compose_sms_risk(village, prob, band):
    """160-char SMS text the user can send themselves (A2 fallback)."""
    text = f"FloodGuard: {village} flood risk {int(prob)}% ({band}). PDMA 1129, Rescue 1122. Check again before monsoon."
    return text[:160]


# ---------------------------------------------------------------------------
# A10 — Village flood timeline (from the 79-event history + nearby events)
# ---------------------------------------------------------------------------
def village_timeline(nearby_events):
    """nearby_events: list of dicts with name/year/dist_km (from app.py).
    Returns sorted years, count, and a plain-language summary. No invented years."""
    years = sorted({int(e["year"]) for e in (nearby_events or []) if e.get("year")})
    return {
        "years": years,
        "count": len(years),
        "summary": (
            f"Flooded in {', '.join(str(y) for y in years)} — {len(years)} time(s) in the record."
            if years else "No flood event in the 79-event record within 25 km of this village."
        ),
    }


# ---------------------------------------------------------------------------
# B4 / B5 — Relief + health guidance (information only, dated)
# ---------------------------------------------------------------------------
RELIEF_INFO = {
    "en": [
        "Rescue 1122 — immediate rescue. PDMA Punjab: 1129. NDMA: check ndma.gov.pk for the latest sitrep.",
        "Relief camps are listed by the district administration / PDMA — this app does not invent a camp list. Check the PDMA sitrep link in the Official Alerts section.",
        "NDMA's Anticipatory Action Strategy (2026–2030) proposes cash via BISP before a flood — the fund does not exist yet, so do not wait for it. BISP Kafaalat is a separate, existing programme; check bisp.gov.pk.",
    ],
    "ur": [
        "Rescue 1122 — فوری مدد۔ PDMA پنجاب: 1129۔ NDMA: تازہ ترین صورتحال کے لیے ndma.gov.pk دیکھیں۔",
        "امدادی کیمپ ضلعی انتظامیہ / PDMA کی فہرست میں ہوتے ہیں — یہ ایپ کیمپوں کی فہرست خود نہیں بناتی۔ Official Alerts والے حصے میں PDMA کی رپورٹ دیکھیں۔",
        "NDMA کی Anticipatory Action Strategy (2026–2030) میں سیلاب سے پہلے BISP کے ذریعے نقد امداد کی تجویز ہے — فنڈ ابھی موجود نہیں، اس لیے اس کا انتظار نہ کریں۔ BISP کفالت ایک الگ، موجودہ پروگرام ہے؛ bisp.gov.pk دیکھیں۔",
    ],
}
HEALTH_INFO = {
    "en": [
        "Make water safe: boil it, or use chlorine tablets as directed. Do not drink flood water.",
        "Watch for diarrhoea, fever, dengue and malaria after a flood — go to the nearest health facility early.",
        "Keep ORS (oral rehydration salts) at home. Wash hands with soap after touching flood water.",
        "Mosquitoes breed in standing water — cover water containers and use a mosquito net.",
    ],
    "ur": [
        "پانی محفوظ بنائیں: ابالیں، یا ہدایت کے مطابق کلورین کی گولیاں استعمال کریں۔ سیلاب کا پانی نہ پئیں۔",
        "سیلاب کے بعد اسہال، بخار، ڈینگی اور ملیریا پر نظر رکھیں — جلدی قریب ترین صحت مرکز جائیں۔",
        "گھر میں ORS (نمکول) رکھیں۔ سیلاب کے پانی کو چھونے کے بعد صابن سے ہاتھ دھوئیں۔",
        "کھڑے پانی میں مچھر پیدا ہوتے ہیں — پانی کے برتن ڈھانپیں اور مچھردانی استعمال کریں۔",
    ],
}


# ---------------------------------------------------------------------------
# A1 / A8 — curated-list templates (empty by design; never invented)
# ---------------------------------------------------------------------------
SHELTER_CSV_HEADER = "name,district,tehsil,lat,lon,capacity,accessible,source,verified_date\n"
FACILITY_CSV_HEADER = "name,type,district,tehsil,lat,lon,source,verified_date\n"
# type for facilities: school | hospital | health_facility
