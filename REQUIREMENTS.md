# WildKind — System Requirements

## 1. Overview

WildKind is a computer vision–based web platform designed to support members of the public when encountering wildlife.  
The system allows users to upload an image of an animal, analyse it using machine learning models, and receive decision-support guidance based on species identification, visual health indicators, and geographic context.

The platform does not provide medical diagnoses or automated rescue decisions.  
Instead, it aims to reduce misinterpretation of wildlife encounters by combining visual analysis with ecological data sources.

---

## 2. Project Scope

### Included
- Image upload and analysis
- Species identification using computer vision
- Visual health flagging indicators
- Geographic context using biodiversity datasets
- Interactive map visualisation
- Rescue organisation guidance

### Excluded
- Automated emergency workflows
- Real-time dispatch to rescue organisations
- Medical diagnosis or veterinary decision-making

---

## 3. Stakeholders

### Public Users
Members of the public encountering wildlife who require simple decision-support guidance.

### Wildlife Rescue Organisations
Indirect beneficiaries receiving more informed reports from users.

### Researchers and Conservation Community
Interested in reproducible wildlife decision-support technologies.

---

## 4. Functional Requirements

| ID | Function | Description | Priority |
|----|----------|-------------|----------|
| FR1 | Image Upload | Users must be able to upload an image of wildlife through a web interface. | High |
| FR2 | Species Identification | The system analyses images using a trained computer vision model to estimate species identity. | High |
| FR3 | Health Flagging | The platform highlights potential visual indicators suggesting an animal may appear unhealthy or injured. | High |
| FR4 | Decision Guidance | The system provides contextual guidance explaining recommended actions. | High |
| FR5 | Report Submission | Users may optionally submit wildlife reports including geographic location. | Medium |
| FR6 | Map Visualisation | Submitted encounters are displayed on an interactive map interface. | Medium |
| FR7 | Species Information | Educational species information is displayed when available. | Low |

---

## 5. Non-Functional Requirements

| ID | Requirement | Description | Priority |
|----|-------------|-------------|----------|
| NFR1 | Accessibility | The platform must operate in a standard web browser without specialised software. | High |
| NFR2 | Performance | Image analysis responses should be returned within a few seconds under normal conditions. | High |
| NFR3 | Reliability | The system must provide confidence-aware outputs rather than absolute predictions. | High |
| NFR4 | Reproducibility | Public datasets such as iNaturalist and GBIF should be used where possible. | Medium |
| NFR5 | Maintainability | The architecture must remain modular to allow model updates. | Medium |
| NFR6 | Ethical Design | The system must prioritise decision support and avoid automated intervention. | High |

---

## 6. Tools, Models, and Data Sources

### Computer Vision
- Species classification model trained using iNaturalist data
- Visual health indicator logic
- Confidence calibration methods

### Geographic Context
- GBIF biodiversity distribution records
- ArcGIS or Leaflet mapping integration

### Backend
- Python FastAPI web API
- MySQL database for report storage

### Deployment
- Docker containerisation

These tools were selected because they support reproducibility, open datasets, and integration with geographic information systems.

---

## 7. System Constraints

### Technical Constraints
- Wildlife datasets contain domain shift and visual variability.
- Computer vision predictions are probabilistic and may be uncertain.
- Public images may differ significantly from training data.

### Ethical Constraints
- The system must not provide definitive diagnoses.
- Rescue workflows must remain user-initiated.

### Legal and Data Constraints
- Only publicly available biodiversity datasets are used.
- Location data must avoid exposing sensitive wildlife habitats.

---

## 8. Development Approach

WildKind follows an iterative development process guided by a project Gantt plan.

Key principles:
- Human-in-the-loop design
- Transparency of AI predictions
- Modular system architecture

The project evolves through stages:
1. Requirement analysis
2. System design and diagrams
3. Prototype implementation
4. Evaluation with participants

---

## 9. Future Extensions

Potential extensions include:
- improved model calibration
- asynchronous processing pipelines
- enhanced ecological context integration
- expanded rescue organisation databases
