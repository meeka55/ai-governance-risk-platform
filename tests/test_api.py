def register_system(client):
    return client.post(
        "/systems",
        json={
            "name": "Loan Eligibility AI",
            "description": "Synthetic loan eligibility assessment system.",
            "owner": "AI Risk Team",
            "department": "Risk",
            "intended_use": "Support loan eligibility decisions.",
            "model_type": "Random Forest",
            "data_sensitivity": "Confidential",
            "deployment_status": "Development",
        },
    )


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_register_and_retrieve_system(client):
    response = register_system(client)

    assert response.status_code == 201
    assert response.json()["name"] == "Loan Eligibility AI"

    system_id = response.json()["id"]

    detail = client.get(f"/systems/{system_id}")
    assert detail.status_code == 200
    assert detail.json()["owner"] == "AI Risk Team"


def test_duplicate_system_registration_rejected(client):
    first = register_system(client)
    second = register_system(client)

    assert first.status_code == 201
    assert second.status_code == 409


def test_list_systems(client):
    register_system(client)

    response = client.get("/systems")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_risk_assessment_workflow(client):
    system = register_system(client).json()

    response = client.post(
        f"/systems/{system['id']}/risk-assessments",
        json={
            "impact_score": 9,
            "likelihood_score": 9,
            "rationale": "Potential impact on lending decisions.",
        },
    )

    assert response.status_code == 201
    assert response.json()["risk_score"] == 81
    assert response.json()["risk_level"] == "High"

    history = client.get(
        f"/systems/{system['id']}/risk-assessments"
    )
    assert history.status_code == 200
    assert len(history.json()) == 1


def test_invalid_risk_score_rejected(client):
    system = register_system(client).json()

    response = client.post(
        f"/systems/{system['id']}/risk-assessments",
        json={
            "impact_score": 11,
            "likelihood_score": 5,
        },
    )

    assert response.status_code == 422


def test_model_card_create_and_update(client):
    system = register_system(client).json()
    endpoint = f"/systems/{system['id']}/model-card"

    first = client.post(
        endpoint,
        json={
            "model_name": "Loan Risk Classifier",
            "model_version": "1.0",
            "training_data": "Synthetic lending dataset",
            "evaluation_metrics": {"accuracy": 0.91},
            "limitations": "Synthetic data only.",
            "ethical_considerations": "Requires bias monitoring.",
        },
    )

    assert first.status_code == 201
    assert first.json()["model_version"] == "1.0"

    second = client.post(
        endpoint,
        json={
            "model_name": "Loan Risk Classifier",
            "model_version": "1.1",
            "training_data": "Updated synthetic lending dataset",
            "evaluation_metrics": {"accuracy": 0.94},
            "limitations": "Synthetic data only.",
            "ethical_considerations": "Requires bias monitoring.",
        },
    )

    assert second.status_code == 201
    assert second.json()["model_version"] == "1.1"

    retrieved = client.get(endpoint)
    assert retrieved.status_code == 200
    assert retrieved.json()["evaluation_metrics"]["accuracy"] == 0.94


def test_governance_review_workflow(client):
    system = register_system(client).json()

    response = client.post(
        f"/systems/{system['id']}/reviews",
        json={
            "reviewer": "Governance Officer",
            "decision": "approved",
            "comments": "Reviewed for the demonstration.",
        },
    )

    assert response.status_code == 201
    assert response.json()["decision"] == "approved"

    history = client.get(f"/systems/{system['id']}/reviews")
    assert history.status_code == 200
    assert len(history.json()) == 1


def test_invalid_review_decision_rejected(client):
    system = register_system(client).json()

    response = client.post(
        f"/systems/{system['id']}/reviews",
        json={
            "reviewer": "Governance Officer",
            "decision": "unknown",
            "comments": "",
        },
    )

    assert response.status_code == 422


def test_missing_system_returns_404(client):
    response = client.get("/systems/999")
    assert response.status_code == 404


def test_audit_events_recorded(client):
    system = register_system(client).json()

    client.post(
        f"/systems/{system['id']}/risk-assessments",
        json={
            "impact_score": 8,
            "likelihood_score": 8,
            "rationale": "Synthetic test assessment.",
        },
    )

    response = client.get("/audit-logs")

    assert response.status_code == 200

    actions = [event["action"] for event in response.json()]
    assert "system_registered" in actions
    assert "risk_assessed" in actions


def test_audit_limit_validation(client):
    response = client.get("/audit-logs?limit=0")
    assert response.status_code == 400


def test_drift_monitoring_creates_snapshot(client):
    system = register_system(client).json()
    endpoint = f"/systems/{system['id']}/monitoring/drift"

    response = client.post(
        endpoint,
        json={
            "reference_data": {
                "income": [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
            },
            "current_data": {
                "income": [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
            },
        },
    )

    assert response.status_code == 201
    assert response.json()["ai_system_id"] == system["id"]
    assert response.json()["overall_status"] == "Low"
    assert response.json()["results"]["features_monitored"] == 1


def test_drift_monitoring_detects_high_drift(client):
    system = register_system(client).json()

    response = client.post(
        f"/systems/{system['id']}/monitoring/drift",
        json={
            "reference_data": {
                "income": [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
            },
            "current_data": {
                "income": [1000, 1100, 1200, 1300, 1400,
                           1500, 1600, 1700, 1800, 1900]
            },
        },
    )

    assert response.status_code == 201
    assert response.json()["overall_status"] == "High"


def test_monitoring_history_returns_snapshots(client):
    system = register_system(client).json()
    endpoint = f"/systems/{system['id']}/monitoring/drift"

    payload = {
        "reference_data": {"income": [10, 20, 30, 40, 50]},
        "current_data": {"income": [10, 20, 30, 40, 50]},
    }

    first = client.post(endpoint, json=payload)
    second = client.post(endpoint, json=payload)

    assert first.status_code == 201
    assert second.status_code == 201

    history = client.get(
        f"/systems/{system['id']}/monitoring/history"
    )

    assert history.status_code == 200
    assert len(history.json()) == 2


def test_drift_monitoring_records_audit_event(client):
    system = register_system(client).json()

    response = client.post(
        f"/systems/{system['id']}/monitoring/drift",
        json={
            "reference_data": {"income": [10, 20, 30, 40, 50]},
            "current_data": {"income": [10, 20, 30, 40, 50]},
        },
    )

    assert response.status_code == 201

    audit = client.get("/audit-logs")
    assert audit.status_code == 200

    events = audit.json()
    assert any(
        event["action"] == "drift_monitoring_completed"
        for event in events
    )


def test_drift_monitoring_rejects_mismatched_features(client):
    system = register_system(client).json()

    response = client.post(
        f"/systems/{system['id']}/monitoring/drift",
        json={
            "reference_data": {"income": [10, 20, 30]},
            "current_data": {"credit_score": [600, 650, 700]},
        },
    )

    assert response.status_code == 422


def test_monitoring_history_for_missing_system_returns_404(client):
    response = client.get("/systems/999/monitoring/history")
    assert response.status_code == 404
