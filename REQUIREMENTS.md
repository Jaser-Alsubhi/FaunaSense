# FaunaSense — System Requirements Specification

## 1. Overview

FaunaSense is an AI-powered wildlife decision-support platform designed to assist users when encountering potentially injured, displaced, or unusual wildlife.

The system combines computer vision, visual anomaly detection, spatial reasoning, and contextual guidance into a unified analysis workflow capable of supporting wildlife encounter interpretation through an accessible web-based interface.

Users can upload wildlife images alongside encounter location data, allowing the platform to analyse species identity, evaluate unusual visual characteristics, assess geographic plausibility using biodiversity occurrence records, and generate contextual guidance with nearby rescue recommendations when appropriate.

FaunaSense is designed as a decision-support system rather than an automated rescue or medical diagnosis platform. Final interpretation and intervention decisions remain user-controlled.

---

# 2. Project Scope

## Included

- Wildlife image upload and analysis
- Species classification using deep learning
- Multi-scale visual anomaly detection
- Geographic plausibility analysis
- Spatial reasoning using GBIF occurrence records
- Interactive encounter visualisation
- Rescue recommendation workflow
- User authentication and account management
- Encounter history and profile tracking
- API-first backend architecture
- Monitoring and observability infrastructure
- Docker-based deployment workflows
- Automated testing and CI/CD validation

## Excluded

- Automated wildlife dispatch systems
- Veterinary diagnosis
- Real-time emergency response
- Fully autonomous intervention workflows
- Large-scale ecological forecasting

---

# 3. Stakeholders

## Public Users

Members of the public requiring guidance during wildlife encounters.

## Wildlife Rescue Organisations

Indirect beneficiaries receiving more informed encounter submissions and contextual reports.

## Researchers and Conservation Communities

Researchers interested in explainable AI systems, wildlife monitoring, and reproducible ecological decision-support technologies.

## Software Engineering and AI Communities

Developers and researchers evaluating integrated AI deployment workflows involving computer vision, geospatial reasoning, and operational monitoring.

---

# 4. System Objectives

FaunaSense aims to:

- improve interpretation of wildlife encounters
- reduce uninformed or harmful interventions
- support explainable wildlife analysis
- combine multiple independent decision signals
- provide confidence-aware outputs rather than absolute predictions
- demonstrate integration of AI, geospatial reasoning, and software engineering within a unified system

---

# 5. Functional Requirements

| ID | Function | Description | Priority |
|---|---|---|---|
| FR1 | Image Upload | Users must be able to upload wildlife encounter images through a web interface. | High |
| FR2 | Species Classification | The system must predict wildlife species using a trained deep learning model. | High |
| FR3 | Confidence Estimation | Classification confidence values must be provided alongside predictions. | High |
| FR4 | Visual Anomaly Detection | The platform must evaluate whether encounters appear visually unusual for the predicted species. | High |
| FR5 | Spatial Reasoning | The system must analyse geographic plausibility using biodiversity occurrence records. | High |
| FR6 | Decision Guidance | Contextual decision-support guidance must be generated from combined analysis outputs. | High |
| FR7 | Rescue Recommendation | Nearby rescue recommendations must be presented when elevated risk or uncertainty is detected. | High |
| FR8 | Interactive Mapping | Encounter locations must be visualised through an interactive map interface. | Medium |
| FR9 | User Authentication | Users must be able to register and authenticate securely. | Medium |
| FR10 | Encounter History | Users must be able to review previously submitted encounters. | Medium |
| FR11 | API Documentation | Backend endpoints must be documented automatically using OpenAPI/Swagger. | Medium |
| FR12 | Monitoring Integration | System monitoring metrics must be exposed for operational observability. | Medium |
| FR13 | Error Monitoring | Runtime exceptions and backend failures must be trackable through monitoring tools. | Medium |
| FR14 | Containerised Deployment | The application must support containerised deployment workflows. | Medium |
| FR15 | Automated Testing | Automated testing pipelines must validate critical services and workflows. | Medium |

---

# 6. Non-Functional Requirements

| ID | Requirement | Description | Priority |
|---|---|---|---|
| NFR1 | Accessibility | The platform must operate within a standard web browser without specialised software. | High |
| NFR2 | Performance | Analysis responses should be returned within a reasonable time under standard conditions. | High |
| NFR3 | Reliability | Outputs must remain confidence-aware and uncertainty-aware rather than deterministic. | High |
| NFR4 | Maintainability | The system architecture must remain modular and extensible. | High |
| NFR5 | Reproducibility | Public datasets and reproducible workflows should be used where possible. | Medium |
| NFR6 | Scalability | Containerised deployment should support future infrastructure expansion. | Medium |
| NFR7 | Security | Authentication and API workflows must follow secure handling practices. | High |
| NFR8 | Observability | Operational metrics and failures must be monitorable. | Medium |
| NFR9 | Explainability | System outputs should provide interpretable reasoning rather than opaque predictions. | High |
| NFR10 | Ethical Design | The platform must avoid automated intervention and preserve human decision-making. | High |

---

# 7. System Architecture

FaunaSense follows a modular service-oriented architecture composed of multiple interconnected components.

## Core Components

| Component | Responsibility |
|---|---|
| Frontend | User interaction and encounter submission |
| FastAPI Backend | API orchestration and decision workflow |
| Computer Vision Engine | Species classification and confidence estimation |
| Visual Anomaly Engine | Detection of unusual visual characteristics |
| Spatial Reasoning Engine | Geographic plausibility analysis |
| MySQL Database | Persistent storage of encounters and predictions |
| Nginx | Reverse proxy and request routing |
| Prometheus | Metrics collection |
| Grafana | Monitoring visualisation |
| GitHub Actions | Continuous integration and deployment |

---

# 8. Computer Vision Requirements

## Species Classification

The system must support wildlife species prediction using a deep learning classification model trained on curated wildlife datasets.

## Model Requirements

The classification pipeline should support:

- transfer learning
- confidence estimation
- probability calibration
- test-time augmentation
- reproducible evaluation workflows

## Dataset Requirements

The platform uses a curated subset of the iNaturalist dataset focused on UK-relevant wildlife species.

---

# 9. Visual Anomaly Detection Requirements

FaunaSense includes a custom multi-scale anomaly detection pipeline designed to identify encounters deviating from expected species appearance patterns.

The anomaly system must support:

- global feature embeddings
- fine-grained patch analysis
- coarse regional analysis
- confidence-aware anomaly scoring
- anomaly localisation overlays
- cross-species contrast evaluation

The anomaly score must contribute to the final decision-support workflow rather than operating as an independent classifier.

---

# 10. Spatial Reasoning Requirements

The spatial reasoning module evaluates encounter plausibility using GBIF biodiversity occurrence records.

## Required Spatial Operations

- nearest occurrence analysis
- Haversine distance calculations
- radius-based density estimation
- local occurrence frequency analysis
- geographic plausibility classification

## Spatial Outputs

The system should classify encounters as:

- Typical
- Unusual
- Spatially Uncertain

---

# 11. Rescue Recommendation Requirements

The rescue guidance workflow must be triggered only when elevated uncertainty or risk conditions are detected.

Triggers may include:

- low classification confidence
- elevated anomaly scores
- geographic inconsistency
- combined uncertainty thresholds

When triggered, the system should provide:

- contextual guidance
- nearby rescue organisations
- navigation assistance where available

---

# 12. Frontend Requirements

The frontend interface must support:

- wildlife image upload
- map-based encounter visualisation
- result interpretation dashboards
- rescue guidance display
- profile and encounter history pages

## Frontend Technologies

- HTML
- CSS
- Vanilla JavaScript
- Leaflet.js
- OpenStreetMap

---

# 13. API Requirements

The backend must expose RESTful endpoints through FastAPI.

## API Capabilities

- image upload endpoints
- authentication workflows
- encounter retrieval
- map data access
- monitoring endpoints

## Documentation

Interactive API documentation must be generated automatically through Swagger/OpenAPI.

---

# 14. Security Requirements

The platform must implement:

- hashed password storage
- JWT-based authentication
- request validation
- container isolation
- dependency vulnerability auditing
- controlled service exposure

Sensitive wildlife location data should avoid exposing ecologically vulnerable habitats where possible.

---

# 15. Monitoring and Observability Requirements

The platform must integrate operational monitoring tools capable of tracking:

- API availability
- request latency
- backend failures
- system resource usage
- container health

## Monitoring Stack

- Prometheus
- Grafana
- Sentry

---

# 16. Deployment Requirements

FaunaSense must support containerised deployment using Docker Compose.

## Deployment Infrastructure

| Technology | Purpose |
|---|---|
| Docker | Containerisation |
| Docker Compose | Multi-service orchestration |
| Azure VM | Cloud deployment |
| Nginx | Reverse proxy |
| GitHub Actions | CI/CD automation |

---

# 17. Testing Requirements

The system must support:

- unit testing
- integration testing
- API validation
- manual workflow testing
- load testing

Automated validation workflows should execute through GitHub Actions CI pipelines.

---

# 18. System Constraints

## Technical Constraints

- Wildlife datasets contain visual variability and domain shift.
- Classification predictions remain probabilistic.
- Public images may differ significantly from training distributions.
- Spatial reasoning accuracy depends on biodiversity dataset completeness.

## Ethical Constraints

- The platform must not provide veterinary diagnoses.
- Final intervention decisions remain user-controlled.
- Rescue workflows must remain advisory rather than autonomous.

## Infrastructure Constraints

- Large-scale cloud orchestration is outside current project scope.
- Real-time streaming analysis is not currently implemented.

---

# 19. Development Approach

FaunaSense was developed using an iterative software engineering workflow combining incremental prototyping, evaluation-driven refinement, and modular service-based architecture design.

The development process focused on:

- explainable AI integration
- modular backend architecture
- reproducible experimentation
- deployment-aware engineering
- operational monitoring
- maintainable service separation

---

# 20. Future Extensions

Potential future improvements include:

- expanded wildlife species support
- mobile deployment workflows
- active learning integration
- larger anomaly reference datasets
- enhanced explainable AI outputs
- advanced ecological modelling
- cloud-native orchestration
- asynchronous processing pipelines
- broader rescue organisation integration
