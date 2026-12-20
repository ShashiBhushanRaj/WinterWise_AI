from app.risk_engine.feature_engineering import (
    extract_weather_features,
)
from app.risk_engine.risk_calculator import calculate_risk
from app.risk_engine.risk_explainer import explain_risk


def assess_weather_risk(weather):
    features = extract_weather_features(weather)
    assessment = calculate_risk(features)
    explanation = explain_risk(features, assessment)

    return {
        **assessment,
        "explanation": explanation,
    }