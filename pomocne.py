import math


def vazdusna_udaljenost(a, b):
    # Haversine formula: udaljenost dvije tacke na Zemlji, u metrima
    lat1 = math.radians(float(a["lat"]))
    lat2 = math.radians(float(b["lat"]))
    razlika_lat = lat2 - lat1
    razlika_lon = math.radians(float(b["lon"]) - float(a["lon"]))
    h = (math.sin(razlika_lat / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin(razlika_lon / 2) ** 2)
    return 2 * 6371000 * math.asin(math.sqrt(h))