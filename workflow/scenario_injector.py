from collections import Counter
from datetime import date, datetime, timedelta

from graph_engine.trip_graph import TripGraph
from risk_engine.route_risk import segment_worst_case

# Ye effects sirf warning dete hain, plan nahi badalte
CAUTION_EFFECTS = {"delay", "needs_verification", "outdoor_risk"}

# Naye din ke liye sirf ye categories allowed hain
OK_CATEGORIES = ("low", "moderate")
SEVERITY = {"low": 0, "moderate": 1, "unknown": 2, "high": 3, "closed": 4}


def _day_window(trip, day):
    d = date.fromisoformat(trip["trip"]["start_date"]) + timedelta(days=day - 1)
    b = datetime(d.year, d.month, d.day)
    return b, b + timedelta(hours=24)


def _activity_window(trip, a, day=None):
    b, _ = _day_window(trip, day or a["day"])
    b = b + timedelta(hours=a.get("departure_hour", 0))
    return b, b + timedelta(hours=a.get("duration_hours", 24))


def _scenario_window(sc):
    s = datetime.fromisoformat(sc["start_time"]).replace(tzinfo=None)
    e = datetime.fromisoformat(sc["end_time"]).replace(tzinfo=None)
    return s, e


def _overlap(b1, e1, b2, e2):
    return b1 < e2 and b2 < e1


def _day_risk(trip, a, day, weather):
    """Activity ko `day` pe karne ka worst-case risk. Weather na ho to None."""
    if weather is None:
        return None
    window = [_activity_window(trip, a, day)]
    worst = None
    for sid in a["depends_on"]:
        r = segment_worst_case(sid, weather, window)
        if worst is None or SEVERITY.get(r["category"], 2) > SEVERITY.get(worst["category"], 2):
            worst = r
    return worst


def _risk_text(r):
    return f"{r['category']} ({'; '.join(r['factors'])} @ {r['source_timestamp']})"


def _find_free_day(trip, a, affected_segs, occupancy, w0, w1, weather):
    """(day, risk, skipped_notes). Pehla aur aakhri din travel ke hain."""
    last = max(x["day"] for x in trip["activities"])
    skipped = []
    for day in range(2, last):
        if day == a["day"] or occupancy[day] >= 2:
            continue
        if _overlap(*_day_window(trip, day), w0, w1):
            continue
        if any(x["day"] == day and set(x["depends_on"]) & set(affected_segs)
               for x in trip["activities"]):
            continue
        risk = _day_risk(trip, a, day, weather)
        if risk is not None and risk["category"] not in OK_CATEGORIES:
            skipped.append(f"Day {day} skipped: risk level is {_risk_text(risk)}.")
            continue
        return day, risk, skipped
    return None, None, skipped


def replan(trip, scenario, disruption_id, catalog, weather=None):
    g = TripGraph.from_trip(trip)
    g.add_disruption(disruption_id, scenario["affected_segment"], scenario["status"],
                     scenario["effect"], scenario["type"])
    impact = g.impact(disruption_id)
    w0, w1 = _scenario_window(scenario)
    effect = scenario["effect"]
    seg = scenario["affected_segment"]

    occupancy = Counter(a["day"] for a in trip["activities"])
    used, extra, changes = set(), 0, []

    def add(aid, ctype, reason, new_day=None, replacement=None):
        changes.append({"activity_id": aid, "change_type": ctype, "new_day": new_day,
                        "replacement": replacement, "reason": reason})

    for a in trip["activities"]:
        aid = a["id"]

        if aid not in impact["affected_activities"]:
            add(aid, "kept", f"Does not depend on {seg}.")
            continue

        b, e = _activity_window(trip, a)
        if not _overlap(b, e, w0, w1):
            add(aid, "kept", f"Depends on {seg} but is scheduled outside the disruption window.")
            continue

        if effect in CAUTION_EFFECTS:
            add(aid, "kept", f"{scenario['type']} ({scenario['status']}) overlaps this activity. "
                             "Kept, but verify conditions and allow extra time.")
            continue

        # effect = closed ya reduced_access: plan badalna padega
        if not a["outdoor"]:
            add(aid, "removed", f"Travel on {seg} is affected and no alternative route is "
                                "available in the data. Postpone the journey or verify the route.")
            continue

        day, risk, skipped = _find_free_day(
            trip, a, impact["affected_segments"], occupancy, w0, w1, weather)
        skip_text = " ".join(skipped)

        if day:
            occupancy[day] += 1
            occupancy[a["day"]] -= 1
            if risk is None:
                check = "Forecast risk for the new day was not checked."
            else:
                check = f"New day forecast risk: {_risk_text(risk)}. Model forecast, verify before going."
            add(aid, "rescheduled",
                f"{seg} is affected ({effect}) on its original day. Moved to day {day}. "
                f"{check} {skip_text}".strip(), new_day=day)
            continue

        alt = next((x for x in catalog if x["id"] not in used), None)
        if alt:
            used.add(alt["id"])
            extra += alt["cost_inr"]
            add(aid, "replaced",
                f"{seg} is affected ({effect}) and no safe free day is available. "
                f"Replaced with an indoor option. {skip_text}".strip(),
                replacement=alt["name"])
        else:
            add(aid, "removed", f"{seg} is affected and no alternative is available. {skip_text}".strip())

    summary = dict(Counter(c["change_type"] for c in changes))
    return {
        "trip_id": trip["trip"]["id"],
        "disruption_id": disruption_id,
        "disruption_status": scenario["status"],
        "scenario_type": scenario["type"],
        "effect": effect,
        "changes": changes,
        "summary": summary,
        "extra_cost_inr": extra,
        "requires_user_approval": True,
    }