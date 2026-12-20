# WINTERWISE AI ❄️

### Intelligent Winter Travel Risk Prediction, Digital Twin Simulation & Traveller Safety Platform

<p align="center">
  <strong>Don't just plan your winter journey. Prepare for everything that could change it.</strong>
</p>

WINTERWISE AI is an intelligent winter travel planning and safety platform designed to help travellers understand environmental risks, prepare for disruptions, simulate possible travel scenarios, and make better-informed decisions before and during winter journeys.

The platform brings together weather intelligence, risk assessment, route planning, trip simulation, community reporting, emergency information, and an AI-powered travel assistant in one integrated application.

---

## Table of Contents

1. [Project Overview](#-project-overview)
2. [Problem Statement](#-problem-statement)
3. [Our Solution](#-our-solution)
4. [Key Features](#-key-features)
5. [System Architecture](#-system-architecture)
6. [Technology Stack](#-technology-stack)
7. [Project Structure](#-project-structure)
8. [How the Platform Works](#-how-the-platform-works)
9. [AI and Intelligence Components](#-ai-and-intelligence-components)
10. [Solo AI – Pink Jumbo](#-solo-ai--pink-jumbo)
11. [Getting Started](#-getting-started)
12. [Environment Configuration](#-environment-configuration)
13. [Running the Application](#-running-the-application)
14. [API Documentation](#-api-documentation)
15. [Security](#-security)
16. [Data Sources and Integrations](#-data-sources-and-integrations)
17. [Testing](#-testing)
18. [Deployment](#-deployment)
19. [Current Limitations](#-current-limitations)
20. [Future Roadmap](#-future-roadmap)
21. [Contributing](#-contributing)
22. [Disclaimer](#-disclaimer)
23. [License](#-license)

---

## 🌨️ Project Overview

Winter travel can be unpredictable. Snowfall, freezing temperatures, poor visibility, strong winds, precipitation, and changing road conditions can turn an ordinary journey into a potentially dangerous experience.

Traditional travel applications primarily focus on navigation and estimated arrival times. WINTERWISE aims to go further by combining environmental risk intelligence with trip-aware planning and scenario simulation.

Instead of simply answering:

> How do I reach my destination?

WINTERWISE aims to help travellers answer:

- What environmental risks could affect my journey?
- Which parts of my journey may be more vulnerable?
- How could changing weather conditions affect my trip?
- What happens if a disruption occurs?
- What alternative actions should I consider?
- How can I prepare before travelling?

**Project vision:** Build an intelligent, modular, and extensible winter travel safety ecosystem.

---

## 🚨 Problem Statement

Winter travellers face several challenges:

1. **Unpredictable weather:** Weather conditions can change rapidly during winter journeys.
2. **Fragmented information:** Travellers often need to consult multiple applications for weather, navigation, and safety information.
3. **Limited risk awareness:** Standard navigation tools do not necessarily provide a comprehensive winter-specific risk assessment.
4. **Lack of scenario preparation:** Travellers may not understand how disruptions could affect their planned journey.
5. **Information gaps:** Travellers may lack a convenient way to share local observations and community reports.
6. **Decision-making difficulties:** Travellers need understandable information to evaluate possible risks and alternatives.

WINTERWISE is designed to bring these capabilities together through an integrated intelligence platform.

---

## 💡 Our Solution

WINTERWISE combines multiple interconnected modules:

| Module | Purpose |
|---|---|
| Winter Risk Intelligence | Evaluates environmental winter risk indicators |
| Trip Planning | Helps users plan journeys |
| Trip Digital Twin | Represents a planned journey for analysis |
| Disruption Simulator | Explores hypothetical disruption scenarios |
| Autonomous Replanning | Generates alternative planning proposals |
| Community Reports | Provides a platform for traveller observations |
| Winter Alerts | Displays relevant alerts and notifications |
| Emergency Centre | Provides an interface for emergency-related information |
| Solo AI | Conversational winter travel assistance |

The platform is designed around a modular architecture so that individual components can be developed, tested, and improved independently.

---

## 🚀 Key Features

### 1. Intelligent Winter Risk Assessment

The Winter Risk Intelligence Engine evaluates multiple environmental indicators to produce a consolidated winter risk score.

Factors include:

- Snowfall
- Visibility
- Precipitation
- Wind gusts
- Snow depth
- Freezing conditions

The risk engine uses weighted indicators and threshold-based calculations to estimate environmental risk.

The output is intended to make complex weather information easier to understand.

### 2. Interactive Winter Risk Map

The risk map provides a geographical interface for exploring winter-related risk information.

Planned capabilities include:

- Interactive map navigation
- Destination exploration
- Geographical risk visualisation
- Route-related context
- Risk indicator presentation

The map interface is built using MapLibre and OpenStreetMap-based mapping resources.

### 3. Smart Trip Planning

The trip planning module provides the interface for creating and managing journeys.

Users can work with:

- Starting location
- Destination
- Planned journey information
- Route information
- Trip-related risk context

### 4. Trip Digital Twin

The Trip Digital Twin provides a digital representation of a planned journey for analysis and simulation.

It is intended to help users understand how changing conditions could affect their travel plans.

The digital twin architecture can be extended with additional environmental, geographical, and trip-related data.

### 5. Disruption Simulator

The simulator explores hypothetical winter disruption scenarios.

Examples include:

- Increased snowfall
- Reduced visibility
- Stronger wind conditions
- Increased precipitation
- Freezing conditions

The simulator calculates scenario impact scores to help users understand potential changes in their journey.

These scores represent scenario-based impact assessments, not statistically validated probabilities of an event occurring.

### 6. Autonomous Replanning

WINTERWISE includes a replanning workflow designed to generate alternative journey proposals when conditions change.

The objective is to help travellers evaluate possible alternatives instead of relying entirely on their original travel plan.

Replanning proposals are advisory. They do not automatically execute or save changes to a user's journey.

### 7. Community Reports

The Community Reports module provides an interface for travellers to share observations and reports about winter travel conditions.

Potential report categories include:

- Snow-related observations
- Road-condition observations
- Visibility concerns
- Weather-related disruptions
- General travel safety reports

Community submissions should be treated as user-generated information and not automatically as verified official reports.

### 8. Winter Alerts

The Winter Alerts module provides an interface for presenting relevant winter-related notifications and alert information.

Its functionality can be extended as verified alert integrations become available.

### 9. Emergency Centre

The Emergency Centre provides a dedicated interface for emergency-related travel information.

It is designed to make relevant emergency resources and information easier to access.

The platform does not currently claim to dispatch emergency services or contact authorities automatically.

---

## 🏗️ System Architecture

WINTERWISE follows a modular full-stack architecture.

```text
                       WINTERWISE AI
                             |
              +--------------+--------------+
              |                             |
        FRONTEND APPLICATION           BACKEND API
              |                             |
        React + TypeScript              FastAPI
              |                             |
       +------+------+             +--------+---------+
       |      |      |             |        |         |
    Dashboard Maps  Chat         Auth   Services   API Routes
       |      |      |             |        |         |
       +------+------+-------------+--------+---------+
                             |
                   INTELLIGENCE LAYER
                             |
         +-------------------+-------------------+
         |                   |                   |
    Risk Engine         AI Engine          Graph Engine
         |                   |                   |
   Risk Scoring       Solo AI / LLM       Relationships
         |                   |                   |
         +-------------------+-------------------+
                             |
                     DATA AND STORAGE
                             |
                   Database / Integrations
```

### Architecture Layers

**Frontend Layer**

Responsible for user interaction, dashboards, maps, forms, trip visualisation, and conversational interfaces.

**Backend Layer**

Responsible for authentication, request validation, business logic, API endpoints, database interaction, and communication between application modules.

**Intelligence Layer**

Contains risk assessment, AI-related workflows, graph-related functionality, and trip simulation logic.

**Data Layer**

Manages application data and connections to supported external data sources.

---

## 🧰 Technology Stack

| Category | Technologies |
|---|---|
| Frontend | React, TypeScript |
| Frontend Build Tool | Vite |
| Routing | React Router |
| HTTP Communication | Axios |
| Backend | Python, FastAPI |
| Data Validation | Pydantic |
| Database | SQLite |
| AI Model | Qwen2.5-1.5B-Instruct GGUF |
| Local LLM Runtime | llama.cpp |
| AI Orchestration | LangGraph |
| Maps | MapLibre, OpenStreetMap |
| Weather Data | Open-Meteo |
| Route Data | OSRM |
| Testing | Pytest |
| Version Control | Git, GitHub |

Individual modules may use additional libraries as development progresses.

---

## 📁 Project Structure

The project is organised as a modular monorepo.

```text
WINTERWISE_AI/
│
├── frontend/
│   ├── public/
│   │
│   ├── src/
│   │   ├── app/
│   │   │   ├── router.tsx
│   │   │   ├── providers.tsx
│   │   │   └── constants.ts
│   │   │
│   │   ├── components/
│   │   │   ├── common/
│   │   │   ├── dashboard/
│   │   │   ├── maps/
│   │   │   ├── digital-twin/
│   │   │   ├── simulator/
│   │   │   ├── itinerary/
│   │   │   ├── intelligence/
│   │   │   ├── emergency/
│   │   │   └── chat/
│   │   │
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── store/
│   │   ├── types/
│   │   ├── data/
│   │   ├── utils/
│   │   ├── styles/
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── index.css
│   │
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── auth.py
│   │   │       ├── trips.py
│   │   │       ├── weather.py
│   │   │       ├── routes.py
│   │   │       ├── risk.py
│   │   │       ├── graph.py
│   │   │       ├── itinerary.py
│   │   │       ├── emergency.py
│   │   │       ├── reports.py
│   │   │       ├── agents.py
│   │   │       ├── chat.py
│   │   │       └── router.py
│   │   │
│   │   ├── core/
│   │   ├── database/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── dependencies.py
│   │   └── main.py
│   │
│   ├── tests/
│   ├── requirements.txt
│   └── pyproject.toml
│
├── ai_engine/
├── risk_engine/
├── digital_twin/
├── graph_engine/
├── data_engineering/
├── integrations/
├── data/
├── infrastructure/
├── scripts/
├── docs/
├── .github/
├── .gitignore
├── .env.example
└── README.md
```

*Note: This is the intended module organisation. Some directories and modules may be expanded as implementation continues.*

---

## ⚙️ How the Platform Works

A typical user workflow is:

1. The traveller opens WINTERWISE.
2. The user accesses the dashboard and relevant travel features.
3. The user provides journey information through the trip planning interface.
4. The backend processes the request and accesses supported data services.
5. Weather-related indicators are evaluated by the risk engine.
6. Risk information is presented through the platform.
7. The traveller can explore the journey using the map and digital twin interfaces.
8. The disruption simulator can evaluate hypothetical changes in environmental conditions.
9. Replanning functionality can generate alternative proposals.
10. Solo AI provides conversational assistance for general winter travel questions.

The exact workflow and available data depend on the implementation and integrations currently enabled.

---

## 🧠 AI and Intelligence Components

### Winter Risk Intelligence Engine

The risk engine combines selected winter environmental factors using weighted calculations.

The current configured weighting is:

| Risk Factor | Weight |
|---|---:|
| Snowfall | 25% |
| Visibility | 25% |
| Precipitation | 15% |
| Wind Gusts | 15% |
| Snow Depth | 10% |
| Freezing Conditions | 10% |
| **Total** | **100%** |

The engine applies threshold-based scoring and combines the results into a consolidated risk assessment.

The weights and thresholds are configurable as the model evolves.

### Digital Twin and Simulation

The digital twin and simulator are designed to provide scenario-based analysis of journeys.

They support the broader objective of moving from static travel planning towards more adaptive travel preparation.

### Graph Engine

The graph engine provides a modular foundation for representing relationships between entities and travel-related information.

### LangGraph Orchestration

LangGraph is included as an orchestration technology for coordinating multi-step intelligence workflows.

The presence of orchestration does not imply that every application workflow is currently autonomous or powered by an LLM.

---

## 🐘 Solo AI – Pink Jumbo

**Solo AI** is the conversational AI assistant integrated into WINTERWISE.

Its friendly identity is represented by **Pink Jumbo**, a cute pink elephant mascot.

Solo AI is designed to assist travellers with winter travel-related questions and general platform guidance.

### Model

- Model: `Qwen2.5-1.5B-Instruct`
- Format: GGUF
- Quantisation: Q4_K_M
- Runtime: llama.cpp
- Inference: Self-hosted local model server
- API dependency: No third-party hosted inference API is required.

### How It Works

```text
User
  |
  v
WINTERWISE Frontend
  |
  v
Solo AI Chat Widget
  |
  v
FastAPI Chat Endpoint
  |
  v
Chat Service
  |
  v
Local llama.cpp Server
  |
  v
Qwen2.5-1.5B-Instruct
  |
  v
Generated Response
  |
  v
Frontend Chat Interface
```

### Important Design Decisions

- The model is served through a self-hosted inference runtime.
- The frontend communicates with the WINTERWISE backend.
- The backend communicates with the local model server.
- The model server should not be exposed publicly.
- No Hugging Face Inference API is required for inference.
- Model weights must be downloaded and available in the deployment environment.

**Current scope:** Solo AI is a general conversational assistant. It does not currently have unrestricted access to private trip records, live road closures, or emergency dispatch systems.

---

## 💻 Getting Started

### Prerequisites

Install the following software before running the project:

| Software | Purpose |
|---|---|
| Python 3.12 | Backend development |
| Node.js and npm | Frontend development |
| Git | Version control |
| llama.cpp | Local AI inference |
| Modern web browser | Application access |

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/WINTERWISE_AI.git
cd WINTERWISE_AI
```

Replace `YOUR_USERNAME` with the GitHub repository owner's username.

### 2. Backend Setup

Open a terminal:

```powershell
cd backend
```

Create a virtual environment:

```powershell
py -3.12 -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create the backend environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` with the required local configuration.

Do not commit this file to GitHub.

### 3. Frontend Setup

Open another terminal:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Create the frontend environment file if the application configuration requires one:

```powershell
Copy-Item .env.example .env
```

Only public, non-secret configuration should be placed in frontend environment variables.

### 4. Solo AI Model Setup

Install llama.cpp using a supported Windows installation method.

Download the configured model through the llama.cpp Hugging Face support:

```powershell
llama-server -hf "Qwen/Qwen2.5-1.5B-Instruct-GGUF:Q4_K_M" --host 127.0.0.1 --port 8081 --ctx-size 2048 --n-gpu-layers 0
```

If `llama-server` is not recognised, run it using the full path to the executable installed on your system.

Keep the model server terminal running while using Solo AI.

The first launch may need to download model weights.

---

## ▶️ Running the Application

WINTERWISE requires the backend, frontend, and model server to run separately when using Solo AI locally.

### Terminal 1 – Start the AI Model Server

```powershell
llama-server -hf "Qwen/Qwen2.5-1.5B-Instruct-GGUF:Q4_K_M" --host 127.0.0.1 --port 8081 --ctx-size 2048 --n-gpu-layers 0
```

### Terminal 2 – Start the Backend

```powershell
cd WINTERWISE_AI\backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

### Terminal 3 – Start the Frontend

```powershell
cd WINTERWISE_AI\frontend
npm run dev
```

Open the local URL printed by Vite in your terminal.

The backend API documentation is normally available at:

```text
http://127.0.0.1:8000/docs
```

The exact host, port, and frontend URL depend on the project's configuration.

---

## 🔐 Environment Configuration

Use `.env.example` to document the configuration required by the application.

Example backend configuration:

```env
APP_NAME=WINTERWISE AI
ENVIRONMENT=development
DEBUG=false

DATABASE_URL=sqlite:///./winterwise.db

SECRET_KEY=replace_with_a_secure_random_secret
ACCESS_TOKEN_EXPIRE_MINUTES=30

CORS_ORIGINS=http://localhost:5173

SOLO_AI_BASE_URL=http://127.0.0.1:8081
```

This is an illustrative template. Match variable names to the actual application settings before running the backend.

Never commit actual secrets, passwords, access tokens, database credentials, or private keys.

---

## 🔌 API Documentation

The backend exposes versioned REST API endpoints through FastAPI.

The API is organised into functional modules, including:

| API Module | Responsibility |
|---|---|
| Authentication | User authentication and access control |
| Trips | Journey management |
| Weather | Weather information |
| Routes | Route-related functionality |
| Risk | Winter risk assessment |
| Graph | Graph-related operations |
| Itinerary | Itinerary functionality |
| Emergency | Emergency-related information |
| Reports | Community reporting |
| Agents | Intelligence workflow endpoints |
| Chat | Solo AI conversation |

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

The actual endpoint paths and request schemas are defined by the backend router and individual API modules.

---

## 🛡️ Security

Security is treated as a core engineering requirement.

WINTERWISE follows these security principles:

### Authentication and Authorisation

- Authentication for protected application endpoints.
- Token-based authentication where configured.
- User-specific access control.
- Ownership checks for protected resources.

### Secrets Management

- Secrets stored in environment variables.
- `.env` files excluded from version control.
- No private credentials embedded in frontend code.
- No secret values in public repositories.

### API Protection

- Input validation using Pydantic.
- Request rate limiting.
- Restricted CORS configuration.
- Safe error responses.
- Controlled access to backend resources.

### AI Security

- The model server is bound to localhost for local development.
- User messages are validated before processing.
- The AI assistant must not claim to access information it cannot access.
- AI-generated responses should not be treated as verified emergency or weather data.

### Data Protection

- Avoid logging passwords, tokens, or sensitive personal information.
- Use least-privilege access for integrations.
- Protect traveller information.
- Validate user-generated reports.

Security controls must be reviewed and strengthened before production deployment.

---

## 🌍 Data Sources and Integrations

WINTERWISE is designed to work with accessible weather, mapping, and routing resources.

| Service | Intended Use |
|---|---|
| Open-Meteo | Weather data |
| OpenStreetMap | Map-related geographical data |
| MapLibre | Interactive map rendering |
| OSRM | Route information |
| Hugging Face | Access to open model weights |
| llama.cpp | Self-hosted model inference |

External services may have attribution, usage, rate, and licensing requirements. Their public demonstration endpoints should not be assumed to provide production-level availability or service guarantees.

---

## 🧪 Testing

Backend tests are maintained using Pytest.

Run the backend test suite:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pytest -v
```

Frontend production build:

```powershell
cd frontend
npm run build
```

Testing should cover:

- API endpoint behaviour
- Input validation
- Authentication and authorisation
- Risk calculation
- Simulation logic
- Frontend TypeScript compilation
- AI service availability
- Error handling

---

## ☁️ Deployment

WINTERWISE is designed with deployment flexibility in mind.

Potential deployment components include:

| Component | Deployment Requirement |
|---|---|
| React frontend | Static web hosting |
| FastAPI backend | Python application server |
| SQLite database | Persistent storage |
| Solo AI | Self-hosted model runtime |
| Model weights | Deployment server storage |

### AWS Deployment Considerations

The platform can be adapted for AWS deployment.

A possible architecture is:

```text
                   INTERNET
                       |
                       v
               FRONTEND HOSTING
                       |
                       v
                FASTAPI BACKEND
                       |
             +---------+---------+
             |                   |
             v                   v
         DATABASE          LOCAL AI SERVER
                                 |
                                 v
                          QWEN GGUF MODEL
```

The backend and model runtime can be hosted together on an appropriately sized compute instance, or separated if resources permit.

Deployment requires consideration of:

- Compute and memory requirements
- Model download and storage
- Persistent database storage
- HTTPS and secure networking
- Process management
- Resource monitoring
- Backup and recovery
- Cloud service costs

**Important:** AWS deployment is not included automatically by cloning this repository. A deployment operator must configure the required infrastructure, environment variables, model runtime, and services.

---

## ⚠️ Current Limitations

WINTERWISE is an evolving project. The following limitations should be understood:

1. Risk scores are heuristic assessments, not certified meteorological or road-safety assessments.
2. Scenario impact scores are not probabilities of disruptions occurring.
3. Replanning proposals are advisory and do not automatically modify or save trips.
4. Live road closure information is not currently guaranteed.
5. Emergency services are not automatically contacted.
6. Community reports may contain unverified user-generated information.
7. Solo AI currently operates as a general conversational assistant and does not have unrestricted access to private trip information.
8. Public weather and routing services may impose usage restrictions and do not necessarily offer production service guarantees.
9. Production deployment requires additional security, reliability, and operational testing.

These limitations are important when interpreting the platform's output.

---

## 🛣️ Future Roadmap

The project can evolve through the following improvements:

### Intelligence

- Improved winter risk modelling.
- More comprehensive environmental indicators.
- Historical weather analysis.
- Better calibration and validation of risk scores.
- Context-aware travel recommendations.

### Digital Twin

- More detailed journey representations.
- Dynamic environmental updates.
- Expanded disruption modelling.
- Improved scenario comparison.

### AI Assistant

- Context-aware assistance using verified platform data.
- Retrieval-augmented generation.
- Controlled access to user-authorised trip information.
- More structured travel planning workflows.

### Community Intelligence

- Improved report verification.
- Location-aware observations.
- Community feedback and moderation.
- Better integration of community information with risk visualisation.

### Platform Engineering

- Improved automated testing.
- Production-grade monitoring.
- More robust database architecture.
- Scalable model serving.
- Secure cloud deployment.
- CI/CD automation.

---

## 🤝 Contributing

Contributions and suggestions are welcome.

### Contribution Workflow

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Test the affected modules.
5. Commit your changes with a meaningful message.
6. Push your branch.
7. Open a Pull Request.

Example:

```bash
git checkout -b feature/your-feature-name

git add .

git commit -m "Add your feature description"

git push origin feature/your-feature-name
```

Please avoid committing:

- `.env` files
- Passwords and API credentials
- Private keys
- Local databases containing personal information
- Downloaded model weights
- Virtual environments
- `node_modules`

Report security vulnerabilities privately to the repository maintainer rather than publishing exploit details.

---

## ⚖️ Disclaimer

WINTERWISE is a technology project intended to support winter travel awareness, planning, and scenario exploration.

It is not a substitute for official weather warnings, road authority instructions, emergency services, professional judgement, or local safety guidance.

Users should independently verify critical travel and emergency information using appropriate official sources.

The platform's risk assessments and AI-generated responses may be incomplete or inaccurate. Do not rely on them as the sole basis for safety-critical decisions.

---

## 📄 License

No license has been specified yet.

Until a license is added to the repository, do not assume that the source code is available for unrestricted reuse, redistribution, or commercial use.

---

## ❄️ WINTERWISE AI

**Prepare for the unexpected. Travel with awareness. Stay winter-ready.**

