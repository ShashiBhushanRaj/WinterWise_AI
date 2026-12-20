from risk_engine.traveller_risk import traveller_precautions

CONF_NOTE = ("Weather values are model forecasts, not road measurements, "
             "so confidence is capped at medium.")


def explain(route_result, profile):
    segs = route_result["segments"]
    overall = route_result["overall_category"]

    lines = [f"Overall route status: {overall}."]
    if route_result["closed_segments"]:
        lines.append("Closed segments: " + ", ".join(route_result["closed_segments"]) + ".")
    if route_result["unknown_segments"]:
        lines.append("No data for: " + ", ".join(route_result["unknown_segments"]) + ".")

    details = []
    for s in segs:
        details.append({
            "segment_id": s["segment_id"],
            "category": s["category"],
            "factors": s["factors"],
            "data_confidence": s["data_confidence"],
            "source_timestamp": s["source_timestamp"],
        })

    return {
        "summary": " ".join(lines),
        "segments": details,
        "precautions": traveller_precautions(profile, overall, segs),
        "notes": [CONF_NOTE],
    }