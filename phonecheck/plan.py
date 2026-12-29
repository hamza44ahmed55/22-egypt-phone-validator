"""The Egyptian numbering plan, as published, with where it came from.

A phone validator is only as good as its list of prefixes, so the list is data
with a source and a date rather than something guessed at. The mobile prefixes
and the area codes below are the ones on the Wikipedia article for telephone
numbers in Egypt, read on 2026-12-30; the article in turn cites the regulator,
the National Telecommunications Regulatory Authority.

The regulator's own filing with the ITU is the stronger source for one entry and
is cited next to it: 10th of Ramadan City moved from the area code 15 to 55 in
2017, so 015 is a mobile prefix only. Wikipedia still lists both codes for the
city, and the ITU document still carries the old 15 row in a table it did not
update, but the same document says in words that the prefix changed.
"""

from __future__ import annotations

SOURCE = {
    "what": "mobile prefixes, area codes and the emergency and service numbers",
    "source": "Wikipedia, Telephone numbers in Egypt (citing the National Telecommunications Regulatory Authority)",
    "url": "https://en.wikipedia.org/wiki/Telephone_numbers_in_Egypt",
    "also": (
        "the regulator's own filing with the ITU, NTRA communication of 10.IX.2017, which moved "
        "10th of Ramadan City from the area code 15 to 55: "
        "https://www.itu.int/dms_pub/itu-t/oth/02/02/T020200003E0004PDFE.pdf"
    ),
    "read": "2026-12-30",
}

COUNTRY_CODE = "20"

# The national number always starts with 0. A mobile is 11 digits: 0, then the
# two-digit operator prefix, then eight digits.
MOBILE_PREFIXES = {
    "10": "Vodafone",
    "11": "Etisalat",
    "12": "Orange",
    "15": "We",
}
MOBILE_LENGTH = 11

# A landline is 0, then the area code, then the subscriber number. Cairo is the
# odd one: a one-digit area code and eight subscriber digits.
AREAS = {
    "2": ("Cairo, Giza and Qalyubia", 8),
    "3": ("Alexandria", 7),
    "13": ("Benha", 7),
    "40": ("Gharbia", 7),
    "45": ("Damanhur", 7),
    "46": ("Marsa Matruh", 7),
    "47": ("Kafr El Sheikh", 7),
    "48": ("Monufia (Shibin El Kom)", 7),
    "50": ("Mansoura", 7),
    "55": ("Al Sharqia (Zagazig and 10th of Ramadan)", 7),
    "57": ("Damietta", 7),
    "62": ("Suez", 7),
    "64": ("Ismailia", 7),
    "65": ("Red Sea", 7),
    "66": ("Port Said", 7),
    "68": ("Arish", 7),
    "69": ("El Tor", 7),
    "82": ("Beni Suef", 7),
    "84": ("Faiyum", 7),
    "86": ("Minya", 7),
    "88": ("Asyut", 7),
    "92": ("New Valley", 7),
    "93": ("Sohag", 7),
    "95": ("Luxor", 7),
    "96": ("Qena", 7),
    "97": ("Aswan", 7),
}

# Numbers that are real and are not somebody's phone. A form that accepts 122 as
# a mobile number has a bug, so they are named rather than called invalid.
SERVICE_NUMBERS = {
    "122": "Police",
    "123": "Ambulance",
    "180": "Fire brigade",
    "121": "Electricity enquiries",
    "129": "Petrogas, gas supply",
    "125": "Water complaints",
    "175": "Sanitation",
    "115": "Citizens' reports",
    "128": "Ministry of Interior enquiries",
    "13": "Security Directorate",
    "126": "Tourism Police",
    "145": "Railway Police",
    "108": "Cybercrime",
}

def mobile_operator(prefix: str) -> str | None:
    return MOBILE_PREFIXES.get(prefix)


def area_for(code: str):
    return AREAS.get(code)


def area_codes_longest_first() -> list[str]:
    return sorted(AREAS, key=len, reverse=True)


def describe() -> list[str]:
    lines = [
        f"country code +{COUNTRY_CODE}",
        "mobiles: 11 digits, starting "
        + ", ".join(f"0{prefix} ({operator})" for prefix, operator in MOBILE_PREFIXES.items()),
        "landlines: 0, then the area code, then the subscriber number:",
    ]
    for code in area_codes_longest_first():
        name, digits = AREAS[code]
        lines.append(f"  0{code} {name}: {digits} subscriber digits, {1 + len(code) + digits} in all")
    lines.append("service numbers: " + ", ".join(f"{number} {name}" for number, name in SERVICE_NUMBERS.items()))
    lines.append(f"source: {SOURCE['source']} ({SOURCE['url']}), read {SOURCE['read']}")
    lines.append(f"also: {SOURCE['also']}")
    return lines
