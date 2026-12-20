import json

DRAFT = "https://json-schema.org/draft/2020-12/schema"
NUM_OR_NULL = {"type": ["number", "null"]}

schemas = {
    "weather_record": {
        "title": "WeatherRecord", "type": "object",
        "required": ["location_id", "latitude", "longitude", "timestamp", "source", "record_type"],
        "properties": {
            "location_id": {"type": "string"},
            "latitude": {"type": "number"},
            "longitude": {"type": "number"},
            "timestamp": {"type": "string"},
            "temperature_c": NUM_OR_NULL,
            "precipitation_mm": NUM_OR_NULL,
            "snowfall_cm": NUM_OR_NULL,
            "visibility_m": NUM_OR_NULL,
            "wind_speed_kmh": NUM_OR_NULL,
            "source": {"type": "string"},
            "record_type": {"enum": ["forecast", "observation"]},
        },
    },
    "route_segment": {
        "title": "RouteSegment", "type": "object",
        "required": ["segment_id", "from", "to", "road_type", "max_elevation_m"],
        "properties": {
            "segment_id": {"type": "string"},
            "from": {"type": "string"},
            "to": {"type": "string"},
            "road_type": {"enum": ["highway", "hill", "high_altitude"]},
            "max_elevation_m": {"type": "number"},
        },
    },
    "scenario": {
        "title": "Scenario", "type": "object",
        "required": ["scenario_id", "type", "affected_segment", "severity", "start_time",
                     "end_time", "source", "status", "confidence", "effect", "suggested_response"],
        "properties": {
            "scenario_id": {"type": "string"},
            "type": {"enum": ["dense_fog", "heavy_snowfall", "road_closure",
                              "transport_delay", "extreme_cold", "landslide_report"]},
            "affected_segment": {"type": "string"},
            "severity": {"enum": ["low", "moderate", "high", "severe"]},
            "start_time": {"type": "string"},
            "end_time": {"type": "string"},
            "source": {"type": "string"},
            "status": {"enum": ["simulated", "reported", "confirmed"]},
            "confidence": {"type": "string"},
            "effect": {"enum": ["delay", "reduced_access", "closed",
                                "outdoor_risk", "needs_verification"]},
            "suggested_response": {"type": "string"},
        },
    },
    "risk_result": {
        "title": "RiskResult", "type": "object",
        "required": ["segment_id", "category", "data_confidence", "factors"],
        "properties": {
            "segment_id": {"type": "string"},
            "score": NUM_OR_NULL,
            "category": {"enum": ["low", "moderate", "high", "closed", "unknown"]},
            "factors": {"type": "array", "items": {"type": "string"}},
            "data_confidence": {"enum": ["low", "medium", "high"]},
            "source_timestamp": {"type": "string"},
        },
    },
    "simulation_result": {
        "title": "SimulationResult", "type": "object",
        "required": ["disruption_id", "disruption_status", "affected_segments",
                     "affected_activities", "affected_accommodation"],
        "properties": {
            "disruption_id": {"type": "string"},
            "disruption_status": {"enum": ["simulated", "reported", "confirmed"]},
            "affected_segments": {"type": "array", "items": {"type": "string"}},
            "affected_activities": {"type": "array", "items": {"type": "string"}},
            "affected_accommodation": {"type": "array", "items": {"type": "string"}},
            "notes": {"type": "string"},
        },
    },
    "revised_itinerary": {
        "title": "RevisedItinerary", "type": "object",
        "required": ["trip_id", "disruption_id", "changes", "requires_user_approval"],
        "properties": {
            "trip_id": {"type": "string"},
            "disruption_id": {"type": "string"},
            "changes": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["activity_id", "change_type", "reason"],
                    "properties": {
                        "activity_id": {"type": "string"},
                        "change_type": {"enum": ["kept", "rescheduled", "replaced", "removed"]},
                        "new_day": {"type": ["integer", "null"]},
                        "replacement": {"type": ["string", "null"]},
                        "reason": {"type": "string"},
                    },
                },
            },
            "extra_cost_inr": {"type": ["number", "null"]},
            "requires_user_approval": {"type": "boolean"},
        },
    },
}

for name, body in schemas.items():
    body["$schema"] = DRAFT
    with open(f"data/schemas/{name}.json", "w") as f:
        json.dump(body, f, indent=2)
    print("bana:", name)