import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output, State
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

# =============================================================================
# 1. IMMUTABLE DATASETS (EXTRACTED EXACTLY FROM ADVISORY REPORT)
# =============================================================================

penalty_data = [
    {"Country": "Saudi Arabia (KSA)", "Cap": "SAR 5,000,000", "Authority": "SDAIA", "Tier": "[Tier A] Verified Fact"},
    {"Country": "Qatar", "Cap": "QAR 5,000,000", "Authority": "CDP / NCGAA", "Tier": "[Tier A] Verified Fact"}
]

timeline_data = [
    {"Event": "KSA PDPL Grace Period Expiry", "Date": "2024-09-14", "Status": "Expired", "Tier": "[Tier A] Verified Fact"},
    {"Event": "Oman PDPL Grace Period Expiry", "Date": "2026-02-05", "Status": "Expired", "Tier": "[Tier A] Verified Fact"},
    {"Event": "Horizon Horizon Operational Planning Window", "Date": "2026-12-31", "Status": "Active Target", "Tier": "[Tier E] Structured Inference"}
]

enforcement_data = {
    "Metric": "SDAIA Active PDPL Enforcement Decisions",
    "Value": 48,
    "Context": "Confirmed administrative sanctions issued by SDAIA enforcement committees (2026 releases).",
    "Tier": "[Tier B] Reported Information"
}

feasibility_matrix = [
    {"Country": "Saudi Arabia", "Accessibility": "Moderate", "Sovereign_Cloud": "Yes (Observed Procurement)", "Friction": "Absence of approved cross-border adequacy whitelist; active enforcement environment; NCA ECC/CCC integration requirements.", "Deployment": "Local-first architecture with hybrid-cloud capability and local-only telemetry controls."},
    {"Country": "United Arab Emirates", "Accessibility": "High", "Sovereign_Cloud": "Yes (Mainland/DIFC Frameworks)", "Friction": "Dual regulatory environment (mainland UAE and DIFC Regulation 10 requirements).", "Deployment": "Hybrid-cloud deployment with Autonomous Systems Officer (ASO) support and model-governance controls."},
    {"Country": "Qatar", "Accessibility": "Moderate", "Sovereign_Cloud": "Yes (Inferred Government Practice)", "Friction": "Article 11 permit requirements for sensitive data categories and localized government-hosting expectations.", "Deployment": "On-premises or localized deployment within approved in-country infrastructure."},
    {"Country": "Bahrain", "Accessibility": "High", "Sovereign_Cloud": "Yes (Operational Infrastructure)", "Friction": "Central Bank of Bahrain outsourcing approval process and regulatory notification requirements.", "Deployment": "Bahrain-hosted private cloud deployment with compliance automation workflows."},
    {"Country": "Kuwait", "Accessibility": "Low", "Sovereign_Cloud": "Yes (CITRA Mandatory Rule)", "Friction": "Physical hosting requirements for Level 3 and Level 4 datasets within CITRA-licensed facilities.", "Deployment": "On-premises deployment or CITRA-licensed private cloud with zero foreign telemetry pathways."},
    {"Country": "Oman", "Accessibility": "Moderate", "Sovereign_Cloud": "Yes (Observed Adoption)", "Friction": "Post-transition PDPL compliance obligations, export oversight requirements, and Article 5 permit controls.", "Deployment": "Sovereign-cloud deployment or containerized local instance supported by independent compliance auditing."}
]
df_feasibility = pd.DataFrame(feasibility_matrix)

vertical_data = [
    {"Industry": "Banking & Finance", "Hosting_Restrictions": "High", "Transparency_Overhead": "High", "Rank": 1, "Rationale": "High spending capacity and ready regional cloud infrastructure (AWS me-south-1 in Bahrain), despite 30-day approval requirements."},
    {"Industry": "Government & Defense", "Hosting_Restrictions": "Critical", "Transparency_Overhead": "Extreme", "Rank": 2, "Rationale": "Significant public spending (e.g., Saudi Deem Cloud) but requires fully isolated, on-premises deployment models."},
    {"Industry": "Telecommunications", "Hosting_Restrictions": "Moderate", "Transparency_Overhead": "Moderate", "Rank": 3, "Rationale": "Stable growth but requires local licenses and systems registration."},
    {"Industry": "Healthcare", "Hosting_Restrictions": "High", "Transparency_Overhead": "High*", "Rank": 4, "Rationale": "Restrictive permitting processes under Article 11 (Qatar) and Article 5 (Oman) create substantial onboarding delays."}
]
df_vertical = pd.DataFrame(vertical_data)

risk_matrix = [
    {"Risk": "Cross-Border AI Egress Violations", "Impact": "Critical", "Probability": "High", "Mitigation": "Route prompts exclusively to regional APIs (such as local GCC cloud instances) or deploy containerized local models, completely disabling standard REST routing to foreign endpoints.", "Tier": "[Tier A] Verified Fact / High Factual Confidence"},
    {"Risk": "Multi-Jurisdictional Architectural Drift", "Impact": "High", "Probability": "High", "Mitigation": "Utilize containerized microservice architectures (e.g., Kubernetes) to deploy localized compliance nodes while maintaining a standardized core application layer.", "Tier": "[Tier A] Verified Fact / High Factual Confidence"},
    {"Risk": "Sensitive Processing Permit Onboarding Delays", "Impact": "Moderate", "Probability": "High", "Mitigation": "Incorporate a pre-ingestion masking engine to redact biometric, health, or genetic data before semantic mapping, avoiding Article 11 (Qatar) and Article 5 (Oman) regulatory review queues.", "Tier": "[Tier E] Analytical Inference / Moderate Confidence"},
    {"Risk": "Sovereign Infrastructure Dependency", "Impact": "Critical", "Probability": "Low", "Mitigation": "Decouple core platform deployment configurations from single cloud providers, ensuring capabilities run fluidly across multiple licensed sovereign clouds.", "Tier": "[Tier E] Analytical Inference / High Confidence"}
]

intelligence_gaps = [
    {"Parameter": "SDAIA Adequacy Whitelist", "Jurisdiction": "Saudi Arabia (KSA)", "Status": "Unknown / Missing", "Details": "SDAIA has not yet published its official 'adequate countries' whitelist for cross-border data transfers. Regulated foreign endpoints remain unverified."},
    {"Parameter": "Qatar Data Breach Notification Window", "Jurisdiction": "Qatar", "Status": "Publicly Unavailable", "Details": "The exact binding timeframe (hours/days) to report breaches to the Compliance and Data Protection Department under Law No. 13 of 2016 is unreleased."},
    {"Parameter": "Bahrain Explicit Statutory Notification Window", "Jurisdiction": "Bahrain", "Status": "Missing from Main Statutory Text", "Details": "Law No. 30 of 2018 does not explicitly prescribe a timeframe in the main text. Evaluated at 72 hours based on professional legal guidance (Tier D)."},
    {"Parameter": "Global AI Hub Law Enactment Timeline", "Jurisdiction": "Saudi Arabia (KSA)", "Status": "Draft Status Only", "Details": "Final passage timeline of the draft Global AI Hub Law remains unknown; text may focus on data embassies rather than AI ethics."},
    {"Parameter": "Oman Article 39 TIA Parameters", "Jurisdiction": "Oman", "Status": "Publicly Unavailable", "Details": "Specific templates, evaluation metrics, and documentation formats required for Transfer Impact Assessments are not detailed in available regulatory texts."},
    {"Parameter": "Competitor Revenue, Valuation & Headcounts", "Jurisdiction": "GCC Regional (SGC, Verify Wise, Hazer, SGS)", "Status": "No Verified Data Available", "Details": "Corporate financial metrics, margins, and exact operational sizes are completely withheld or publically unavailable."}
]

# =============================================================================
# 2. APP INITIALIZATION & STYLING DESIGN
# =============================================================================
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP], suppress_callback_exceptions=True)
server = app.server
app.title = "GCC Sovereign Data Infrastructure Analytics Platform"

BG_DARK = "#0B132B"
BG_CARD = "#1C2541"
TEXT_LIGHT = "#FFFFFF"
TEXT_MUTED = "#9A1F40"
ACCENT_CYAN = "#64DFDF"
COLOR_HIGH = "#FF9F1C"
COLOR_CRIT = "#E63946"
COLOR_OK = "#4C9A2A"
TEXT_READABLE = "#A2A9B8"

app.layout = html.Div(
    style={"backgroundColor": BG_DARK, "color": TEXT_LIGHT, "fontFamily": "Segoe UI, Arial, sans-serif", "minHeight": "100vh"},
    children=[
        dcc.Location(id="url", refresh=False),
        
        dbc.Navbar(
            dbc.Container(
                [
                    html.A(
                        dbc.Row(
                            [
                                dbc.Col(html.Span("🏛️", style={"fontSize": "2rem", "marginRight": "10px"})),
                                dbc.Col(dbc.NavbarBrand("GCC DATA SOVEREIGNTY & AI GOVERNANCE SYSTEM", className="ms-2", style={"fontWeight": "bold", "letterSpacing": "1px", "color": TEXT_LIGHT})),
                            ],
                            align="center",
                            className="g-0",
                        ),
                        href="/control-tower",
                        style={"textDecoration": "none"},
                    ),
                    dbc.Badge("HORIZON 2026 COMPLIANCE WINDOW", color="danger", className="px-3 py-2", style={"fontWeight": "600", "borderRadius": "4px"})
                ],
                fluid=True
            ),
            color=BG_CARD,
            dark=True,
            className="border-bottom border-secondary mb-4 shadow-sm"
        ),

        dbc.Container(
            fluid=True,
            children=[
                dbc.Row([
                    # Sidebar Navigation Panel
                    dbc.Col(
                        width=3,
                        children=[
                            html.Div(
                                style={"backgroundColor": BG_CARD, "padding": "20px", "borderRadius": "8px", "boxShadow": "0 4px 15px rgba(0,0,0,0.3)", "border": "1px solid #2A3457"},
                                children=[
                                    html.H5("SYSTEM CONTROLS", style={"fontWeight": "bold", "color": ACCENT_CYAN, "borderBottom": "2px solid #2A3457", "paddingBottom": "10px"}),
                                    html.P("Select Target View:", style={"color": TEXT_LIGHT, "fontSize": "0.9rem", "marginTop": "15px", "fontWeight": "500"}),
                                    dbc.Nav(
                                        [
                                            dbc.NavLink("1. Compliance Control Tower", href="/control-tower", id="page-1-link", style={"color": TEXT_LIGHT, "padding": "12px", "borderRadius": "4px", "marginBottom": "5px"}),
                                            dbc.NavLink("2. Accessibility Heatmap", href="/feasibility", id="page-2-link", style={"color": TEXT_LIGHT, "padding": "12px", "borderRadius": "4px", "marginBottom": "5px"}),
                                            dbc.NavLink("3. Vertical Appraisals", href="/verticals", id="page-3-link", style={"color": TEXT_LIGHT, "padding": "12px", "borderRadius": "4px", "marginBottom": "5px"}),
                                            dbc.NavLink("4. Strategic Risk Response", href="/risks", id="page-4-link", style={"color": TEXT_LIGHT, "padding": "12px", "borderRadius": "4px", "marginBottom": "5px"}),
                                            dbc.NavLink("5. Integrity & Intelligence Gaps", href="/gaps", id="page-5-link", style={"color": TEXT_LIGHT, "padding": "12px", "borderRadius": "4px"})
                                        ],
                                        vertical=True,
                                        pills=True,
                                        id="sidebar-navigation"
                                    ),
                                    html.Hr(style={"borderColor": "#2A3457", "marginTop": "25px"}),
                                    html.H6("GLOBAL EVIDENCE PARAMS", style={"fontWeight": "bold", "fontSize": "0.85rem", "color": ACCENT_CYAN}),
                                    html.Div([
                                        html.Div("👑 [Tier A] Statutory Decree - 100% Traceable", style={"fontSize": "0.75rem", "color": COLOR_OK, "marginBottom": "4px"}),
                                        html.Div("📋 [Tier B] Verified Agency Release", style={"fontSize": "0.75rem", "color": ACCENT_CYAN, "marginBottom": "4px"}),
                                        html.Div("⚖️ [Tier E] Structured Analyst Inference", style={"fontSize": "0.75rem", "color": COLOR_HIGH})
                                    ], className="mt-2", style={"lineHeight": "1.4"})
                                ]
                            )
                        ]
                    ),

                    # Clean Rendering Target Viewport
                    dbc.Col(
                        width=9,
                        children=[
                            html.Div(id="dashboard-viewport", style={"backgroundColor": BG_CARD, "padding": "30px", "borderRadius": "8px", "boxShadow": "0 4px 15px rgba(0,0,0,0.3)", "border": "1px solid #2A3457", "minHeight": "75vh"})
                        ]
                    )
                ])
            ]
        ),
        
        html.Footer(
            dbc.Container(
                dbc.Row([
                    dbc.Col(html.P("Platform Audit Status: Sealed Operational Traceability Base | Active Timeline Target: Horizon 2026", className="text-center text-muted small m-0 py-3")),
                ]),
                fluid=True
            ),
            style={"backgroundColor": BG_CARD, "borderTop": "1px solid #2A3457", "marginTop": "40px"}
        ),
    ]
)

# =============================================================================
# 3. COMPONENT VIEW CONTROLLERS (TRACEABLE TO STRATEGIC ADVISORY REPORT)
# =============================================================================
def render_compliance_control_tower():
    # Fix 1: Completely restructured into a precise layout timeline to solve clipped text and overlapping strings
    fig_timeline = go.Figure()
    
    dates = ["2024-09-14", "2026-02-05", "2026-12-31"]
    labels = ["Saudi Arabia KSA<br>PDPL Grace Expired", "Sultanate of Oman<br>PDPL Grace Expired", "Horizon 2026 Scope<br>Active Strategy Boundary"]
    colors = [COLOR_CRIT, COLOR_CRIT, ACCENT_CYAN]
    
    fig_timeline.add_trace(go.Scatter(
        x=dates,
        y=[0, 0, 0],
        mode="markers+text",
        marker=dict(size=20, color=colors, symbol="diamond", line=dict(color=TEXT_LIGHT, width=1)),
        text=labels,
        textposition="top center",
        textfont=dict(color=TEXT_LIGHT, size=11, family="Segoe UI")
    ))
    
    fig_timeline.update_layout(
        title=dict(text="Statutory Enforcement Milestone Timeline [Verified Fact]", font=dict(color=TEXT_LIGHT, size=14), x=0.01),
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=True, gridcolor="#2A3457", type="date", range=["2024-04-01", "2027-04-01"], side="bottom"),
        yaxis=dict(showgrid=False, showticklabels=False, range=[-0.5, 0.8]),
        margin=dict(l=40, r=40, t=90, b=40),
        height=240
    )

    return html.Div([
        html.H3("COMPLIANCE CONTROL TOWER", style={"fontWeight": "bold", "color": ACCENT_CYAN}),
        html.P("Active administrative enforcement monitoring and balance-sheet exposure values.", style={"color": TEXT_READABLE, "fontSize": "0.9rem"}),
        html.Hr(style={"borderColor": "#2A3457"}),
        
        dbc.Row([
            dbc.Col(width=4, children=[
                html.Div(style={"backgroundColor": "#232D4B", "padding": "20px", "borderRadius": "6px", "borderLeft": f"5px solid {COLOR_CRIT}"}, children=[
                    html.H6("MAX STATUTORY FINES: KSA", style={"color": TEXT_READABLE, "fontSize": "0.8rem", "margin": "0"}),
                    html.H2("SAR 5.0M", style={"fontWeight": "bold", "color": TEXT_LIGHT, "marginTop": "5px"}),
                    html.Span("[Verified Fact] Royal Decree M/19 [cite: 212]", style={"fontSize": "0.7rem", "color": COLOR_OK})
                ])
            ]),
            dbc.Col(width=4, children=[
                html.Div(style={"backgroundColor": "#232D4B", "padding": "20px", "borderRadius": "6px", "borderLeft": f"5px solid {COLOR_CRIT}"}, children=[
                    html.H6("MAX STATUTORY FINES: QATAR", style={"color": TEXT_READABLE, "fontSize": "0.8rem", "margin": "0"}),
                    html.H2("QAR 5.0M", style={"fontWeight": "bold", "color": TEXT_LIGHT, "marginTop": "5px"}),
                    html.Span("[Verified Fact] Privacy Law No.13 [cite: 73, 225]", style={"fontSize": "0.7rem", "color": COLOR_OK})
                ])
            ]),
            dbc.Col(width=4, children=[
                html.Div(style={"backgroundColor": "#232D4B", "padding": "20px", "borderRadius": "6px", "borderLeft": f"5px solid {COLOR_HIGH}"}, children=[
                    html.H6(enforcement_data["Metric"].upper(), style={"color": TEXT_READABLE, "fontSize": "0.8rem", "margin": "0"}),
                    html.H2(f"{enforcement_data['Value']} Decisions", style={"fontWeight": "bold", "color": TEXT_LIGHT, "marginTop": "5px"}),
                    html.Span(enforcement_data["Tier"] + " [cite: 69, 70]", style={"fontSize": "0.7rem", "color": ACCENT_CYAN})
                ])
            ]),
        ], className="mb-4"),
        
        dbc.Row([
            dbc.Col(width=12, children=[
                dcc.Graph(figure=fig_timeline, config={"displayModeBar": False})
            ])
        ], className="mb-4"),

        html.H5("Active Penalty Boundary Threshold Frameworks", style={"fontWeight": "600", "fontSize": "1.1rem", "color": TEXT_LIGHT}),
        dash_table.DataTable(
            data=penalty_data,
            columns=[{"name": i, "id": i} for i in ["Country", "Cap", "Authority", "Tier"]],
            style_header={"backgroundColor": "#232D4B", "fontWeight": "bold", "color": TEXT_LIGHT, "border": "1px solid #2A3457"},
            style_cell={"backgroundColor": BG_CARD, "color": TEXT_LIGHT, "border": "1px solid #2A3457", "padding": "10px", "textAlign": "left", "fontSize": "0.85rem"}
        )
    ])

def render_accessibility_heatmap_view():
    df_chart = df_feasibility.copy()
    acc_map = {"High": 3, "Moderate": 2, "Low": 1}
    df_chart["Score"] = df_chart["Accessibility"].map(acc_map)

    fig_bar = px.bar(
        df_chart,
        x="Country",
        y="Score",
        color="Accessibility",
        color_discrete_map={"High": COLOR_OK, "Moderate": COLOR_HIGH, "Low": COLOR_CRIT},
        title="Market Entry Accessibility Grading Matrix [Tier E Analyst Inference]",
        labels={"Score": "Accessibility Tier Weight"},
        template="plotly_dark"
    )
    fig_bar.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(tickvals=[1, 2, 3], ticktext=["Low Boundary", "Moderate", "High Favorable"]),
        xaxis=dict(showgrid=False),
        margin=dict(l=20, r=20, t=95, b=20),
        height=320
    )

    return html.Div([
        html.H3("REGIONAL ACCESSIBILITY & INFRASTRUCTURE FEASIBILITY", style={"fontWeight": "bold", "color": ACCENT_CYAN}),
        html.P("Geographic evaluation framework mapping core infrastructure nodes against operational friction points.", style={"color": TEXT_READABLE, "fontSize": "0.9rem"}),
        html.Div([
            html.Span("⚠️ ATTENTION: ", style={"color": COLOR_HIGH, "fontWeight": "bold"}),
            html.Span("Accessibility Grades represent analytical syntheses derived from regulatory complexity burdens and observed infrastructure traits[cite: 103, 257]. They are not direct measurements.")
        ], style={"backgroundColor": "#2C2230", "padding": "12px", "borderRadius": "4px", "fontSize": "0.8rem", "border": "1px solid #5A3E2B", "marginBottom": "20px"}),
        
        dbc.Row([
            dbc.Col(width=12, children=[
                dcc.Graph(figure=fig_bar, config={"displayModeBar": False})
            ])
        ], className="mb-4"),

        html.H5("Systematic Feasibility Index & Data Routing Requirements", style={"fontWeight": "600", "fontSize": "1.1rem", "color": TEXT_LIGHT}),
        dash_table.DataTable(
            data=feasibility_matrix,
            columns=[
                {"name": "Country", "id": "Country"},
                {"name": "Accessibility Grade", "id": "Accessibility"},
                {"name": "Sovereign Cloud State", "id": "Sovereign_Cloud"},
                {"name": "Primary Friction Point", "id": "Friction"},
                {"name": "Recommended Deployment", "id": "Deployment"}
            ],
            style_header={"backgroundColor": "#232D4B", "fontWeight": "bold", "color": TEXT_LIGHT, "border": "1px solid #2A3457"},
            style_cell={"backgroundColor": BG_CARD, "color": TEXT_LIGHT, "border": "1px solid #2A3457", "padding": "12px", "textAlign": "left", "fontSize": "0.8rem", "whiteSpace": "normal"},
            style_data_conditional=[
                {"if": {"column_id": "Accessibility", "filter_query": "{Accessibility} eq 'High'"}, "color": COLOR_OK, "fontWeight": "bold"},
                {"if": {"column_id": "Accessibility", "filter_query": "{Accessibility} eq 'Moderate'"}, "color": COLOR_HIGH, "fontWeight": "bold"},
                {"if": {"column_id": "Accessibility", "filter_query": "{Accessibility} eq 'Low'"}, "color": COLOR_CRIT, "fontWeight": "bold"}
            ],
            page_size=6
        )
    ])

def render_vertical_appraisals_view():
    # Fix 2: Applied explicit string offsets and custom text positions to separate stacked indicators
    fig_bubble = go.Figure()
    
    positions = {
        "Banking & Finance": "top center",
        "Healthcare": "bottom center", # Offset position to resolve overlapping text bugs
        "Government & Defense": "top center",
        "Telecommunications": "top left" # Offset left to prevent bleeding past the right axis border
    }
    
    sizes = {"Banking & Finance": 45, "Government & Defense": 35, "Telecommunications": 25, "Healthcare": 15}
    colors = {"Banking & Finance": ACCENT_CYAN, "Government & Defense": COLOR_HIGH, "Telecommunications": COLOR_OK, "Healthcare": COLOR_CRIT}

    for idx, row in df_vertical.iterrows():
        ind = row["Industry"]
        fig_bubble.add_trace(go.Scatter(
            x=[row["Hosting_Restrictions"]],
            y=[row["Transparency_Overhead"]],
            mode="markers+text",
            name=ind,
            marker=dict(size=[sizes[ind]], color=colors[ind], line=dict(color=TEXT_LIGHT, width=1)),
            text=[ind],
            textposition=positions[ind],
            textfont=dict(color=TEXT_LIGHT, size=11, family="Segoe UI")
        ))

    fig_bubble.update_layout(
        title=dict(text="Procurement Vector Map: Restrictions vs Overheads [Tier E]", font=dict(color=TEXT_LIGHT, size=13)),
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title="Hosting Restrictions", gridcolor="#2A3457", range=[-0.5, 3.5], showticklabels=True),
        yaxis=dict(title="Transparency Overhead", gridcolor="#2A3457", range=[-0.5, 3.5]),
        margin=dict(l=40, r=60, t=110, b=40), # Added breathing margin at the top and right boundaries
        height=360,
        showlegend=True
    )

    return html.Div([
        html.H3("VERTICAL SECTOR VALUATION HIERARCHY", style={"fontWeight": "bold", "color": ACCENT_CYAN}),
        html.P("Priority ordering based strictly on sovereign restrictions, procurement capacity, and administrative overheads[cite: 107].", style={"color": TEXT_READABLE, "fontSize": "0.9rem"}),
        html.Hr(style={"borderColor": "#2A3457"}),

        dbc.Row([
            dbc.Col(width=12, children=[
                dcc.Graph(figure=fig_bubble, config={"displayModeBar": False})
            ])
        ], className="mb-4"),

        html.H5("Sector Valuation Priorities & Commercial Logic", style={"fontWeight": "600", "fontSize": "1.1rem", "color": TEXT_LIGHT}),
        dash_table.DataTable(
            data=vertical_data,
            columns=[
                {"name": "Priority Rank", "id": "Rank"},
                {"name": "Vertical Target", "id": "Industry"},
                {"name": "Sovereign Hosting Boundary", "id": "Hosting_Restrictions"},
                {"name": "Algorithmic Transparency Overhead", "id": "Transparency_Overhead"},
                {"name": "Commercial Rationale", "id": "Rationale"}
            ],
            style_header={"backgroundColor": "#232D4B", "fontWeight": "bold", "color": TEXT_LIGHT, "border": "1px solid #2A3457"},
            style_cell={"backgroundColor": BG_CARD, "color": TEXT_LIGHT, "border": "1px solid #2A3457", "padding": "12px", "textAlign": "left", "fontSize": "0.85rem"},
            sort_action="native"
        )
    ])

def render_risk_matrix_view():
    return html.Div([
        html.H3("STRATEGIC RISK & RESPONSE ARCHITECTURE", style={"fontWeight": "bold", "color": ACCENT_CYAN}),
        html.P("Operational threats matched strictly to their evidence-linked infrastructure mitigating paths.", style={"color": TEXT_READABLE, "fontSize": "0.9rem"}),
        html.Hr(style={"borderColor": "#2A3457"}),

        dbc.Row([
            dbc.Col(width=12, children=[
                html.Div(
                    style={"backgroundColor": "#232D4B", "padding": "20px", "borderRadius": "6px", "border": "1px solid #2A3457", "marginBottom": "25px"},
                    children=[
                        html.H5("🛡️ Dynamic Risk Infrastructure Playbook", style={"color": ACCENT_CYAN, "fontWeight": "bold"}),
                        html.P("Select a row in the compliance intelligence table below to review the corresponding tactical mitigation script.", style={"color": TEXT_LIGHT, "margin": "0", "fontSize": "0.85rem"})
                    ]
                )
            ])
        ]),

        dash_table.DataTable(
            id="interactive-risk-table",
            data=risk_matrix,
            columns=[
                {"name": "Identified Risk Matrix Target", "id": "Risk"},
                {"name": "Impact Level", "id": "Impact"},
                {"name": "Probability Matrix", "id": "Probability"},
                {"name": "Evidentiary Strength Class", "id": "Tier"}
            ],
            style_header={"backgroundColor": "#232D4B", "fontWeight": "bold", "color": TEXT_LIGHT, "border": "1px solid #2A3457"},
            style_cell={"backgroundColor": BG_CARD, "color": TEXT_LIGHT, "border": "1px solid #2A3457", "padding": "14px", "textAlign": "left", "fontSize": "0.85rem"},
            style_data_conditional=[
                {"if": {"column_id": "Impact", "filter_query": "{Impact} eq 'Critical'"}, "color": COLOR_CRIT, "fontWeight": "bold"},
                {"if": {"column_id": "Impact", "filter_query": "{Impact} eq 'High'"}, "color": COLOR_HIGH, "fontWeight": "bold"}
            ],
            row_selectable="single",
            selected_rows=[0]
        ),

        html.Div(id="risk-mitigation-overlay-panel", className="mt-4")
    ])

def render_intelligence_gaps_view():
    return html.Div([
        html.H3("REGULATORY UNCERTAINTIES & VERIFIED DATA GAPS INDEX", style={"fontWeight": "bold", "color": COLOR_HIGH}),
        html.P("Mandatory transparency index reporting legislative variables and market parameters omitted to protect from corporate liability.", style={"color": TEXT_READABLE, "fontSize": "0.9rem"}),
        html.Hr(style={"borderColor": "#2A3457"}),

        dbc.Row([
            dbc.Col(width=12, children=[
                html.Div(
                    style={"backgroundColor": "#311E26", "padding": "20px", "borderRadius": "6px", "border": f"1px solid {TEXT_MUTED}", "marginBottom": "25px"},
                    children=[
                        html.H5("🚫 BAN ON SYSTEMIC FABRICATION / ESTIMATIONS", style={"color": TEXT_LIGHT, "fontWeight": "bold"}),
                        html.P("In strict compliance with core architecture visualization rules, competitor financial metrics (revenues, valuations, exact headcounts) are entirely withheld from display below as no verified data fields exist in the source texts[cite: 203].", className="m-0 text-white-50", style={"fontSize": "0.85rem"})
                    ]
                )
            ])
        ]),

        dbc.Row(
            children=[
                dbc.Col(
                    width=6,
                    children=[
                        html.Div(
                            style={"backgroundColor": "#1A233A", "padding": "20px", "borderRadius": "6px", "border": "1px solid #2A3457", "height": "100%"},
                            children=[
                                html.H6(f"🚨 {gap['Parameter'].upper()}", style={"color": COLOR_HIGH, "fontWeight": "bold"}),
                                html.Div([
                                    html.Span("Jurisdiction Node: ", style={"color": TEXT_READABLE, "fontSize": "0.8rem"}),
                                    html.Span(gap["Jurisdiction"], style={"fontWeight": "600", "color": TEXT_LIGHT})
                                ], className="mb-1"),
                                html.Div([
                                    html.Span("System Status: ", style={"color": TEXT_READABLE, "fontSize": "0.8rem"}),
                                    # Fix 1: Safe badge syntax fix applied natively across gaps arrays
                                    dbc.Badge(gap["Status"], color="danger", className="ms-1 px-2 py-1", style={"fontSize": "0.75rem"})
                                ], className="mb-2"),
                                html.P(gap["Details"], style={"fontSize": "0.85rem", "lineHeight": "1.4", "color": TEXT_LIGHT, "margin": "0"})
                            ]
                        )
                    ],
                    className="mb-3"
                ) for gap in intelligence_gaps
            ]
        ),
        
        html.Div(
            style={"backgroundColor": BG_DARK, "padding": "20px", "borderRadius": "6px", "border": "1px solid #2A3457", "marginTop": "20px"},
            children=[
                html.H5("📋 Source Identification Catalogue Registry", style={"fontWeight": "bold", "fontSize": "1rem", "color": ACCENT_CYAN}),
                html.Ol([
                    html.Li("Saudi Arabia Personal Data Protection Law (PDPL): Royal Decree No. M/19, enacted Sept 14, 2023[cite: 212].", style={"fontSize": "0.8rem", "color": "rgba(255,255,255,0.7)"}),
                    html.Li("Oman Personal Data Protection Law (PDPL): Royal Decree No. 6/2022, expired Feb 5, 2026[cite: 219].", style={"fontSize": "0.8rem", "color": "rgba(255,255,255,0.7)"}),
                    html.Li("Kuwait Cloud Computing Regulatory Framework: Resolution No. 112 of 2021 (CITRA)[cite: 217].", style={"fontSize": "0.8rem", "color": "rgba(255,255,255,0.7)"}),
                    html.Li("DIFC Regulation 10 - AI and Automated Decision-Making Standard Framework[cite: 215].", style={"fontSize": "0.8rem", "color": "rgba(255,255,255,0.7)"})
                ], className="mt-2")
            ]
        )
    ])

# =============================================================================
# 4. MASTER ROUTER & SIDEBAR CONTROLLERS (WITH ROBUST FALLBACK HANDLING)
# =============================================================================

@app.callback(
    [Output("dashboard-viewport", "children"),
     Output("page-1-link", "active"),
     Output("page-2-link", "active"),
     Output("page-3-link", "active"),
     Output("page-4-link", "active"),
     Output("page-5-link", "active")],
    [Input("url", "pathname")]
)
def routing_switchboard_engine(pathname):
    if pathname == "/feasibility":
        return render_accessibility_heatmap_view(), False, True, False, False, False
    elif pathname == "/verticals":
        return render_vertical_appraisals_view(), False, False, True, False, False
    elif pathname == "/risks":
        return render_risk_matrix_view(), False, False, False, True, False
    elif pathname == "/gaps":
        return render_intelligence_gaps_view(), False, False, False, False, True
    elif pathname == "/control-tower":
        return render_compliance_control_tower(), True, False, False, False, False
    else:
        return render_compliance_control_tower(), True, False, False, False, False

@app.callback(
    Output("risk-mitigation-overlay-panel", "children"),
    [Input("interactive-risk-table", "selected_rows")],
    prevent_initial_call=True
)
def dynamic_risk_overlay_extractor(selected_rows):
    if not selected_rows:
        return html.Div("Select an active row above to investigate auditing targets.", className="text-muted small mt-2")
    
    selected_idx = selected_rows[0]
    row_data = risk_matrix[selected_idx]
    
    return html.Div(
        style={"backgroundColor": "#172237", "padding": "25px", "borderRadius": "6px", "border": f"2px solid {ACCENT_CYAN}"},
        children=[
            dbc.Badge("EVIDENCE-LINKED MITIGATION PATHWAY", color="success", className="mb-2"),
            html.H4(row_data["Risk"], style={"fontWeight": "bold", "color": TEXT_LIGHT}),
            html.P([html.Strong("Operational Mitigation Script: "), row_data["Mitigation"]], style={"fontSize": "1rem", "lineHeight": "1.5", "marginTop": "10px"}),
            html.Hr(style={"borderColor": "#2A3457"}),
            html.Span(f"Verification Confidence: {row_data['Tier']}", style={"fontSize": "0.8rem", "color": ACCENT_CYAN, "fontStyle": "italic"})
        ]
    )

if __name__ == "__main__":
    app.run(debug=True)
