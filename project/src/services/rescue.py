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