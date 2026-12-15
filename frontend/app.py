
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import streamlit as st
import yaml


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="NMS | Network Management Console",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# PROJECT PATHS AND IMPORTS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from automation.audit_logger import AuditLogger
from automation.config_generator import generate_interface_config
from automation.drift_detector import build_expected_configuration
from automation.policy_engine import detect_conflicts
from automation.validator import validate_intent
from intent.intent_parser import load_intent


# --------------------------------------------------
# CUSTOM UI THEME
# --------------------------------------------------

st.markdown("""
<style>

:root {
    --bg: #f2f6fc;
    --panel: #ffffff;
    --panel2: #e8f0fa;
    --line: #dce5f0;
    --text: #172b4d;
    --muted: #64748b;
    --accent: #0f9d8a;
    --accent2: #2563eb;
    --danger: #dc3545;
    --warning: #d69e20;
}

/* Main background */

.stApp {
    background: #f2f6fc;
    color: #172b4d;
}

[data-testid="stHeader"] {
    background: rgba(242,246,252,0.95);
}

/* Main content */

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background: #e7eff9;
    border-right: 1px solid #d3dfed;
}

[data-testid="stSidebar"] * {
    color: #19375b;
}

/* Sidebar radio buttons */

[data-testid="stSidebar"] .stRadio label {
    font-weight: 600;
}

/* Headings */

h1, h2, h3 {
    color: #183153 !important;
    font-weight: 750 !important;
}

h4, h5 {
    color: #29476b !important;
}

/* Hero section */

.hero {
    padding: 28px 30px;
    border: 1px solid #dce5f0;
    border-radius: 18px;
    background: linear-gradient(
        120deg,
        #ffffff 0%,
        #e7f1fc 65%,
        #e2f5f2 100%
    );
    margin-bottom: 22px;
    box-shadow: 0 4px 15px rgba(35,65,100,0.05);
}

.eyebrow {
    color: #0f9d8a;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero h1 {
    color: #17365d !important;
    margin: 8px 0;
    font-size: 32px;
    letter-spacing: -1px;
}

.hero p {
    color: #64748b;
    font-size: 14px;
}

/* Pills */

.pill {
    display: inline-block;
    padding: 6px 11px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    margin-right: 6px;
}

.pill-green {
    background: #d9f5eb;
    color: #08765d;
}

.pill-blue {
    background: #dceaff;
    color: #2055a3;
}

.pill-gray {
    background: #e8edf4;
    color: #52647b;
}

/* Metric cards */

.metric {
    background: #ffffff;
    border: 1px solid #dce5f0;
    border-radius: 14px;
    padding: 18px;
    min-height: 105px;
    box-shadow: 0 3px 12px rgba(35,65,100,0.04);
}

.metric-label {
    color: #64748b;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: .7px;
}

.metric-value {
    color: #17365d;
    font-size: 25px;
    font-weight: 800;
    margin-top: 7px;
}

.metric-sub {
    color: #8292a8;
    font-size: 11px;
    margin-top: 3px;
}

/* Section headings */

.section-title {
    margin: 22px 0 12px;
    font-size: 19px;
    font-weight: 800;
    color: #17365d;
}

/* Role cards */

.role-card {
    background: #ffffff;
    border: 1px solid #dce5f0;
    border-radius: 14px;
    padding: 17px;
    height: 100%;
    box-shadow: 0 3px 12px rgba(35,65,100,0.04);
}

.role-name {
    font-weight: 800;
    font-size: 17px;
    text-transform: uppercase;
    color: #17365d;
}

.role-priority {
    float: right;
    color: #0f9d8a;
    font-size: 11px;
    text-transform: uppercase;
}

.policy-row {
    display: flex;
    justify-content: space-between;
    padding: 8px 0;
    border-bottom: 1px solid #edf1f6;
    color: #64748b;
    font-size: 12px;
}

.policy-row:last-child {
    border-bottom: 0;
}

.yes {
    color: #0b9674;
    font-weight: 700;
}

.no {
    color: #8795a8;
    font-weight: 700;
}

/* Status indicators */

.status-ok {
    color: #0b9674;
    font-weight: 800;
}

.status-bad {
    color: #dc3545;
    font-weight: 800;
}

.status-neutral {
    color: #d69e20;
    font-weight: 800;
}

/* Buttons */

.stButton > button {
    background: #0f766e;
    color: white;
    border: 1px solid #0f766e;
    border-radius: 9px;
    font-weight: 650;
    padding: 9px 16px;
}

.stButton > button:hover {
    background: #115e59;
    color: white;
    border-color: #115e59;
}

/* Input fields */

.stTextInput input,
.stTextArea textarea {
    background: #ffffff;
    color: #17365d;
    border: 1px solid #cbd8e8;
    border-radius: 8px;
}

.stSelectbox div[data-baseweb="select"] {
    background: #ffffff;
    color: #17365d;
}

/* Streamlit metric components */

[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid #dce5f0;
    border-radius: 12px;
    padding: 15px;
}

[data-testid="stMetricValue"] {
    color: #17365d !important;
}

[data-testid="stMetricLabel"] {
    color: #64748b !important;
}

/* Containers */

[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: #dce5f0;
    border-radius: 12px;
}

/* Code blocks */

div[data-testid="stCodeBlock"] {
    border: 1px solid #dce5f0;
    border-radius: 12px;
}

/* Dividers */

hr {
    border-color: #dce5f0;
}

/* Captions */

.small-note {
    color: #64748b;
    font-size: 12px;
}

/* Expander */

[data-testid="stExpander"] {
    background: #ffffff;
    border: 1px solid #dce5f0;
    border-radius: 10px;
}

/* Links */

a {
    color: #2563eb;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

@st.cache_data(ttl=10)
def read_intent() -> dict:
    return load_intent(str(ROOT / "config" / "intent.yaml"))


def audit_files():
    directory = ROOT / "audit_logs"
    directory.mkdir(exist_ok=True)

    return sorted(
        directory.glob("audit_*.json"),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )


def read_audit(path: Path):
    try:
        return json.loads(path.read_text())
    except Exception:
        return None


# --------------------------------------------------
# DASHBOARD COMPONENTS
# --------------------------------------------------

def metric_card(label, value, sub=""):
    st.markdown(
        f'<div class="metric">'
        f'<div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div>'
        f'<div class="metric-sub">{sub}</div>'
        f'</div>',
        unsafe_allow_html=True
    )


def status_card(label, ok, detail):
    state = "PASS" if ok else "CHECK"
    css = "status-ok" if ok else "status-neutral"

    st.markdown(
        f'<div class="metric">'
        f'<div class="metric-label">{label}</div>'
        f'<div class="metric-value {css}">{state}</div>'
        f'<div class="metric-sub">{detail}</div>'
        f'</div>',
        unsafe_allow_html=True
    )


# --------------------------------------------------
# NETWORK WORKFLOW
# --------------------------------------------------

def run_precheck(intent):
    valid = validate_intent(intent)
    conflicts = detect_conflicts(intent)

    return valid, conflicts


def simulation_run(intent):

    valid, conflicts = run_precheck(intent)

    if not valid:
        return False, "Intent validation failed."

    if not conflicts:
        return False, "Policy conflicts were detected."

    native_config = generate_interface_config(intent)

    roles = list(intent["roles"].keys())

    logger = AuditLogger(str(ROOT / "audit_logs"))

    log_file = logger.log_event(
        intent_name=intent["intent"]["name"],
        campus_name=intent["campus"]["name"],
        execution_mode="simulation",
        result="SUCCESS",
        message=(
            "Role-based intent processed and configuration "
            "generated successfully. "
            "Live drift detection was not performed."
        ),
        roles=roles
    )

    return (
        True,
        str(log_file.relative_to(ROOT)),
        native_config
    )


# --------------------------------------------------
# LOAD PROJECT CONFIGURATION
# --------------------------------------------------

intent = read_intent()

valid, conflicts = run_precheck(intent)

native_config = generate_interface_config(intent)

expected = build_expected_configuration(intent)

roles = intent.get("roles", {})

interface = intent.get("policies", {}).get("interface", {})


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:

    st.markdown("### 🌐 NETWORK CONTROL")

    st.caption("Intent-Based Network Management")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Intent",
            "Role Policies",
            "Configuration",
            "Execution",
            "Audit Logs",
            "Observability"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("**SYSTEM STATUS**")

    st.markdown(
        '<span class="pill pill-green">● ONLINE</span>',
        unsafe_allow_html=True
    )

    st.caption("Simulation-ready")

    st.caption("Prometheus :8000")

    st.divider()

    st.caption("Network Management System")

    st.caption("Version 1.0")


# --------------------------------------------------
# HERO SECTION
# --------------------------------------------------

st.markdown(
    f'''
    <div class="hero">

        <div class="eyebrow">
            INTENT-BASED NETWORK MANAGEMENT
        </div>

        <h1>
            {intent["campus"]["name"]}
        </h1>

        <p>
            {intent["intent"]["description"]}
        </p>

        <div style="margin-top:14px">

            <span class="pill pill-blue">
                {intent["network"]["device_type"]}
            </span>

            <span class="pill pill-green">
                {intent["network"]["management_protocol"].upper()}
            </span>

            <span class="pill pill-gray">
                {intent["intent"]["name"]}
            </span>

        </div>

    </div>
    ''',
    unsafe_allow_html=True
)


# --------------------------------------------------
# DASHBOARD PAGE
# --------------------------------------------------

if page == "Dashboard":

    st.markdown(
        '<div class="section-title">Network Workflow Overview</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        status_card(
            "Intent Validation",
            valid,
            "YAML schema and required fields"
        )

    with c2:
        status_card(
            "Policy Conflicts",
            conflicts,
            "Required campus roles"
        )

    with c3:
        status_card(
            "Config Generation",
            True,
            "Cisco IOS-XE NETCONF XML"
        )

    with c4:
        metric_card(
            "Execution",
            "READY",
            "Simulation available"
        )

    st.markdown(
        '<div class="section-title">Campus Policy Snapshot</div>',
        unsafe_allow_html=True
    )

    cols = st.columns(len(roles))

    for col, (role, policy) in zip(cols, roles.items()):

        rows = "".join(
            f'''
            <div class="policy-row">
                <span>{label}</span>
                <span class="{"yes" if policy[key] else "no"}">
                    {"ALLOWED" if policy[key] else "BLOCKED"}
                </span>
            </div>
            '''
            for key, label in [
                ("internet", "Internet"),
                ("academic_resources", "Academic Resources"),
                ("internal_network", "Internal Network"),
                ("student_network", "Student Network"),
                ("teacher_network", "Teacher Network")
            ]
        )

        with col:

            st.markdown(
                f'''
                <div class="role-card">

                    <span class="role-name">
                        {role}
                    </span>

                    <span class="role-priority">
                        {policy["priority"]}
                    </span>

                    {rows}

                </div>
                ''',
                unsafe_allow_html=True
            )

    st.markdown(
        '<div class="section-title">Current Intent</div>',
        unsafe_allow_html=True
    )

    a, b, c = st.columns(3)

    with a:
        metric_card(
            "Interface",
            interface.get("name", "—"),
            interface.get("description", "")
        )

    with b:
        metric_card(
            "Roles",
            len(roles),
            "Teachers / Students / Guests"
        )

    with c:
        metric_card(
            "Automation",
            "ENABLED",
            "Validation • Backup • Verify • Drift"
        )


# --------------------------------------------------
# INTENT PAGE
# --------------------------------------------------

elif page == "Intent":

    st.markdown("## Intent Definition")

    st.caption("Source: config/intent.yaml")

    st.code(
        yaml.safe_dump(intent, sort_keys=False),
        language="yaml"
    )

    st.markdown("### Intent Metadata")

    a, b, c = st.columns(3)

    with a:
        metric_card(
            "Name",
            intent["intent"]["name"]
        )

    with b:
        metric_card(
            "Campus",
            intent["campus"]["name"]
        )

    with c:
        metric_card(
            "Protocol",
            intent["network"]["management_protocol"].upper()
        )


# --------------------------------------------------
# ROLE POLICIES PAGE
# --------------------------------------------------

elif page == "Role Policies":

    st.markdown("## Role-Based Access Policies")

    st.caption(
        "Policies are read directly from the current campus intent."
    )

    for role, policy in roles.items():

        with st.container(border=True):

            left, right = st.columns([1, 3])

            with left:

                st.subheader(role.title())

                st.caption(
                    f"Priority: {policy['priority'].upper()}"
                )

            with right:

                pcols = st.columns(5)

                for col, key, label in zip(
                    pcols,
                    [
                        "internet",
                        "academic_resources",
                        "internal_network",
                        "student_network",
                        "teacher_network"
                    ],
                    [
                        "Internet",
                        "Academic",
                        "Internal",
                        "Student",
                        "Teacher"
                    ]
                ):

                    with col:

                        st.metric(
                            label,
                            "ALLOW" if policy[key] else "BLOCK"
                        )


# --------------------------------------------------
# CONFIGURATION PAGE
# --------------------------------------------------

elif page == "Configuration":

    st.markdown("## Generated Configuration")

    st.caption(
        "Generated by src/automation/config_generator.py"
    )

    st.code(
        native_config,
        language="xml"
    )

    a, b = st.columns(2)

    with a:

        st.markdown("### Expected State")

        st.json(expected)

    with b:

        st.markdown("### Interface Intent")

        st.json(interface)


# --------------------------------------------------
# EXECUTION PAGE
# --------------------------------------------------

elif page == "Execution":

    st.markdown("## Execute Intent Workflow")

    st.warning(
        "Live NETCONF deployment changes a real device. "
        "Use Simulation first and only enable live deployment "
        "when the Cisco device is reachable and authorized."
    )

    mode = st.radio(
        "Execution Mode",
        ["Simulation", "Live NETCONF"],
        horizontal=True
    )

    if mode == "Simulation":

        st.markdown("### Safe Execution")

        st.write(
            "Runs validation, conflict detection, configuration "
            "generation and audit logging without contacting "
            "Cisco IOS-XE."
        )

        if st.button(
            "▶ Run Simulation",
            type="primary",
            use_container_width=True
        ):

            with st.spinner("Processing intent..."):

                result = simulation_run(intent)

            if result[0]:

                st.success(
                    "Simulation completed successfully."
                )

                st.markdown("### Generated Configuration")

                st.code(
                    result[2],
                    language="xml"
                )

                st.info(
                    f"Audit log created: {result[1]}"
                )

                st.rerun()

            else:

                st.error(result[1])

    else:

        st.markdown("### Live NETCONF")

        st.error(
            "The current repository's live deployment "
            "implementation prompts for the NETCONF password "
            "in the terminal and uses the configured Cisco endpoint. "
            "The web UI does not collect or store that password."
        )

        st.code(
            "python main.py\n"
            "# Select 2: Live Cisco NETCONF Mode",
            language="bash"
        )

        st.caption(
            "This keeps the existing live deployment path unchanged "
            "and avoids putting device credentials into Streamlit "
            "session state."
        )


# --------------------------------------------------
# AUDIT LOGS PAGE
# --------------------------------------------------

elif page == "Audit Logs":

    st.markdown("## Audit History")

    files = audit_files()

    if not files:

        st.info("No audit logs found yet.")

    else:

        for path in files:

            data = read_audit(path)

            if not data:
                continue

            result = data.get("result", "UNKNOWN")

            icon = "✅" if result == "SUCCESS" else "⚠️"

            with st.expander(
                f"{icon} {data.get('timestamp', '')} "
                f"· {result} "
                f"· {data.get('execution_mode', '')}"
            ):

                st.json(data)


# --------------------------------------------------
# OBSERVABILITY PAGE
# --------------------------------------------------

elif page == "Observability":

    st.markdown("## Network Observability")

    st.caption(
        "Prometheus metrics are exposed by the existing server "
        "on port 8000 when main.py is running."
    )

    a, b = st.columns(2)

    with a:

        st.markdown("### Workflow Components")

        st.markdown("""
        - Intent validation
        - Configuration generation
        - NETCONF connection
        - Configuration deployment
        - Configuration verification
        - Drift detection
        """)

    with b:

        st.markdown("### Metrics Endpoint")

        st.code(
            "http://localhost:8000/metrics",
            language="text"
        )

        st.link_button(
            "Open Prometheus Metrics",
            "http://localhost:8000/metrics",
            use_container_width=True
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    f"Network Management System | "
    f"Intent-Based Network Management Console | "
    f"Last loaded {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
)
