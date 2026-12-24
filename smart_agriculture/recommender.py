"""Rule-based crop recommendation logic (no Streamlit code here, so it is easy to test)."""
import csv
from pathlib import Path

CROP_FILE = Path(__file__).with_name("crops.csv")
WATER_LEVELS = {"Low": 1, "Medium": 2, "High": 3}
MIN_SCORE = 60


def load_crops(path=CROP_FILE):
    with open(path, newline="", encoding="utf-8") as file:
        crops = list(csv.DictReader(file))
    for crop in crops:
        crop["soil_types"] = crop["soil_types"].split(";")
        crop["ph_min"] = float(crop["ph_min"])
        crop["ph_max"] = float(crop["ph_max"])
    return crops


def validate_ph(ph):
    """Return (is_valid, message). A message with is_valid=True is a warning."""
    if ph is None:
        return False, "Please enter the soil pH."
    if not 0 <= ph <= 14:
        return False, "Soil pH must be between 0 and 14."
    if ph < 4 or ph > 9:
        return True, "This pH is unusual. Please confirm it with a soil test."
    return True, ""


def score_crop(crop, soil, ph, water):
    """Return (score out of 100, list of reasons)."""
    """Soil type and season are filters (see recommend), so they carry no points."""
    score, reasons = 0, [f"Match: {soil} soil is listed for this crop."]

    # Soil pH: 55 points, or 28 if within 0.5 of the range
    low, high = crop["ph_min"], crop["ph_max"]
    gap = round(max(low - ph, ph - high, 0), 2)
    if gap == 0:
        score += 55
        reasons.append(f"Match: pH {ph} is within {low}-{high}.")
    elif gap <= 0.5:
        score += 28
        reasons.append(f"Partial: pH {ph} is slightly outside {low}-{high}.")
    else:
        reasons.append(f"Mismatch: pH {ph} is far from {low}-{high}.")

    # Water: 45 points, or 22 if one level short
    shortfall = WATER_LEVELS[crop["water_need"]] - WATER_LEVELS[water]
    if shortfall <= 0:
        score += 45
        reasons.append(f"Match: water need ({crop['water_need']}) can be met.")
    elif shortfall == 1:
        score += 22
        reasons.append(f"Partial: crop needs {crop['water_need']} water.")
    else:
        reasons.append(f"Mismatch: crop needs {crop['water_need']} water.")

    return score, reasons


def recommend(crops, soil, ph, season, water, limit=3):
    results = []
    for crop in crops:
        # Season and soil type are filters, applied before scoring
        if crop["season"] != season or soil not in crop["soil_types"]:
            continue
        score, reasons = score_crop(crop, soil, ph, water)
        if score >= MIN_SCORE:
            results.append({"crop": crop["crop"], "score": score,
                            "reasons": reasons, "notes": crop["notes"]})
    results.sort(key=lambda item: item["score"], reverse=True)
    return results[:limit]


def soil_care_tips(ph, n, p, k):
    tips = ["Get the soil tested before deciding fertiliser or amendment doses."]
    low = [name for name, level in (("N", n), ("P", p), ("K", k)) if level == "Low"]
    if low:
        tips.append(f"Low {', '.join(low)}: ask an agriculture officer for the correct quantity.")
    if ph < 5.5:
        tips.append("The soil is strongly acidic. Seek expert advice before correcting it.")
    elif ph > 8.0:
        tips.append("The soil is strongly alkaline. Seek expert advice before correcting it.")
    tips.append("Add organic matter, rotate crops (include legumes) and avoid over-irrigation.")
    return tips
