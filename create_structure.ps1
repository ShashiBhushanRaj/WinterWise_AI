
$ErrorActionPreference = "Stop"

# Run this script from the WINTERWISE root folder
$root = Get-Location

$files = @'
frontend/public/logo.svg
frontend/public/favicon.svg
frontend/public/images/winter-hero.jpg
frontend/public/images/himalayas.jpg
frontend/public/images/manali.jpg
frontend/public/images/snowfall.jpg
frontend/public/icons/.gitkeep
frontend/src/app/router.tsx
frontend/src/app/providers.tsx
frontend/src/app/constants.ts
frontend/src/layouts/DashboardLayout.tsx
frontend/src/layouts/AuthLayout.tsx
frontend/src/layouts/FullscreenLayout.tsx
frontend/src/components/common/Navbar.tsx
frontend/src/components/common/Sidebar.tsx
frontend/src/components/common/PageHeader.tsx
frontend/src/components/common/SearchBar.tsx
frontend/src/components/common/NotificationBell.tsx
frontend/src/components/common/LoadingScreen.tsx
frontend/src/components/common/ErrorState.tsx
frontend/src/components/common/StatusBadge.tsx
frontend/src/components/dashboard/DashboardHeader.tsx
frontend/src/components/dashboard/RiskOverviewCard.tsx
frontend/src/components/dashboard/WeatherAlertCard.tsx
frontend/src/components/dashboard/ActiveTripCard.tsx
frontend/src/components/dashboard/SafetyScoreCard.tsx
frontend/src/components/dashboard/AIInsightsCard.tsx
frontend/src/components/dashboard/TripOverviewCard.tsx
frontend/src/components/dashboard/RecentAlerts.tsx
frontend/src/components/maps/WinterRiskMap.tsx
frontend/src/components/maps/MapContainer.tsx
frontend/src/components/maps/MapControls.tsx
frontend/src/components/maps/MapStyleSelector.tsx
frontend/src/components/maps/TerrainLayer.tsx
frontend/src/components/maps/RouteLayer.tsx
frontend/src/components/maps/RiskRouteLayer.tsx
frontend/src/components/maps/ElevationProfile.tsx
frontend/src/components/maps/RiskMarkers.tsx
frontend/src/components/maps/DisruptionMarkers.tsx
frontend/src/components/maps/DestinationMarkers.tsx
frontend/src/components/maps/EmergencyMarkers.tsx
frontend/src/components/maps/MapLegend.tsx
frontend/src/components/maps/RouteDetailsPanel.tsx
frontend/src/components/digital-twin/TripGraph.tsx
frontend/src/components/digital-twin/GraphNode.tsx
frontend/src/components/digital-twin/GraphEdge.tsx
frontend/src/components/digital-twin/DependencyPanel.tsx
frontend/src/components/digital-twin/ImpactVisualization.tsx
frontend/src/components/digital-twin/TripTimeline.tsx
frontend/src/components/digital-twin/AffectedComponents.tsx
frontend/src/components/simulator/ScenarioSimulator.tsx
frontend/src/components/simulator/ScenarioSelector.tsx
frontend/src/components/simulator/ScenarioCard.tsx
frontend/src/components/simulator/SimulationProgress.tsx
frontend/src/components/simulator/SimulationResults.tsx
frontend/src/components/simulator/ImpactSummary.tsx
frontend/src/components/simulator/PlanComparison.tsx
frontend/src/components/itinerary/ItineraryTimeline.tsx
frontend/src/components/itinerary/ItineraryDayCard.tsx
frontend/src/components/itinerary/ActivityCard.tsx
frontend/src/components/itinerary/AccommodationCard.tsx
frontend/src/components/itinerary/RouteSummary.tsx
frontend/src/components/itinerary/BudgetSummary.tsx
frontend/src/components/itinerary/ReplanningPanel.tsx
frontend/src/components/intelligence/AgentActivityPanel.tsx
frontend/src/components/intelligence/AgentStatusCard.tsx
frontend/src/components/intelligence/AIRecommendation.tsx
frontend/src/components/intelligence/RiskBreakdown.tsx
frontend/src/components/intelligence/EvidencePanel.tsx
frontend/src/components/intelligence/DataFreshness.tsx
frontend/src/components/emergency/EmergencyCentre.tsx
frontend/src/components/emergency/HospitalCard.tsx
frontend/src/components/emergency/ShelterCard.tsx
frontend/src/components/emergency/EmergencyContacts.tsx
frontend/src/components/emergency/AssistanceMap.tsx
frontend/src/pages/LandingPage.tsx
frontend/src/pages/Dashboard.tsx
frontend/src/pages/PlanTrip.tsx
frontend/src/pages/MyTrips.tsx
frontend/src/pages/TripDetails.tsx
frontend/src/pages/RiskMap.tsx
frontend/src/pages/DigitalTwin.tsx
frontend/src/pages/Simulator.tsx
frontend/src/pages/Alerts.tsx
frontend/src/pages/Emergency.tsx
frontend/src/pages/CommunityReports.tsx
frontend/src/pages/AIInsights.tsx
frontend/src/pages/Profile.tsx
frontend/src/pages/Settings.tsx
frontend/src/hooks/useTrips.ts
frontend/src/hooks/useWeather.ts
frontend/src/hooks/useRisk.ts
frontend/src/hooks/useRoutes.ts
frontend/src/hooks/useDigitalTwin.ts
frontend/src/hooks/useSimulation.ts
frontend/src/hooks/useEmergency.ts
frontend/src/hooks/useAgents.ts
frontend/src/services/api.ts
frontend/src/services/tripService.ts
frontend/src/services/weatherService.ts
frontend/src/services/routeService.ts
frontend/src/services/riskService.ts
frontend/src/services/simulationService.ts
frontend/src/services/graphService.ts
frontend/src/services/agentService.ts
frontend/src/services/emergencyService.ts
frontend/src/store/tripStore.ts
frontend/src/store/mapStore.ts
frontend/src/store/simulationStore.ts
frontend/src/store/userStore.ts
frontend/src/store/notificationStore.ts
frontend/src/types/trip.ts
frontend/src/types/weather.ts
frontend/src/types/route.ts
frontend/src/types/risk.ts
frontend/src/types/simulation.ts
frontend/src/types/graph.ts
frontend/src/types/agent.ts
frontend/src/types/emergency.ts
frontend/src/data/mockTrips.ts
frontend/src/data/mockWeather.ts
frontend/src/data/mockScenarios.ts
frontend/src/data/mockAlerts.ts
frontend/src/utils/formatDate.ts
frontend/src/utils/riskUtils.ts
frontend/src/utils/mapUtils.ts
frontend/src/utils/geoUtils.ts
frontend/src/utils/validators.ts
frontend/src/styles/theme.css
frontend/src/styles/dashboard.css
frontend/src/styles/map.css
frontend/src/styles/animations.css
frontend/src/styles/responsive.css

backend/app/main.py
backend/app/dependencies.py
backend/app/core/config.py
backend/app/core/security.py
backend/app/core/logging.py
backend/app/core/exceptions.py
backend/app/core/middleware.py
backend/app/api/v1/router.py
backend/app/api/v1/trips.py
backend/app/api/v1/destinations.py
backend/app/api/v1/weather.py
backend/app/api/v1/routes.py
backend/app/api/v1/risk.py
backend/app/api/v1/simulation.py
backend/app/api/v1/itinerary.py
backend/app/api/v1/graph.py
backend/app/api/v1/emergency.py
backend/app/api/v1/alerts.py
backend/app/api/v1/reports.py
backend/app/api/v1/agents.py
backend/app/models/trip.py
backend/app/models/traveller.py
backend/app/models/destination.py
backend/app/models/route.py
backend/app/models/weather.py
backend/app/models/risk.py
backend/app/models/simulation.py
backend/app/models/alert.py
backend/app/models/report.py
backend/app/schemas/trip.py
backend/app/schemas/traveller.py
backend/app/schemas/destination.py
backend/app/schemas/route.py
backend/app/schemas/weather.py
backend/app/schemas/risk.py
backend/app/schemas/simulation.py
backend/app/schemas/itinerary.py
backend/app/schemas/graph.py
backend/app/schemas/emergency.py
backend/app/schemas/common.py
backend/app/services/trip_service.py
backend/app/services/weather_service.py
backend/app/services/route_service.py
backend/app/services/risk_service.py
backend/app/services/simulation_service.py
backend/app/services/itinerary_service.py
backend/app/services/graph_service.py
backend/app/services/emergency_service.py
backend/app/services/alert_service.py
backend/app/services/report_service.py
backend/app/repositories/trip_repository.py
backend/app/repositories/traveller_repository.py
backend/app/repositories/alert_repository.py
backend/app/repositories/report_repository.py
backend/app/database/connection.py
backend/app/database/sqlite.py
backend/app/database/dynamodb.py
backend/app/database/neo4j.py
backend/tests/conftest.py
backend/tests/test_trips.py
backend/tests/test_weather.py
backend/tests/test_routes.py
backend/tests/test_risk.py
backend/tests/test_simulation.py
backend/tests/test_itinerary.py
backend/tests/test_graph.py
backend/tests/test_agents.py
backend/requirements.txt
backend/pyproject.toml
backend/README.md

ai_engine/agents/__init__.py
ai_engine/agents/state.py
ai_engine/agents/orchestrator.py
ai_engine/agents/workflow.py
ai_engine/agents/nodes.py
ai_engine/agents/routing.py
ai_engine/agents/weather_agent.py
ai_engine/agents/risk_agent.py
ai_engine/agents/route_agent.py
ai_engine/agents/simulation_agent.py
ai_engine/agents/travel_agent.py
ai_engine/agents/emergency_agent.py
ai_engine/agents/prompts.py
ai_engine/tools/weather_tools.py
ai_engine/tools/route_tools.py
ai_engine/tools/risk_tools.py
ai_engine/tools/graph_tools.py
ai_engine/tools/simulation_tools.py
ai_engine/tools/itinerary_tools.py
ai_engine/tools/map_tools.py
ai_engine/tools/emergency_tools.py
ai_engine/llm/bedrock_client.py
ai_engine/llm/model_config.py
ai_engine/llm/response_generator.py
ai_engine/llm/structured_output.py
ai_engine/memory/conversation_memory.py
ai_engine/memory/traveller_preferences.py
ai_engine/memory/context_manager.py

risk_engine/__init__.py
risk_engine/feature_engineering.py
risk_engine/preprocessing.py
risk_engine/risk_calculator.py
risk_engine/risk_classifier.py
risk_engine/route_risk.py
risk_engine/traveller_risk.py
risk_engine/risk_explainer.py
risk_engine/thresholds.py
risk_engine/data_quality.py
risk_engine/ml/__init__.py
risk_engine/ml/features.py
risk_engine/ml/train.py
risk_engine/ml/predict.py
risk_engine/ml/evaluate.py
risk_engine/ml/models/.gitkeep

digital_twin/__init__.py
digital_twin/trip_graph.py
digital_twin/graph_schema.py
digital_twin/scenario_generator.py
digital_twin/scenario_runner.py
digital_twin/disruption_engine.py
digital_twin/dependency_analyzer.py
digital_twin/impact_analyzer.py
digital_twin/itinerary_optimizer.py
digital_twin/alternative_generator.py
digital_twin/comparison_engine.py

graph_engine/__init__.py
graph_engine/connection.py
graph_engine/nodes.py
graph_engine/relationships.py
graph_engine/queries.py
graph_engine/trip_dependencies.py
graph_engine/graph_traversal.py
graph_engine/graph_visualizer.py

data_engineering/collectors/weather_collector.py
data_engineering/collectors/imd_collector.py
data_engineering/collectors/road_collector.py
data_engineering/collectors/route_collector.py
data_engineering/collectors/elevation_collector.py
data_engineering/collectors/hospital_collector.py
data_engineering/collectors/accident_collector.py
data_engineering/processors/weather_processor.py
data_engineering/processors/route_processor.py
data_engineering/processors/incident_processor.py
data_engineering/processors/geo_processor.py
data_engineering/processors/data_validator.py
data_engineering/pipelines/weather_pipeline.py
data_engineering/pipelines/route_pipeline.py
data_engineering/pipelines/emergency_pipeline.py
data_engineering/pipelines/master_pipeline.py
data_engineering/schemas/weather_schema.py
data_engineering/schemas/route_schema.py
data_engineering/schemas/incident_schema.py
data_engineering/schemas/emergency_schema.py

integrations/weather/open_meteo_client.py
integrations/weather/imd_client.py
integrations/weather/forecast.py
integrations/maps/osm_client.py
integrations/maps/route_client.py
integrations/maps/location_client.py
integrations/maps/elevation_client.py
integrations/transport/transport_client.py
integrations/transport/disruption_client.py
integrations/emergency/hospital_finder.py
integrations/emergency/shelter_finder.py
integrations/emergency/emergency_directory.py
integrations/aws/s3_client.py
integrations/aws/sns_client.py
integrations/aws/dynamodb_client.py
integrations/aws/bedrock_client.py

data/synthetic/traveller_profiles.json
data/synthetic/demo_trips.json
data/synthetic/winter_scenarios.json
data/synthetic/simulated_disruptions.json
data/synthetic/simulation_outcomes.json
data/processed/.gitkeep
data/raw/weather/.gitkeep
data/raw/roads/.gitkeep
data/raw/elevation/.gitkeep
data/raw/accidents/.gitkeep
data/raw/emergency/.gitkeep
data/raw/disruptions/.gitkeep
data/processed/weather_features.csv
data/processed/route_features.csv
data/processed/emergency_locations.geojson
data/processed/merged_risk_dataset.csv
data/ml/risk_training.csv
data/ml/risk_validation.csv
data/ml/risk_test.csv
data/schemas/weather_schema.json
data/schemas/trip_schema.json
data/schemas/disruption_schema.json

infrastructure/aws/bedrock/.gitkeep
infrastructure/aws/s3/.gitkeep
infrastructure/aws/dynamodb/.gitkeep
infrastructure/aws/lambda/.gitkeep
infrastructure/aws/sns/.gitkeep
infrastructure/aws/iam/.gitkeep
infrastructure/deployment/deploy_frontend.sh
infrastructure/deployment/deploy_backend.sh
infrastructure/deployment/environment_setup.md
infrastructure/monitoring/cloudwatch.md
infrastructure/monitoring/logging_config.py

scripts/setup_environment.ps1
scripts/collect_datasets.py
scripts/process_datasets.py
scripts/generate_demo_data.py
scripts/seed_database.py
scripts/seed_graph.py
scripts/test_integrations.py
scripts/run_demo.py

docs/architecture.md
docs/project_overview.md
docs/frontend_architecture.md
docs/backend_architecture.md
docs/api_documentation.md
docs/agent_workflow.md
docs/risk_engine.md
docs/graph_schema.md
docs/digital_twin.md
docs/data_dictionary.md
docs/aws_deployment.md
docs/demo_script.md

.github/workflows/frontend-checks.yml
.github/workflows/backend-checks.yml
'@ -split "`r?`n" | Where-Object { $_.Trim() -ne "" }

foreach ($relativePath in $files) {
    $fullPath = Join-Path $root $relativePath
    $parent = Split-Path -Parent $fullPath

    if (!(Test-Path $parent)) {
        New-Item -ItemType Directory -Path $parent -Force | Out-Null
    }

    if (!(Test-Path $fullPath)) {
        New-Item -ItemType File -Path $fullPath -Force | Out-Null
    }
}

# Create starter configuration files only if they are missing.
if (!(Test-Path "backend/requirements.txt") -or (Get-Item "backend/requirements.txt").Length -eq 0) {
    @"
fastapi
uvicorn[standard]
pydantic
pydantic-settings
python-dotenv
httpx
neo4j
langgraph
boto3
"@ | Set-Content "backend/requirements.txt"
}

if (!(Test-Path ".env.example")) {
    @"
# Backend
BACKEND_HOST=127.0.0.1
BACKEND_PORT=8000

# Weather provider
OPEN_METEO_BASE_URL=https://api.open-meteo.com

# Neo4j
NEO4J_URI=
NEO4J_USERNAME=
NEO4J_PASSWORD=

# AWS
AWS_REGION=ap-south-1
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
BEDROCK_MODEL_ID=
"@ | Set-Content ".env.example"
}

Write-Host "`nWINTERWISE folder structure created successfully!" -ForegroundColor Green
Write-Host "Root: $root"
Write-Host "Files processed: $($files.Count)"
