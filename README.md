# FaunaSense

AI-powered wildlife encounter analysis and decision-support system combining computer vision, anomaly detection, spatial reasoning, and contextual rescue guidance.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![Docker](https://img.shields.io/badge/Docker-Containerised-blue)
![Tests](https://github.com/Jaser-Alsubhi/FaunaSense/actions/workflows/tests.yml/badge.svg)
![CI](https://github.com/Jaser-Alsubhi/FaunaSense/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/License-MIT-green)

---

# Overview

FaunaSense is a full-stack wildlife decision-support platform designed to analyse user-submitted wildlife encounters using image classification, anomaly detection, and geographic plausibility analysis.

The system accepts an animal image and location, predicts the most likely species, evaluates whether the encounter appears visually unusual or geographically inconsistent, and provides contextual guidance and nearby rescue recommendations when required.

The project was developed as part of a final-year software engineering dissertation focused on combining artificial intelligence, geospatial reasoning, and software engineering into a unified decision-support workflow.

---

# How It Works

```mermaid
flowchart LR
    A["Photo and location"] --> B["ResNet50 species classifier"]
    B --> C["Visual anomaly check against healthy reference photos"]
    B --> D["GBIF location check (Haversine distance)"]
    C --> E["Rule-based decision engine"]
    D --> E
    E --> F["Risk level and species information"]
    E --> G["Nearby rescue organisations with directions"]
```

1. The user uploads a photo of an animal together with its location.
2. A fine-tuned ResNet50 identifies the species.
3. An unsupervised anomaly detector compares the photo with healthy reference photos of the same species.
4. The location is checked against GBIF occurrence records to see whether the species is expected nearby.
5. A rule-based engine combines the results into a risk level and, when needed, recommends nearby rescue organisations.

FaunaSense gives an initial indication only. It is not a veterinary diagnosis.

## Tech Stack

| Area | Technology |
|---|---|
| Backend | Python 3.12, FastAPI, Uvicorn, SQLAlchemy |
| Machine learning | PyTorch, ResNet50 (transfer learning) |
| Database | MySQL 8 |
| Frontend | HTML, CSS, JavaScript, Leaflet, OpenStreetMap |
| Infrastructure | Docker Compose, Nginx |
| Quality | pytest, ruff, GitHub Actions, Locust |
| Observability | Prometheus, Grafana, Sentry |

---

# Key Features

- Species classification using a fine-tuned ResNet50 model
- Multi-scale visual anomaly detection
- Spatial reasoning using GBIF occurrence data
- Geographic plausibility analysis with Haversine distance metrics
- Risk-aware rescue recommendation workflow
- Interactive wildlife encounter dashboard
- Leaflet.js + OpenStreetMap visualisation
- Dockerised multi-container architecture
- Monitoring with Prometheus and Grafana
- Runtime error tracking with Sentry
- Load testing with Locust
- CI/CD automation with GitHub Actions
- API-first FastAPI backend with automatic OpenAPI documentation
- MySQL relational database integration
- User authentication (bcrypt-hashed passwords, TOTP MFA) and account management

---
# Computer Vision Implementation

## Dataset

The classification model was trained using a curated subset of the iNaturalist dataset containing 12 UK-relevant species:

- Badger
- Canada Goose
- Cat
- Dog
- Grey Squirrel
- Hedgehog
- Mute Swan
- Pigeon
- Rabbit
- Red Fox
- Red Squirrel
- Roe Deer

### Dataset Statistics

| Split | Images per Class |
|---|---|
| Training | 150 |
| Validation | 50 |
| Testing | 50 |

Total dataset size: **3,000 images**

---

## Model Selection

Multiple architectures were evaluated:

| Model | Purpose |
|---|---|
| ResNet18 | Baseline comparison |
| MobileNetV2 | Lightweight deployment testing |
| EfficientNet-B0 | Accuracy-efficiency comparison |
| ResNet50 | Final selected model |

ResNet50 was selected due to stronger macro F1-score and balanced class performance.

---

## Training Enhancements

The final model incorporates:

- Transfer learning from ImageNet
- AdamW optimiser
- Cosine annealing learning rate scheduling
- Label smoothing
- MixUp augmentation
- Early stopping
- Test-time augmentation
- Temperature scaling calibration

---

# Visual Anomaly Detection

FaunaSense includes a custom unsupervised anomaly detection pipeline designed to identify visually unusual wildlife encounters.

Unlike standard classification systems, the anomaly engine evaluates whether an encounter deviates from expected appearance patterns for the predicted species.

The implementation combines:

- Global feature embeddings
- Fine-grained patch analysis
- Coarse regional feature analysis
- Confidence-aware scoring
- Cross-species contrast evaluation

The anomaly score is used as part of the final decision-support workflow rather than as a standalone classifier.

---

# Spatial Reasoning Engine

The spatial reasoning module evaluates whether an encounter is geographically plausible using GBIF occurrence records.

The system performs:

- Nearest occurrence analysis
- Radius-based density estimation
- Haversine distance calculations
- Local occurrence frequency analysis
- Plausibility classification

Possible outputs include:

- Typical Encounter
- Unusual Encounter
- Spatially Uncertain Encounter

GBIF occurrence records are cached locally to reduce repeated API requests and improve performance.

---

# Rescue Recommendation Logic

FaunaSense uses a rule-based decision engine to determine when rescue guidance should be presented.

Guidance may be triggered when:

- anomaly scores are elevated
- classification confidence is low
- spatial reasoning indicates unusual displacement
- combined uncertainty exceeds defined thresholds

When triggered, the system identifies nearby rescue organisations and provides contextual recommendations.

---

# Frontend

The frontend was implemented using:

- HTML
- CSS
- Vanilla JavaScript
- Leaflet.js
- OpenStreetMap

Key interface components include:

- Wildlife upload interface
- Interactive encounter analysis dashboard
- Species prediction visualisation
- Confidence and anomaly indicators
- Spatial reasoning summaries
- Rescue recommendation panels
- User profile and encounter history pages

---

# API Overview

The backend exposes RESTful endpoints through FastAPI.

## Example Endpoint

```http
POST /reports/upload
```

Form fields: `file`, `latitude`, `longitude`, optional `notes` and `user_id`.

### Example Response

```json
{
  "encounter_id": 12,
  "predictions": [
    {
      "species_name": "Red Fox",
      "species_key": "red_fox",
      "confidence": 0.93,
      "confidence_label": "high"
    }
  ],
  "visual_anomaly_flag": false,
  "visual_anomaly_score": 0.21,
  "visual_anomaly_label": "normal",
  "spatial_status": "typical",
  "spatial_reasoning": "Recorded sightings of this species are common near this location.",
  "gbif_density": 0.8,
  "unusualness_score": 0.1,
  "decision_label": "normal",
  "decision_reason": "Typical species for this area with no visual anomaly.",
  "show_rescues": false,
  "rescues": []
}
```

Interactive API documentation is automatically generated using OpenAPI/Swagger.

---

# Monitoring and Observability

FaunaSense integrates operational monitoring tools commonly used in production systems.

## Monitoring Stack

- Prometheus
- Grafana
- Sentry

Metrics monitored include:

- API request latency
- container health
- system resource usage
- error frequency
- backend availability

---

# DevOps and Deployment

The platform is fully containerised using Docker Compose.

## Infrastructure

| Technology | Purpose |
|---|---|
| Docker | Containerisation |
| Docker Compose | Multi-service orchestration |
| Azure VM | Cloud deployment (used during development) |
| Nginx | Reverse proxy |
| GitHub Actions | CI/CD automation |
| Prometheus | Metrics collection |
| Grafana | Dashboard visualisation |
| Sentry | Runtime error tracking |

The CI/CD workflow performs:

- dependency installation
- automated testing
- lint validation
- security auditing
- container validation
- deployment automation

---

# Repository Structure

```text
FaunaSense/
│
├── .github/                # GitHub Actions workflows
├── monitoring/             # Prometheus and Grafana configuration
├── nginx/                  # Reverse proxy configuration
├── project/
│   ├── frontend/           # Frontend pages and scripts
│   └── src/
│       ├── api/            # FastAPI routes
│       ├── services/       # Spatial reasoning and anomaly services
│       ├── database.py
│       ├── models.py
│       └── main.py
├── scripts/                # Utility and training scripts
├── tests/                  # Automated pytest suites
├── docs/                   # Dissertation figures and screenshots
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── pytest.ini
└── README.md
```

---

# Running the Project

## Prerequisites

- Python 3.12+
- Docker
- Docker Compose

---

## Clone Repository

```bash
git clone https://github.com/Jaser-Alsubhi/FaunaSense.git
cd FaunaSense
```

---

## Configure Environment

Copy the example environment file and adjust the values if needed:

```bash
cp .env.example .env
```

On Windows PowerShell use `Copy-Item .env.example .env`.

---

## Model Files

The trained model weights (about 94 MB) and the anomaly reference bank (about 120 MB) are not stored in this repository because of GitHub's file size limit. The application expects them at these paths:

- `artifacts_resnet_final_locked/resnet50_final_best.pth`
- `project/artifacts_visual_anomaly_bank.json`

The anomaly bank can be rebuilt from healthy training photos with `python scripts/build_visual_anomaly_bank.py`. Without the model file the API will not start, and without the anomaly bank image uploads will fail.

---

## Create Virtual Environment

### Windows

```bash
python -m venv .venv
.venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Run Locally

```bash
uvicorn project.src.main:app --reload
```

---

## Docker Deployment

### Build and Start Services

```bash
docker compose up --build
```

### Stop Services

```bash
docker compose down
```

---

## Access Services

| Service | URL |
|---|---|
| FastAPI API | http://localhost:8000 |
| Swagger Docs | http://localhost:8000/docs |
| Grafana | http://localhost:3000 |
| Prometheus | http://localhost:9090 |

---

# Testing

The project includes:

- unit testing
- API testing
- integration testing
- manual workflow testing
- load testing with Locust

Run tests using:

```bash
python -m pytest
```

Run lint checks using:

```bash
ruff check .
```

---

# Screenshots and Evidence

## Wildlife Analysis Dashboard

Displays species prediction, confidence estimation, anomaly analysis, spatial reasoning, and rescue guidance generation.

![Analysis Dashboard](docs/AnalysisResults.png)

---

## API Pipeline

Shows the API pipeline and backend workflow used to support the encounter analysis process.

![API Pipeline](docs/AIPipeline.png)

---

## Visual Anomaly Detection

Heatmap overlay highlighting anomalous image regions identified by the multi-scale anomaly detection pipeline.

![Anomaly Overlay](docs/anomaly_overlay.png)

---

## System Architecture

High-level architecture of the FaunaSense platform.

![System Architecture](docs/Architecture%20(1).png)

---

## System Workflow

End-to-end workflow from user encounter submission to decision-support output.

![System Workflow](docs/SystemWorkflow%20(2).png)

---

## User Activity Flow

User activity flow showing interaction between account features, encounter submission, and result interpretation.

![User Activity](docs/UserActivity.png)

---

## Model Evaluation

Confusion matrix produced during species classification evaluation.

![Confusion Matrix](docs/ConfusionMatrix.png)

---

## User Dashboard

User dashboard interface showing encounter activity and system interaction.

![Dashboard](docs/dashboard_fauna.png)

---

## User Profile Interface

Gamified user profile interface displaying XP progression and encounter activity.

![Profile](docs/profile_faunasense.png)

---

## Rescue Guidance Interface

Context-aware rescue recommendation workflow generated from encounter analysis.

![Rescue Guidance](docs/rescue_ui.png)

---

## Spatial Navigation and Rescue Routing

Google Maps navigation integration for rescue guidance and location routing.

![Navigation](docs/google_navigation.png)

---

## Spatial Reasoning Limitations

Example demonstrating limitations and uncertainty handling within the spatial reasoning pipeline.

![Spatial Limitation](docs/spatial_limitation.png)

---

## Dockerised Deployment

Containerised deployment architecture using Docker Compose.

![Docker Deployment](docs/Docker2.png)

---

## Deployment Workflow

Deployment evidence showing the system being prepared for hosted execution.

![Deployment](docs/Deployment.png)

---

## Azure Deployment

Deployment of the FaunaSense platform on a Linux-based Azure virtual machine during development.

![Azure Deployment](docs/Azure.png)

---

## CI/CD Deployment Workflow

GitHub Actions workflow used for automated testing and deployment.

![GitHub Actions](docs/github_cd.png)

---

## Automated Testing

Pytest validation results for anomaly detection and spatial reasoning services.

![Pytest](docs/pytest.png)

---

## Load Testing

Locust-based concurrent API load testing.

![Locust](docs/Locust.png)

---

## Monitoring Dashboard

Grafana monitoring dashboard used for observability and system metrics.

![Grafana](docs/Grafana.png)

---

## Error Monitoring

Sentry integration used for runtime exception tracking and debugging.

![Sentry](docs/Sentry.png)

---

# Security Considerations

Implemented protections include:

- bcrypt-hashed passwords with a password-strength policy
- TOTP multi-factor authentication (authenticator app)
- container isolation
- dependency vulnerability auditing
- API validation
- controlled service exposure through Nginx

---

# Limitations

Current limitations include:

- restricted species coverage
- dependence on curated training data
- sensitivity to image quality and lighting
- limited anomaly reference diversity
- rule-based rescue logic rather than learned reasoning
- dependence on external biodiversity and routing data sources

---

# Future Improvements

Planned future work includes:

- expanded species support
- real-time mobile deployment
- improved anomaly localisation
- active learning integration
- advanced explainable AI outputs
- larger-scale geographic modelling
- improved deployment hardening
- cloud-native scaling architecture

---

# Author

Jaser Alsubhi  
BSc (Hons) Computer Science (Software Engineering)  
Newcastle University

---

# Dissertation Context

This repository contains the implementation artefacts developed for the FaunaSense dissertation project.

The dissertation investigates how computer vision, anomaly detection, and spatial reasoning can be combined into an interpretable wildlife decision-support system capable of supporting real-world wildlife encounter analysis.

---

# License

Released under the MIT License. See [LICENSE](LICENSE).
