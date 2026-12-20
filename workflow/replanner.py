def compare(trip, revised):
    acts = {a["id"]: a for a in trip["activities"]}
    rows = []
    for c in revised["changes"]:
        a = acts[c["activity_id"]]
        if c["change_type"] == "kept":
            after = f"Day {a['day']}: {a['name']}"
        elif c["change_type"] == "rescheduled":
            after = f"Day {c['new_day']}: {a['name']}"
        elif c["change_type"] == "replaced":
            after = f"Day {a['day']}: {c['replacement']}"
        else:
            after = "Removed / postponed"
        rows.append({
            "activity_id": a["id"],
            "before": f"Day {a['day']}: {a['name']}",
            "after": after,
            "change_type": c["change_type"],
            "reason": c["reason"],
        })

    budget = trip["trip"]["budget_inr"]
    extra = revised["extra_cost_inr"] or 0
    return {
        "scenario": f"{revised['scenario_type']} ({revised['disruption_status']})",
        "rows": rows,
        "summary": revised["summary"],
        "extra_cost_inr": extra,
        "budget_inr": budget,
        "extra_cost_share_of_budget_pct": round(100 * extra / budget, 1),
        "requires_user_approval": revised["requires_user_approval"],
    }