# AI Governance & Risk Management Platform

A practical AI governance platform for maintaining AI system inventories, evaluating risk, documenting model transparency, reviewing governance decisions, monitoring distribution drift, and maintaining audit visibility.

Built with Python, FastAPI, SQLAlchemy, SQLite, Streamlit, NumPy, and scikit-learn.

## Overview

Organizations deploying AI systems need structured processes to understand system ownership, intended use, potential risks, model limitations, fairness indicators, and operational changes.

This platform provides a centralized dashboard and REST API for managing these governance activities.

It combines:
- AI system inventory and lifecycle information
- Impact and likelihood-based risk assessment
- Responsible AI evaluation utilities
- Model cards and transparency documentation
- Human governance reviews
- Statistical drift monitoring
- Application-level audit logging

All demonstration records are synthetic.

## Key Features

| Module | Capabilities |
|---|---|
| AI Inventory | Register AI systems, owners, departments, intended use, model type, data sensitivity, and deployment status. |
| Risk Assessment | Calculate risk scores, classify risk levels, and generate recommended actions. |
| Model Cards | Document model versions, training data, evaluation metrics, limitations, and ethical considerations. |
| Responsible AI | Calculate classification metrics, demographic parity indicators, and permutation feature importance. |
| Governance Reviews | Record reviewer decisions and comments. |
| Drift Monitoring | Compare reference and current feature distributions using Population Stability Index (PSI). |
| Audit Trail | Record governance and monitoring events. |

## Dashboard

The Streamlit dashboard contains seven sections:

1. Overview
2. AI Inventory
3. Risk Assessment
4. Model Cards
5. Governance Reviews
6. Drift Monitoring
7. Audit Trail

### Dashboard Screenshots

The following screenshots demonstrate the platform interface using synthetic demonstration data.

#### Governance Dashboard Overview

Centralized visibility into registered AI systems, risk exposure, pending governance reviews, and monitoring alerts.

![AI Governance Dashboard Overview](docs/images/dashboard-overview.png)

#### Governance Reviews

Track governance review records, reviewer decisions, and review status.

![Governance Reviews](docs/images/governance-reviews.png)

#### Audit Trail

Review recorded governance activities and monitoring events for traceability.

![AI Governance Audit Trail](docs/images/audit-trail.png)

## Architecture

The application follows a layered architecture:

- **Presentation:** Streamlit dashboard.
- **API:** FastAPI REST endpoints.
- **Validation:** Pydantic schemas.
- **Business logic:** Risk assessment, responsible AI evaluation, and drift monitoring.
- **Persistence:** SQLAlchemy ORM with SQLite.
- **Audit:** Application-level governance event logging.

### Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| API | FastAPI |
| Dashboard | Streamlit |
| Validation | Pydantic |
| ORM | SQLAlchemy |
| Database | SQLite |
| Numerical processing | NumPy |
| Data analysis | Pandas |
| ML utilities | scikit-learn |
| Testing | Pytest |

## Governance Methodology

### 1. Risk Assessment

The risk engine evaluates impact and likelihood on a scale of 1–10.

Risk score = Impact × Likelihood

| Score | Risk Level |
|---|---|
| 1–39 | Low |
| 40–69 | Medium |
| 70–100 | High |

Each classification includes suggested governance actions. These are illustrative, project-defined thresholds rather than an official regulatory scoring formula.

### 2. Responsible AI Evaluation

The responsible AI module provides:

**Classification metrics**
- Accuracy
- Precision
- Recall
- F1 score

**Demographic parity screening**
- Selection rates across protected groups
- Demographic parity difference
- Illustrative disparity threshold of 0.10

**Explainability**
- Permutation feature importance
- Mean importance and standard deviation
- Feature-level predictive reliance indicators

These measurements are evaluation aids. They do not independently establish that a model is fair, unbiased, or suitable for deployment.

### 3. Model Cards

Model cards provide structured documentation covering model name, version, training data, evaluation metrics, limitations, and ethical considerations.

### 4. Drift Monitoring

The monitoring module calculates Population Stability Index (PSI) to compare reference and current numerical feature distributions.

| PSI | Classification |
|---|---|
| Below 0.10 | Low |
| 0.10 to below 0.25 | Moderate |
| 0.25 or above | High |

PSI indicates distribution changes. It does not independently measure model accuracy, fairness, causality, or business impact.

### 5. Audit Logging

Governance-related operations generate application-level audit events containing entity information, action, actor where available, event details, and timestamps.

The current implementation provides application-level traceability. It is not a tamper-proof or immutable audit infrastructure.

## API Reference

Interactive API documentation is available through FastAPI at `/docs`.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Health check |
| POST | `/systems` | Register an AI system |
| GET | `/systems` | List registered systems |
| GET | `/systems/{system_id}` | Retrieve an AI system |
| POST | `/systems/{system_id}/risk-assessments` | Create a risk assessment |
| GET | `/systems/{system_id}/risk-assessments` | Retrieve risk assessment history |
| POST | `/systems/{system_id}/model-card` | Create or update a model card |
| GET | `/systems/{system_id}/model-card` | Retrieve a model card |
| POST | `/systems/{system_id}/reviews` | Record a governance review |
| GET | `/systems/{system_id}/reviews` | Retrieve governance reviews |
| GET | `/audit-logs` | Retrieve audit events |
| POST | `/systems/{system_id}/monitoring/drift` | Run feature drift monitoring |
| GET | `/systems/{system_id}/monitoring/history` | Retrieve monitoring history |

The audit endpoint accepts a `limit` query parameter between 1 and 500.


## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Git
- pip

### 1. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Load demonstration data

```bash
python -m scripts.seed_demo
```

All seeded records are synthetic and intended for demonstration purposes only.

### 4. Start the FastAPI backend

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`.
Interactive API documentation: `http://localhost:8000/docs`.

### 5. Start the Streamlit dashboard

Open a separate terminal with the virtual environment activated and run:

```bash
streamlit run dashboard/app.py --server.address 0.0.0.0 --server.port 8501
```

The dashboard will be available at `http://localhost:8501`.

## Running Tests

Run the automated test suite from the project root:

```bash
python -m pytest -q
```

The tests cover API endpoints, risk scoring, responsible AI evaluation utilities, and drift monitoring.

## Security, Limitations and Compliance Scope

- The platform uses SQLite for local development and demonstration purposes.
- Authentication and role-based access control (RBAC) are not currently implemented.
- Risk scoring thresholds are illustrative project-defined values, not official regulatory scoring rules.
- Demographic parity is one fairness indicator and does not establish that a model is universally fair.
- Permutation importance indicates predictive feature reliance; it does not establish causality.
- Population Stability Index (PSI) identifies distribution changes but does not independently establish model performance degradation.
- Audit events provide application-level traceability and are not stored in an immutable, tamper-proof audit system.
- Demonstration records are synthetic and must not be treated as real customer or production data.

The platform incorporates selected concepts from the NIST AI Risk Management Framework (AI RMF) as an engineering reference. It is not a NIST-certified product and does not claim regulatory compliance or certification.

## Future Enhancements

- Authentication, authorization, and role-based access control.
- Expanded fairness evaluation with subgroup analysis and additional fairness metrics.
- Model performance monitoring and configurable drift alerting.
- Exportable governance and risk assessment reports.
- Stronger audit-log integrity and tamper-evidence mechanisms.
- Integration with SIEM platforms and enterprise monitoring systems.
- Configurable governance controls mapped to additional AI risk management frameworks.
- Containerized deployment and CI/CD automation.

## Intended Use

This project is an engineering portfolio implementation intended for learning, demonstration, and evaluation of AI governance workflows. It is not intended to replace formal risk assessments, legal advice, independent audits, or production governance controls.
