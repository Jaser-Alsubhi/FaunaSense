from __future__ import annotations

from typing import Any

from project.src.services.spatial import haversine_km


RESCUE_ORGANISATIONS: list[dict[str, Any]] = [

# ================= NORTH EAST =================
{"name": "Northumberland Wildlife Trust","location": "Newcastle upon Tyne, Tyne and Wear","lat": 54.9783,"lon": -1.6178,"phone": "0191 284 6884","email": "info@nwt.org.uk","website": "https://www.nwt.org.uk"},
{"name": "Blyth Wildlife Rescue","location": "Blyth, Northumberland","lat": 55.1270,"lon": -1.5080,"phone": "01670 363636","email": "info@blythwildliferescue.co.uk","website": "https://www.blythwildliferescue.co.uk"},
{"name": "Pawz for Thought","location": "Sunderland, Tyne and Wear","lat": 54.9069,"lon": -1.3838,"phone": "0191 549 1982","email": "info@pawzforthought.org","website": "https://pawzforthought.org"},
{"name": "Durham Wildlife Trust","location": "Durham, County Durham","lat": 54.7753,"lon": -1.5849,"phone": "0191 584 3112","email": "info@durhamwt.com","website": "https://www.durhamwt.com"},
{"name": "RSPCA Felledge Animal Centre","location": "Chester-le-Street, County Durham","lat": 54.8540,"lon": -1.5290,"phone": "0300 123 0747","email": "felledge@rspca.org.uk","website": "https://www.rspca.org.uk"},

# ================= YORKSHIRE =================
{"name": "Yorkshire Wildlife Trust","location": "York, North Yorkshire","lat": 53.9590,"lon": -1.0815,"phone": "01904 659570","email": "enquiries@ywt.org.uk","website": "https://www.ywt.org.uk"},
{"name": "RSPCA Leeds Animal Centre","location": "Leeds, West Yorkshire","lat": 53.8008,"lon": -1.5491,"phone": "0300 123 0747","email": "leeds@rspca.org.uk","website": "https://www.rspca.org.uk"},
{"name": "Sheffield Wildlife Rescue","location": "Sheffield, South Yorkshire","lat": 53.3811,"lon": -1.4701,"phone": "0114 266 0033","email": "info@sheffieldwildlife.co.uk","website": "https://www.sheffieldwildlife.co.uk"},

# ================= NORTH WEST =================
{"name": "Lancashire Wildlife Trust","location": "Preston, Lancashire","lat": 53.7632,"lon": -2.7031,"phone": "01772 324129","email": "info@lancswt.org.uk","website": "https://www.lancswt.org.uk"},
{"name": "Cheshire Wildlife Trust","location": "Chester, Cheshire","lat": 53.1934,"lon": -2.8931,"phone": "01948 820728","email": "enquiries@cheshirewt.org.uk","website": "https://www.cheshirewildlifetrust.org.uk"},
{"name": "Cumbria Wildlife Trust","location": "Kendal, Cumbria","lat": 54.3280,"lon": -2.7463,"phone": "01539 816300","email": "info@cumbriawildlifetrust.org.uk","website": "https://www.cumbriawildlifetrust.org.uk"},

# ================= MIDLANDS =================
{"name": "Derbyshire Wildlife Trust","location": "Matlock, Derbyshire","lat": 53.1387,"lon": -1.5567,"phone": "01773 881188","email": "enquiry@derbyshirewt.co.uk","website": "https://www.derbyshirewildlifetrust.org.uk"},
{"name": "Nottinghamshire Wildlife Trust","location": "Nottingham, Nottinghamshire","lat": 52.9548,"lon": -1.1581,"phone": "0115 958 8242","email": "info@nottswt.co.uk","website": "https://www.nottinghamshirewildlife.org"},
{"name": "Warwickshire Wildlife Trust","location": "Coventry, Warwickshire","lat": 52.4068,"lon": -1.5197,"phone": "024 7630 2912","email": "info@wkwt.org.uk","website": "https://www.warwickshirewildlifetrust.org.uk"},
{"name": "Lincolnshire Wildlife Trust","location": "Horncastle, Lincolnshire","lat": 53.2076,"lon": -0.1120,"phone": "01507 526667","email": "info@lincstrust.co.uk","website": "https://www.lincstrust.org.uk"},

# ================= LONDON / SOUTH EAST =================
{"name": "London Wildlife Trust","location": "London, Greater London","lat": 51.5074,"lon": -0.1278,"phone": "020 7803 4200","email": "info@wildlondon.org.uk","website": "https://www.wildlondon.org.uk"},
{"name": "Wildlife Aid Foundation","location": "Leatherhead, Surrey","lat": 51.2950,"lon": -0.3290,"phone": "01372 360404","email": "info@wildlifeaid.org.uk","website": "https://www.wildlifeaid.org.uk"},
{"name": "Kent Wildlife Trust","location": "Maidstone, Kent","lat": 51.2704,"lon": 0.5227,"phone": "01622 662012","email": "info@kentwildlifetrust.org.uk","website": "https://www.kentwildlifetrust.org.uk"},
{"name": "Sussex Wildlife Trust","location": "Brighton, East Sussex","lat": 50.8225,"lon": -0.1372,"phone": "01273 497561","email": "info@sussexwt.org.uk","website": "https://sussexwildlifetrust.org.uk"},

# ================= SOUTH WEST =================
{"name": "Devon Wildlife Trust","location": "Exeter, Devon","lat": 50.7184,"lon": -3.5339,"phone": "01392 279244","email": "info@devonwildlifetrust.org","website": "https://www.devonwildlifetrust.org"},
{"name": "Cornwall Wildlife Trust","location": "Truro, Cornwall","lat": 50.2632,"lon": -5.0510,"phone": "01872 273939","email": "info@cornwallwildlifetrust.org.uk","website": "https://www.cornwallwildlifetrust.org.uk"},
{"name": "Somerset Wildlife Trust","location": "Taunton, Somerset","lat": 51.0153,"lon": -3.1023,"phone": "01823 652400","email": "info@somersetwildlife.org","website": "https://www.somersetwildlife.org"},

# ================= WALES =================
{"name": "South and West Wales Wildlife Trust","location": "Swansea, Wales","lat": 51.6214,"lon": -3.9436,"phone": "01656 724100","email": "info@welshwildlife.org","website": "https://www.welshwildlife.org"},
{"name": "North Wales Wildlife Trust","location": "Bangor, Wales","lat": 53.2274,"lon": -4.1297,"phone": "01248 351541","email": "info@northwaleswildlifetrust.org.uk","website": "https://www.northwaleswildlifetrust.org.uk"},

# ================= SCOTLAND =================
{"name": "Scottish Wildlife Trust","location": "Edinburgh, Scotland","lat": 55.9533,"lon": -3.1883,"phone": "0131 312 7765","email": "enquiries@swt.org.uk","website": "https://scottishwildlifetrust.org.uk"},
{"name": "Scottish SPCA","location": "Glasgow, Scotland","lat": 55.8642,"lon": -4.2518,"phone": "03000 999 999","email": "info@scottishspca.org","website": "https://www.scottishspca.org"},

# ================= SAUDI ARABIA =================
# NOTE: Unlike the UK entries above, Saudi Arabia has no dense network of
# dedicated wildlife rescue charities. These are real, verified veterinary
# clinics and animal welfare organisations (verified via Google Places,
# August 2026) that represent the actual available escalation path for an
# injured wild animal in each region. Distinguish them from the UK's
# wildlife-specific trusts in any writeup, they are not the same category
# of organisation, they're the closest real substitute given what exists.
# 'org_type' field added so the frontend/dissertation can distinguish these
# from dedicated wildlife rescues if you want to display or discuss that.

{"name": "National Center for Wildlife (NCW)", "location": "Ulaishah, Riyadh", "lat": 24.6376131, "lon": 46.6923423, "phone": "", "email": "", "website": "https://www.ncw.gov.sa", "org_type": "national_wildlife_authority"},
{"name": "Rahmah for Animal Welfare", "location": "Qurtubah, Riyadh", "lat": 24.8136925, "lon": 46.7338393, "phone": "+966 50 973 0031", "email": "", "website": "", "org_type": "animal_welfare_ngo"},

{"name": "Nawara Veterinary Clinic", "location": "Al Aziziyah, Riyadh", "lat": 24.5838683, "lon": 46.7521771, "phone": "+966 50 272 7842", "email": "", "website": "", "org_type": "veterinary_clinic"},
{"name": "K9 Veterinary Hospital", "location": "Al Olaya, Riyadh", "lat": 24.6959634, "lon": 46.7013087, "phone": "+966 11 290 0036", "email": "", "website": "", "org_type": "veterinary_clinic"},
{"name": "KRAMAN Veterinary Clinic", "location": "Al Aziziyah, Riyadh", "lat": 24.5841182, "lon": 46.7525217, "phone": "+966 50 702 0017", "email": "info@karamanvet.sa", "website": "https://karamanvet.sa", "org_type": "veterinary_clinic"},
{"name": "Elite Veterinary Clinic", "location": "Qurtubah, Riyadh", "lat": 24.8336449, "lon": 46.7349109, "phone": "+966 9200 11626", "email": "", "website": "http://evcsaudi.com", "org_type": "veterinary_clinic"},
{"name": "Pulse Care Pet Clinic", "location": "King Faisal District, Riyadh", "lat": 24.7704308, "lon": 46.7805689, "phone": "+966 59 750 0419", "email": "", "website": "", "org_type": "veterinary_clinic"},

{"name": "Pets Oasis Vet Clinic", "location": "Al Bawadi, Jeddah", "lat": 21.5899236, "lon": 39.1747969, "phone": "+966 9200 35359", "email": "", "website": "", "org_type": "veterinary_clinic"},
{"name": "Pretty Pet Clinic", "location": "Al Faisaliyyah, Jeddah", "lat": 21.5732327, "lon": 39.1714311, "phone": "+966 56 990 3907", "email": "", "website": "", "org_type": "veterinary_clinic"},
{"name": "Canadian Care Veterinary Clinic", "location": "Al Zahra, Jeddah", "lat": 21.5913626, "lon": 39.1314488, "phone": "+966 9200 35557", "email": "", "website": "", "org_type": "veterinary_clinic"},
{"name": "Petopia Veterinary Clinic", "location": "Ash Shati, Jeddah", "lat": 21.6003125, "lon": 39.1205625, "phone": "+966 9200 33654", "email": "", "website": "", "org_type": "veterinary_clinic"},

{"name": "Khobar Veterinary Clinic", "location": "Rakah, Dammam", "lat": 26.3679736, "lon": 50.1818534, "phone": "+966 55 740 7289", "email": "khobarvet@hotmail.com", "website": "", "org_type": "veterinary_clinic"},
{"name": "Oka Veterinary Clinic", "location": "Aliskan, Dammam", "lat": 26.4239916, "lon": 50.1166602, "phone": "+966 9200 35256", "email": "", "website": "", "org_type": "veterinary_clinic"},

{"name": "Claws Clinic", "location": "Batha Quraish, Mecca", "lat": 21.3720213, "lon": 39.8357408, "phone": "+966 55 310 0559", "email": "", "website": "", "org_type": "veterinary_clinic"},
{"name": "Al-Aqsa Veterinary Clinic", "location": "Al Kakiyyah, Mecca", "lat": 21.3721702, "lon": 39.8052355, "phone": "+966 50 054 6054", "email": "", "website": "", "org_type": "veterinary_clinic"},

{"name": "Care Land Vet Clinic", "location": "Al Ihn, Medina", "lat": 24.4234848, "lon": 39.6385456, "phone": "+966 53 977 7477", "email": "", "website": "", "org_type": "veterinary_clinic"},
{"name": "Deli Veterinary Clinic", "location": "Mudhainib, Medina", "lat": 24.4442808, "lon": 39.6760196, "phone": "+966 54 399 0059", "email": "", "website": "", "org_type": "veterinary_clinic"},
{"name": "Pulse of Joy Veterinary Clinic", "location": "Al Mabuth, Medina", "lat": 24.4871854, "lon": 39.6798808, "phone": "+966 56 659 6026", "email": "", "website": "", "org_type": "veterinary_clinic"},

{"name": "Yazeed Al-Mutakamila Veterinary Clinic", "location": "Murujal Amir, Tabuk", "lat": 28.4321212, "lon": 36.5581575, "phone": "+966 57 582 6695", "email": "", "website": "", "org_type": "veterinary_clinic"},
{"name": "Rare Birds Veterinary Clinic", "location": "Al Muruj, Tabuk", "lat": 28.4341202, "lon": 36.5641226, "phone": "", "email": "", "website": "", "org_type": "veterinary_clinic"},

{"name": "Aisha Veterinary Clinic", "location": "Al Khasha, Abha", "lat": 18.2129695, "lon": 42.5122672, "phone": "+966 53 280 9331", "email": "", "website": "", "org_type": "veterinary_clinic"},
{"name": "My Lovely Pet Clinic", "location": "Al Mahalah, Abha", "lat": 18.2395985, "lon": 42.5816188, "phone": "+966 50 702 3300", "email": "", "website": "", "org_type": "veterinary_clinic"},

{"name": "Al-Enaya Veterinary Clinic", "location": "An Nuzhah, Taif", "lat": 21.2579016, "lon": 40.4164473, "phone": "+966 55 132 1230", "email": "", "website": "", "org_type": "veterinary_clinic"},
{"name": "Betura Veterinary Clinic", "location": "An Nuzhah, Taif", "lat": 21.2601472, "lon": 40.4102851, "phone": "+966 57 375 9619", "email": "", "website": "", "org_type": "veterinary_clinic"},

{"name": "Shifaa & Rifq Pet Clinic", "location": "Al Taghira, Buraidah", "lat": 26.3579522, "lon": 44.0081744, "phone": "+966 53 885 2025", "email": "", "website": "", "org_type": "veterinary_clinic"},
{"name": "Mashat Waqt Veterinary Clinic", "location": "Al Bishr, Buraidah", "lat": 26.3895659, "lon": 43.9270781, "phone": "+966 53 304 2097", "email": "", "website": "", "org_type": "veterinary_clinic"},

{"name": "Al-Hana wa Al-Rahma Veterinary Clinic", "location": "Al Khuzama, Hail", "lat": 27.5873263, "lon": 41.709236, "phone": "+966 57 368 0881", "email": "", "website": "", "org_type": "veterinary_clinic"},
{"name": "Rakan Veterinary Clinic", "location": "Al Rasf, Hail", "lat": 27.443548, "lon": 41.6274467, "phone": "+966 55 777 3847", "email": "", "website": "", "org_type": "veterinary_clinic"},

{"name": "Al-Shifaa Veterinary Pharmacy", "location": "Aba Lasaud, Najran", "lat": 17.4961216, "lon": 44.1465976, "phone": "", "email": "", "website": "", "org_type": "veterinary_clinic"},
{"name": "Dar Al-Amal Veterinary Clinic", "location": "Aba as Su'ud, Najran", "lat": 17.4543276, "lon": 44.1011311, "phone": "+966 50 080 2564", "email": "", "website": "", "org_type": "veterinary_clinic"},

{"name": "Majed Veterinary Clinic", "location": "King Abdulaziz St, Jazan", "lat": 16.8912566, "lon": 42.5583039, "phone": "+966 55 642 2115", "email": "", "website": "", "org_type": "veterinary_clinic"},
{"name": "Rafah Veterinary Clinic for Domestic Animals", "location": "King Fahd Rd, Jazan", "lat": 16.9171771, "lon": 42.5626028, "phone": "+966 59 800 8981", "email": "", "website": "", "org_type": "veterinary_clinic"},

]


def build_google_directions_url(
    user_lat: float,
    user_lon: float,
    destination_lat: float,
    destination_lon: float,
) -> str:
    return (
        "https://www.google.com/maps/dir/?api=1"
        f"&origin={user_lat},{user_lon}"
        f"&destination={destination_lat},{destination_lon}"
        "&travelmode=driving"
    )


def get_nearby_rescues(
    user_lat: float,
    user_lon: float,
    limit: int = 10,
    max_distance_km: float = 100.0,
) -> list[dict[str, Any]]:
    rescues: list[dict[str, Any]] = []

    for rescue in RESCUE_ORGANISATIONS:
        distance_km = haversine_km(
            user_lat,
            user_lon,
            rescue["lat"],
            rescue["lon"],
        )

        if distance_km > max_distance_km:
            continue

        rescues.append(
            {
                "name": rescue["name"],
                "location": rescue["location"],
                "distance_km": round(distance_km, 2),
                "phone": rescue.get("phone", ""),
                "email": rescue.get("email", ""),
                "website": rescue.get("website", ""),
                "org_type": rescue.get("org_type", "wildlife_trust"),
                "lat": rescue["lat"],
                "lon": rescue["lon"],
                "directions_url": build_google_directions_url(
                    user_lat=user_lat,
                    user_lon=user_lon,
                    destination_lat=rescue["lat"],
                    destination_lon=rescue["lon"],
                ),
            }
        )

    rescues.sort(key=lambda item: item["distance_km"])
    return rescues[:limit]


def should_show_rescues(
    decision_label: str,
    visual_anomaly_flag: bool,
    spatial_status: str,
) -> bool:
    return (
        decision_label in {"high_risk", "uncertain", "potential_displacement"}
        or visual_anomaly_flag
        or spatial_status == "unusual"
    )