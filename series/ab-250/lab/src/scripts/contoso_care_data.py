"""Fictional seed data for the Contoso Care lab (AB-250 Exam Prep, episodes 2 to 7).

Every name, company, e-mail and phone number here is invented. E-mail addresses use the reserved example.com domain and
phone numbers use the 555-0100 to 555-0199 range that is reserved for fiction. Nothing here identifies a real person.
The same lists feed the Dataverse seed (contoso_care_seed.py) and the CSV fallback for a Power Apps import.
"""
from __future__ import annotations

MARKER = "Contoso Care lab data (fictional)"

# accountcategorycode: 1 = Preferred Customer, 2 = Standard (standard Dataverse choice values)
ACCOUNTS = [
    ("Fabrikam Laundry Services", "Lisbon", 1),
    ("Northwind Holiday Flats", "Porto", 2),
    ("Tailspin Student Housing", "Coimbra", 2),
    ("Adventure Works Hostels", "Faro", 1),
    ("Proseware Dental Clinics", "Braga", 2),
    ("Litware Coffee Corners", "Lisbon", 2),
    ("Wide World Rentals", "Madrid", 1),
    ("Woodgrove Care Homes", "Seville", 2),
    ("Alpine Ski Chalets", "Andorra la Vella", 2),
    ("Fourth Coffee Kitchens", "Aveiro", 2),
    ("Margie's Travel Lodges", "Setubal", 1),
    ("Lucerne Fitness Studios", "Evora", 2),
]

# (first name, last name, account index or None, preferred language)
CONTACTS = [
    ("Ana", "Silva", 0, "pt-PT"), ("Bruno", "Costa", 0, "pt-PT"), ("Carla", "Mendes", 1, "pt-PT"),
    ("Diogo", "Ferreira", 1, "pt-PT"), ("Elena", "Garcia", 6, "es-ES"), ("Felipe", "Ruiz", 6, "es-ES"),
    ("Grace", "Taylor", None, "en-US"), ("Hugo", "Martins", 2, "pt-PT"), ("Ines", "Rocha", 2, "pt-PT"),
    ("Javier", "Moreno", 7, "es-ES"), ("Karen", "Lopes", 3, "pt-PT"), ("Luis", "Pereira", 3, "pt-PT"),
    ("Marta", "Sousa", 4, "pt-PT"), ("Nuno", "Alves", 4, "pt-PT"), ("Olivia", "Brown", None, "en-US"),
    ("Pedro", "Gomes", 5, "pt-PT"), ("Quinn", "Walker", None, "en-US"), ("Rita", "Carvalho", 5, "pt-PT"),
    ("Sofia", "Navarro", 7, "es-ES"), ("Tiago", "Ribeiro", 9, "pt-PT"), ("Ursula", "Ortega", 8, "es-ES"),
    ("Vasco", "Teixeira", 9, "pt-PT"), ("Wendy", "Clark", None, "en-US"), ("Xavier", "Vidal", 8, "es-ES"),
    ("Yara", "Pinto", 10, "pt-PT"), ("Zoe", "Hall", None, "en-US"), ("Afonso", "Correia", 10, "pt-PT"),
    ("Beatriz", "Fonseca", 11, "pt-PT"), ("Carlos", "Serrano", None, "es-ES"), ("Daniela", "Moura", 11, "pt-PT"),
    ("Eduardo", "Cunha", None, "pt-PT"), ("Filipa", "Nogueira", None, "pt-PT"), ("Gabriel", "Rios", None, "es-ES"),
    ("Helena", "Matos", None, "pt-PT"), ("Ivan", "Castro", None, "es-ES"), ("Joana", "Faria", None, "pt-PT"),
    ("Kevin", "Young", None, "en-US"), ("Leonor", "Barros", None, "pt-PT"), ("Miguel", "Santos", None, "pt-PT"),
    ("Nadia", "Prieto", None, "es-ES"),
]

# caseorigincode: 1 Phone, 2 Email, 3 Web; casetypecode: 1 Question, 2 Problem, 3 Request; prioritycode: 1 High,
# 2 Normal, 3 Low (standard Dataverse choice values). The topic words match the routing rules built in episode 4.
CASE_TOPICS = [
    ("Washing machine won't drain", 2, 1, "Washing machines"),
    ("Refrigerator not cooling", 2, 1, "Refrigerators"),
    ("Delivery slot change", 3, 2, "Orders"),
    ("Delivery is late", 1, 2, "Orders"),
    ("Invoice shows a double charge", 2, 1, "Billing"),
    ("Warranty extension question", 1, 3, "Warranty"),
]


def email(first: str, last: str) -> str:
    return f"{first.lower()}.{last.lower()}@example.com"


def phone(i: int) -> str:
    """E.164, fictional 555-01xx range; contact i gets +1 425 555 0100 + i (i < 100)."""
    if not 0 <= i < 100:
        raise ValueError("only 100 fictional numbers exist in the 555-0100..0199 range")
    return f"+1425555{100 + i:04d}"


def cases() -> list[dict]:
    """60 fictional cases: ten per topic, spread over the first 30 contacts, origins rotating Phone/Email/Web."""
    out = []
    for n in range(60):
        title, ctype, prio, topic = CASE_TOPICS[n % len(CASE_TOPICS)]
        first, last, _acc, _lang = CONTACTS[n % 30]
        out.append({"title": f"CC-{1001 + n} {title} ({first} {last})", "casetypecode": ctype, "prioritycode": prio,
                    "caseorigincode": 1 + n % 3, "topic": topic, "contact_email": email(first, last)})
    return out
