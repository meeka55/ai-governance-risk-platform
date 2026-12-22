import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="AI Governance & Risk Platform",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------
# API CLIENT
# ---------------------------------------------------------

def api_request(method, path, payload=None):
    base_url = st.session_state.get(
        "api_url",
        os.getenv("API_URL", "http://localhost:8000"),
    ).rstrip("/")

    url = f"{base_url}{path}"
    data = None

    headers = {"Accept": "application/json"}

    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = Request(
        url,
        data=data,
        headers=headers,
        method=method.upper(),
    )

    try:
        with urlopen(request, timeout=15) as response:
            body = response.read().decode("utf-8")
            return json.loads(body) if body else None

    except HTTPError as exc:
        try:
            body = exc.read().decode("utf-8")
            detail = json.loads(body).get("detail", body)
        except Exception:
            detail = str(exc)

        st.error(f"API error ({exc.code}): {detail}")
        return None

    except (URLError, TimeoutError, OSError) as exc:
        st.error(
            f"Cannot connect to the API at {base_url}. "
            f"Check that FastAPI is running and the URL is correct. "
            f"Details: {exc}"
        )
        return None

    except json.JSONDecodeError:
        st.error("The API returned an invalid JSON response.")
        return None


def get_data(path):
    result = api_request("GET", path)
    return result if result is not None else []


def post_data(path, payload):
    return api_request("POST", path, payload)


def system_label(system):
    return f"{system['name']} (ID: {system['id']})"


def select_system(systems, key):
    if not systems:
        st.info("Register an AI system first to use this section.")
        return None

    return st.selectbox(
        "Select AI system",
        systems,
        format_func=system_label,
        key=key,
    )


def show_table(records, empty_message="No records found.", column_config=None):
    if not records:
        st.info(empty_message)
        return

    st.dataframe(
        pd.DataFrame(records),
        use_container_width=True,
        hide_index=True,
        column_config=column_config,
    )


def parse_json_input(value, field_name):
    try:
        result = json.loads(value)
        if not isinstance(result, dict):
            raise ValueError("Expected a JSON object.")
        return result
    except (json.JSONDecodeError, ValueError) as exc:
        st.error(f"Invalid {field_name}: {exc}")
        return None


def refresh_notice():
    st.success("Operation completed successfully.")
    st.rerun()


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------

st.sidebar.title("🛡️ AI Governance")
st.sidebar.caption("Risk Management & Responsible AI Oversight")

if "api_url" not in st.session_state:
    st.session_state.api_url = os.getenv(
        "API_URL",
        "http://localhost:8000",
    )

st.sidebar.subheader("Backend connection")

st.sidebar.text_input(
    "FastAPI base URL",
    key="api_url",
    help="Use the forwarded Codespaces API URL when accessing remotely.",
)

if st.sidebar.button("Check API connection", use_container_width=True):
    health = api_request("GET", "/health")
    if health and health.get("status") == "healthy":
        st.sidebar.success("API connected.")
    elif health is not None:
        st.sidebar.warning("API responded, but health status is unexpected.")

st.sidebar.divider()

pages = [
    "Overview",
    "AI Inventory",
    "Risk Assessment",
    "Model Cards",
    "Governance Reviews",
    "Drift Monitoring",
    "Audit Trail",
]

page = st.sidebar.radio("Navigation", pages)

st.sidebar.divider()
st.sidebar.caption("AI Governance & Risk Management Platform")
st.sidebar.caption("Version 1.0.0")


# ---------------------------------------------------------
# SHARED DATA
# ---------------------------------------------------------

systems = get_data("/systems")

if not isinstance(systems, list):
    systems = []


# ---------------------------------------------------------
# OVERVIEW
# ---------------------------------------------------------

if page == "Overview":
    st.title("AI Governance Dashboard")
    st.write(
        "Centralized visibility into AI system inventory, risk exposure, "
        "governance decisions, monitoring and audit activity."
    )

    health = api_request("GET", "/health")

    if health and health.get("status") == "healthy":
        st.success("Backend API is healthy.")
    else:
        st.warning("Backend health could not be confirmed.")

    total_systems = len(systems)
    system_names = {item["id"]: item["name"] for item in systems}

    all_risks = []
    all_reviews = []
    all_snapshots = []

    for system in systems:
        system_id = system["id"]
        risks = get_data(f"/systems/{system_id}/risk-assessments")
        reviews = get_data(f"/systems/{system_id}/reviews")
        snapshots = get_data(f"/systems/{system_id}/monitoring/history")

        if isinstance(risks, list):
            all_risks.extend(risks)
        if isinstance(reviews, list):
            all_reviews.extend(reviews)
        if isinstance(snapshots, list):
            all_snapshots.extend(snapshots)

    high_risks = sum(1 for item in all_risks if item.get("risk_level") == "High")
    pending_reviews = sum(1 for item in all_reviews if item.get("decision") == "pending")
    high_drift = sum(1 for item in all_snapshots if item.get("overall_status") == "High")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Registered AI Systems", total_systems)
    col2.metric("High-Risk Assessments", high_risks)
    col3.metric("Pending Reviews", pending_reviews)
    col4.metric("High Drift Alerts", high_drift)

    st.divider()
    left, right = st.columns(2)

    with left:
        st.subheader("AI System Inventory")
        show_table(
            [
                {
                    "ID": item["id"],
                    "System": item["name"],
                    "Owner": item["owner"],
                    "Department": item["department"],
                    "Deployment Status": item["deployment_status"].replace("_", " ").title(),
                }
                for item in systems
            ],
            "No AI systems registered yet.",
            column_config={
                "System": st.column_config.TextColumn(width="large"),
                "Owner": st.column_config.TextColumn(width="medium"),
                "Department": st.column_config.TextColumn(width="medium"),
                "Deployment Status": st.column_config.TextColumn(width="medium"),
            },
        )

    with right:
        st.subheader("Latest Risk Assessments")
        latest_risks = sorted(
            all_risks,
            key=lambda item: item.get("created_at", ""),
            reverse=True,
        )[:10]

        show_table(
            [
                {
                    "AI System": system_names.get(item["ai_system_id"], f"System {item['ai_system_id']}"),
                    "Risk Score": item["risk_score"],
                    "Risk Level": item["risk_level"],
                    "Created": item["created_at"],
                }
                for item in latest_risks
            ],
            "No risk assessments recorded yet.",
            column_config={
                "AI System": st.column_config.TextColumn(width="large"),
            },
        )

    st.subheader("Latest Monitoring Snapshots")
    latest_snapshots = sorted(
        all_snapshots,
        key=lambda item: item.get("created_at", ""),
        reverse=True,
    )[:10]

    show_table(
        [
            {
                "AI System": system_names.get(item["ai_system_id"], f"System {item['ai_system_id']}"),
                "Status": item["overall_status"],
                "Snapshot ID": item["id"],
                "Created": item["created_at"],
            }
            for item in latest_snapshots
        ],
        "No monitoring snapshots available.",
        column_config={
            "AI System": st.column_config.TextColumn(width="large"),
        },
    )


elif page == "AI Inventory":
    st.title("AI System Inventory")
    st.write("Register and inspect AI systems under governance oversight.")

    with st.expander("Register a new AI system", expanded=True):
        with st.form("register_system_form"):
            name = st.text_input("System name")
            owner = st.text_input("System owner")
            department = st.text_input("Department")

            description = st.text_area("Description")
            intended_use = st.text_area("Intended use")

            model_type = st.selectbox(
                "Model type",
                [
                    "Random Forest",
                    "Logistic Regression",
                    "Neural Network",
                    "Large Language Model",
                    "Computer Vision",
                    "Other",
                ],
            )

            data_sensitivity = st.selectbox(
                "Data sensitivity",
                ["Public", "Internal", "Confidential", "Restricted"],
            )

            deployment_status = st.selectbox(
                "Deployment status",
                ["Development", "Testing", "Production", "Retired"],
            )

            submitted = st.form_submit_button(
                "Register AI System",
                use_container_width=True,
            )

            if submitted:
                if not name.strip() or not owner.strip():
                    st.error("System name and owner are required.")
                else:
                    result = post_data(
                        "/systems",
                        {
                            "name": name,
                            "owner": owner,
                            "department": department,
                            "description": description,
                            "intended_use": intended_use,
                            "model_type": model_type,
                            "data_sensitivity": data_sensitivity,
                            "deployment_status": deployment_status,
                        },
                    )

                    if result:
                        refresh_notice()

    st.divider()
    st.subheader("Registered Systems")
    show_table(systems, "No systems registered.")

    selected = select_system(systems, "inventory_system")

    if selected:
        details = get_data(f"/systems/{selected['id']}")

        if isinstance(details, dict) and details:
            st.subheader("System Details")
            st.json(details)


# ---------------------------------------------------------
# RISK ASSESSMENT
# ---------------------------------------------------------

elif page == "Risk Assessment":
    st.title("AI Risk Assessment")
    st.write(
        "Evaluate potential AI system risks using impact and likelihood "
        "scores on a scale of 1–10."
    )

    selected = select_system(systems, "risk_system")

    if selected:
        system_id = selected["id"]

        with st.form("risk_assessment_form"):
            impact = st.slider(
                "Impact score",
                min_value=1,
                max_value=10,
                value=5,
            )

            likelihood = st.slider(
                "Likelihood score",
                min_value=1,
                max_value=10,
                value=5,
            )

            rationale = st.text_area("Risk rationale")

            submitted = st.form_submit_button(
                "Submit Risk Assessment",
                use_container_width=True,
            )

            if submitted:
                result = post_data(
                    f"/systems/{system_id}/risk-assessments",
                    {
                        "impact_score": impact,
                        "likelihood_score": likelihood,
                        "rationale": rationale,
                    },
                )

                if result:
                    st.success(
                        f"Risk assessment recorded: "
                        f"{result['risk_level']} "
                        f"(score {result['risk_score']})."
                    )
                    st.json(result)

        st.divider()
        st.subheader("Assessment History")

        history = get_data(
            f"/systems/{system_id}/risk-assessments"
        )
        show_table(history, "No risk assessments for this system.")


# ---------------------------------------------------------
# MODEL CARDS
# ---------------------------------------------------------

elif page == "Model Cards":
    st.title("Model Cards")
    st.write(
        "Document model characteristics, evaluation results, limitations "
        "and ethical considerations."
    )

    selected = select_system(systems, "model_card_system")

    if selected:
        system_id = selected["id"]
        existing = get_data(f"/systems/{system_id}/model-card")

        if isinstance(existing, dict) and existing:
            st.info(
                f"Existing model card: {existing.get('model_name')} "
                f"version {existing.get('model_version')}. "
                "Submitting the form will update it."
            )
            default_name = existing.get("model_name", "")
            default_version = existing.get("model_version", "1.0")
            default_training = existing.get("training_data", "")
            default_metrics = json.dumps(
                existing.get("evaluation_metrics", {}),
                indent=2,
            )
            default_limitations = existing.get("limitations", "")
            default_ethics = existing.get("ethical_considerations", "")
        else:
            default_name = ""
            default_version = "1.0"
            default_training = ""
            default_metrics = "{}"
            default_limitations = ""
            default_ethics = ""

        with st.form("model_card_form"):
            model_name = st.text_input(
                "Model name",
                value=default_name,
            )
            model_version = st.text_input(
                "Model version",
                value=default_version,
            )
            training_data = st.text_area(
                "Training data",
                value=default_training,
            )
            metrics_text = st.text_area(
                "Evaluation metrics (JSON)",
                value=default_metrics,
            )
            limitations = st.text_area(
                "Limitations",
                value=default_limitations,
            )
            ethical_considerations = st.text_area(
                "Ethical considerations",
                value=default_ethics,
            )

            submitted = st.form_submit_button(
                "Save Model Card",
                use_container_width=True,
            )

            if submitted:
                metrics = parse_json_input(
                    metrics_text,
                    "evaluation metrics",
                )

                if metrics is not None:
                    result = post_data(
                        f"/systems/{system_id}/model-card",
                        {
                            "model_name": model_name,
                            "model_version": model_version,
                            "training_data": training_data,
                            "evaluation_metrics": metrics,
                            "limitations": limitations,
                            "ethical_considerations": ethical_considerations,
                        },
                    )

                    if result:
                        refresh_notice()

        if isinstance(existing, dict) and existing:
            st.subheader("Current Model Card")
            st.json(existing)


# ---------------------------------------------------------
# GOVERNANCE REVIEWS
# ---------------------------------------------------------

elif page == "Governance Reviews":
    st.title("Governance Reviews")
    st.write("Record governance review decisions for registered AI systems.")

    selected = select_system(systems, "review_system")

    if selected:
        system_id = selected["id"]

        with st.form("governance_review_form"):
            reviewer = st.text_input("Reviewer")
            decision = st.selectbox(
                "Decision",
                ["pending", "approved", "rejected"],
            )
            comments = st.text_area("Review comments")

            submitted = st.form_submit_button(
                "Record Governance Review",
                use_container_width=True,
            )

            if submitted:
                if not reviewer.strip():
                    st.error("Reviewer name is required.")
                else:
                    result = post_data(
                        f"/systems/{system_id}/reviews",
                        {
                            "reviewer": reviewer,
                            "decision": decision,
                            "comments": comments,
                        },
                    )

                    if result:
                        refresh_notice()

        st.divider()
        st.subheader("Review History")

        reviews = get_data(
            f"/systems/{system_id}/reviews"
        )
        show_table(reviews, "No governance reviews recorded.")


# ---------------------------------------------------------
# DRIFT MONITORING
# ---------------------------------------------------------

elif page == "Drift Monitoring":
    st.title("Model Input Drift Monitoring")
    st.write(
        "Compare reference and current numerical feature distributions "
        "using Population Stability Index (PSI)."
    )

    st.info(
        "Illustrative PSI interpretation: Low < 0.10, "
        "Moderate 0.10–0.25, High ≥ 0.25. "
        "PSI is not a model-performance or fairness measurement."
    )

    selected = select_system(systems, "drift_system")

    if selected:
        system_id = selected["id"]

        default_reference = {
            "income": [10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
            "credit_score": [500, 520, 540, 560, 580, 600, 620, 640, 660, 680],
        }

        default_current = {
            "income": [12, 22, 32, 42, 52, 62, 72, 82, 92, 102],
            "credit_score": [505, 525, 545, 565, 585, 605, 625, 645, 665, 685],
        }

        with st.form("drift_monitor_form"):
            st.caption(
                "Enter reference and current feature values as JSON objects. "
                "Feature names must match."
            )

            reference_text = st.text_area(
                "Reference data (JSON)",
                value=json.dumps(default_reference, indent=2),
                height=180,
            )

            current_text = st.text_area(
                "Current data (JSON)",
                value=json.dumps(default_current, indent=2),
                height=180,
            )

            bins = st.slider(
                "Number of bins",
                min_value=2,
                max_value=50,
                value=10,
            )

            submitted = st.form_submit_button(
                "Run Drift Monitoring",
                use_container_width=True,
            )

            if submitted:
                reference = parse_json_input(
                    reference_text,
                    "reference data",
                )
                current = parse_json_input(
                    current_text,
                    "current data",
                )

                if reference is not None and current is not None:
                    result = post_data(
                        f"/systems/{system_id}/monitoring/drift",
                        {
                            "reference_data": reference,
                            "current_data": current,
                            "bins": bins,
                        },
                    )

                    if result:
                        st.success(
                            f"Monitoring completed. "
                            f"Overall status: {result['overall_status']}."
                        )
                        st.json(result)

        st.divider()
        st.subheader("Monitoring History")

        history = get_data(
            f"/systems/{system_id}/monitoring/history"
        )

        show_table(
            [
                {
                    "Snapshot ID": item["id"],
                    "Status": item["overall_status"],
                    "Created": item["created_at"],
                }
                for item in history
            ],
            "No monitoring history available.",
        )

        if history:
            selected_snapshot = st.selectbox(
                "Inspect snapshot",
                history,
                format_func=lambda item: (
                    f"Snapshot #{item['id']} — "
                    f"{item['overall_status']} — {item['created_at']}"
                ),
            )

            st.json(selected_snapshot["results"])


# ---------------------------------------------------------
# AUDIT TRAIL
# ---------------------------------------------------------

elif page == "Audit Trail":
    st.title("Governance Audit Trail")
    st.write(
        "Review application-level records of system registration, "
        "risk assessments, model-card changes, governance reviews "
        "and monitoring operations."
    )

    limit = st.slider(
        "Maximum records",
        min_value=1,
        max_value=500,
        value=100,
    )

    logs = get_data(f"/audit-logs?limit={limit}")

    if logs:
        st.metric("Audit Events Retrieved", len(logs))

        show_table(
            [
                {
                    "ID": item["id"],
                    "Entity": item["entity_type"],
                    "Entity ID": item["entity_id"],
                    "Action": item["action"],
                    "Actor": item["actor"],
                    "Created": item["created_at"],
                }
                for item in logs
            ]
        )

        with st.expander("Inspect audit event details"):
            selected_log = st.selectbox(
                "Select event",
                logs,
                format_func=lambda item: (
                    f"#{item['id']} — {item['action']} "
                    f"({item['created_at']})"
                ),
            )
            st.json(selected_log)

    else:
        st.info("No audit events available.")
