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
    {"Event": "Horizon Operational Planning Window", "Date": "2026-12-31", "Status": "Active Target", "Tier": "[Tier E] Structured Inference"}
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
    {"Parameter": "SDAIA Adequacy Whitelist", "Jurisdiction": "Saudi Arabia (KSA)", "Status": "Unknown / Missing", "Details": "SDAIA has not yet published its official 'adequate countries' whitelist for cross-border data transfers."},
    {"Parameter": "Qatar Data Breach Notification Window", "Jurisdiction": "Qatar", "Status": "Publicly Unavailable", "Details": "The exact binding timeframe to report breaches under Law No. 13 of 2016 is unreleased within reviewed parameters."},
    {"Parameter": "Bahrain Explicit Statutory Notification Window", "Jurisdiction": "Bahrain", "Status": "Missing from Main Text", "Details": "Law No. 30 of 2018 does not explicitly prescribe a timeframe in the main text."},
    {"Parameter": "Global AI Hub Law Enactment Timeline", "Jurisdiction": "Saudi Arabia (KSA)", "Status": "Draft Status Only", "Details": "Final passage timeline of the draft Global AI Hub Law remains unknown."},
    {"Parameter": "Oman Article 39 TIA Parameters", "Jurisdiction": "Oman", "Status": "Publicly Unavailable", "Details": "Specific evaluation metrics for Transfer Impact Assessments under Article 39 are not detailed in the available text."},
    {"Parameter": "Competitor Revenue, Valuation & Headcounts", "Jurisdiction": "GCC Regional Entities", "Status": "No Verified Data Available", "Details": "Corporate financial metrics, valuations, and headcounts are completely unavailable for SGC, Verify Wise, Hazer, and SGS Oman."}
]

source_registry = [
    {"ID": "Ref 4", "Title": "Saudi Arabia Personal Data Protection Law (PDPL)", "Type": "Royal Decree No. M/19", "Authority": "SDAIA", "Tier": "Tier A"},
    {"ID": "Ref 5", "Title": "DIFC Regulation 10 - AI and Automated Decision-Making", "Type": "Algorithmic Standard", "Authority": "DIFC Authority", "Tier": "Tier A"},
    {"ID": "Ref 6", "Title": "Kuwait Cloud Computing Regulatory Framework", "Type": "Resolution No. 112 of 2021", "Authority": "CITRA", "Tier": "Tier A"},
    {"ID": "Ref 7", "Title": "Oman Personal Data Protection Law (PDPL)", "Type": "Royal Decree No. 6/2022", "Authority": "MTCIT", "Tier": "Tier A"},
    {"ID": "Ref 8", "Title": "UAE Federal Decree-Law No. 45 of 2021 on Personal Data Protection", "Type": "Federal Statutory Law", "Authority": "UAE Data Office", "Tier": "Tier A"},
    {"ID": "Ref 10", "Title": "Qatar Law No. (13) of 2016 on Protecting Personal Data Privacy", "Type": "Legislative Statute", "Authority": "CDP / NCGAA", "Tier": "Tier A"},
    {"ID": "Ref 11", "Title": "Central Bank of Bahrain (CBB) Rulebook", "Type": "Outsourcing & Cyber Modules", "Authority": "CBB Regulatory Database", "Tier": "Tier A"},
    {"ID": "Ref 12", "Title": "Saudi Essential Cybersecurity Controls (ECC-1:2018) & CCC", "Type": "Mandated Infrastructure Standard", "Authority": "NCA", "Tier": "Tier A"}
]

# =============================================================================
# 2. APP INITIALIZATION & STYLING DESIGN
# =============================================================================
app = dash.Dash(
    __name__, 
    external_stylesheets=[dbc.themes.BOOTSTRAP], 
    suppress_callback_exceptions=True,
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1.0"}]
)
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
                                dbc.Col(html.Span("🏛️", style={"fontSize": "1.75rem", "marginRight": "8px"})),
                                dbc.Col(dbc.NavbarBrand("GCC DATA SOVEREIGNTY SYSTEM", className="ms-1 header-title", style={"fontWeight": "bold", "letterSpacing": "0.5px", "color": TEXT_LIGHT, "fontSize": "1.1rem"})),
                            ],
                            align="center",
                            className="g-0",
                        ),
                        href="/control-tower",
                        style={"textDecoration": "none"},
                    ),
                    dbc.Badge("HORIZON 2026", color="danger", className="px-2 py-2 ms-auto", style={"fontWeight": "600", "borderRadius": "4px", "fontSize": "0.8rem"})
                ],
                fluid=True
            ),
            color=BG_CARD,
            dark=True,
            className="border-bottom border-secondary mb-3 shadow-sm py-2"
        ),

        dbc.Container(
            fluid=True,
            children=[
                dbc.Row([
                    # Sidebar Navigation Panel
                    dbc.Col(
                        xs={"size": 12, "order": "first"},
                        md={"size": 4, "order": "first"},
                        lg={"size": 3, "order": "first"},
                        className="mb-3",
                        children=[
                            html.Div(
                                style={"backgroundColor": BG_CARD, "padding": "15px", "borderRadius": "8px", "boxShadow": "0 4px 15px rgba(0,0,0,0.3)", "border": "1px solid #2A3457"},
                                children=[
                                    html.H5("SYSTEM CONTROLS", style={"fontWeight": "bold", "color": ACCENT_CYAN, "borderBottom": "2px solid #2A3457", "paddingBottom": "8px", "fontSize": "1.1rem"}),
                                    html.P("Select Target View:", style={"color": TEXT_LIGHT, "fontSize": "0.9rem", "marginTop": "12px", "fontWeight": "500"}),
                                    dbc.Nav(
                                        [
                                            dbc.NavLink("1. Compliance Control Tower", href="/control-tower", id="page-1-link", style={"color": TEXT_LIGHT, "padding": "10px", "borderRadius": "4px", "marginBottom": "4px", "fontSize": "0.85rem"}),
                                            dbc.NavLink("2. Accessibility Heatmap", href="/feasibility", id="page-2-link", style={"color": TEXT_LIGHT, "padding": "10px", "borderRadius": "4px", "marginBottom": "4px", "fontSize": "0.85rem"}),
                                            dbc.NavLink("3. Vertical Appraisals", href="/verticals", id="page-3-link", style={"color": TEXT_LIGHT, "padding": "10px", "borderRadius": "4px", "marginBottom": "4px", "fontSize": "0.85rem"}),
                                            dbc.NavLink("4. Strategic Risk Response", href="/risks", id="page-4-link", style={"color": TEXT_LIGHT, "padding": "10px", "borderRadius": "4px", "marginBottom": "4px", "fontSize": "0.85rem"}),
                                            dbc.NavLink("5. Integrity & Intelligence Gaps", href="/gaps", id="page-5-link", style={"color": TEXT_LIGHT, "padding": "10px", "borderRadius": "4px", "fontSize": "0.85rem"})
                                        ],
                                        vertical=True,
                                        pills=True,
                                        id="sidebar-navigation"
                                    ),
                                    html.Hr(style={"borderColor": "#2A3457", "marginTop": "20px"}),
                                    html.H6("GLOBAL EVIDENCE PARAMS", style={"fontWeight": "bold", "fontSize": "0.8rem", "color": ACCENT_CYAN}),
                                    html.Div([
                                        html.Div("👑 [Tier A] Statutory Decree", style={"fontSize": "0.7rem", "color": COLOR_OK, "marginBottom": "2px"}),
                                        html.Div("📋 [Tier B] Verified Release", style={"fontSize": "0.7rem", "color": ACCENT_CYAN, "marginBottom": "2px"}),
                                        html.Div("⚖️ [Tier E] Analyst Inference", style={"fontSize": "0.7rem", "color": COLOR_HIGH})
                                    ], className="mt-1", style={"lineHeight": "1.3"})
                                ]
                            )
                        ]
                    ),

                    # Main Dynamic Data Viewport Workspace
                    dbc.Col(
                        xs={"size": 12, "order": "last"},
                        md={"size": 8, "order": "last"},
                        lg={"size": 9, "order": "last"},
                        children=[
                            html.Div(id="dashboard-viewport", style={"backgroundColor": BG_CARD, "padding": "20px", "borderRadius": "8px", "boxShadow": "0 4px 15px rgba(0,0,0,0.3)", "border": "1px solid #2A3457", "minHeight": "75vh"})
                        ]
                    )
                ])
            ]
        ),
    ]
)

# =============================================================================
# 3. COMPONENT VIEW CONTROLLERS
# =============================================================================
def render_compliance_control_tower():
    fig_timeline = go.Figure()
    
    dates = ["2024-09-14", "2026-02-05", "2026-12-31"]
    labels = ["KSA PDPL<br>Expired", "Oman PDPL<br>Expired", "Horizon 2026<br>Boundary"]
    colors = [COLOR_CRIT, COLOR_CRIT, ACCENT_CYAN]
    
    fig_timeline.add_trace(go.Scatter(
        x=dates,
        y=[0, 0, 0],
        mode="markers+text",
        marker=dict(size=16, color=colors, symbol="diamond", line=dict(color=TEXT_LIGHT, width=1)),
        text=labels,
        textposition="top center",
        textfont=dict(color=TEXT_LIGHT, size=10, family="Segoe UI")
    ))
    
    fig_timeline.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=True, gridcolor="#2A3457", type="date", range=["2024-02-01", "2027-04-01"], tickfont=dict(size=9)),
        yaxis=dict(showgrid=False, showticklabels=False, range=[-0.4, 0.6]),
        margin=dict(l=15, r=15, t=20, b=20),
        height=180,
        autosize=True
    )

    return html.Div([
        # Executive Summary Panel (Required Dashboard Component)
        html.Div(style={"backgroundColor": "#131C38", "padding": "20px", "borderRadius": "8px", "border": "1px solid #2A3457", "marginBottom": "20px"}, children=[
            html.H5("EXECUTIVE SUMMARY PANEL", style={"fontWeight": "bold", "color": ACCENT_CYAN, "fontSize": "1rem", "letterSpacing": "0.5px"}),
            dbc.Row([
                dbc.Col(xs=12, sm=6, children=[
                    html.Div([html.Strong("Project Scope: ", style={"color": TEXT_READABLE}), html.Span("6 Target GCC Jurisdictions (UAE, KSA, Qatar, Bahrain, Kuwait, Oman)[cite: 1]")]),
                    html.Div([html.Strong("Temporal Focus: ", style={"color": TEXT_READABLE}), html.Span("Active through Horizon 2026[cite: 1]")])
                ], style={"fontSize": "0.85rem", "lineHeight": "1.6"}),
                dbc.Col(xs=12, sm=6, children=[
                    html.Div([html.Strong("Coverage Matrix: ", style={"color": TEXT_READABLE}), html.Span("Data Residency, Sovereignty Clouds, & AI Auditing Laws[cite: 1]")]),
                    html.Div([html.Strong("Confidence Classification: ", style={"color": TEXT_READABLE}), html.Span("Regulated Convergence Range (Moderate to High)[cite: 1]")])
                ], style={"fontSize": "0.85rem", "lineHeight": "1.6"})
            ])
        ]),

        html.H4("COMPLIANCE CONTROL TOWER", style={"fontWeight": "bold", "color": ACCENT_CYAN}),
        html.P("Active administrative enforcement monitoring and balance-sheet exposure values.", style={"color": TEXT_READABLE, "fontSize": "0.85rem"}),
        html.Hr(style={"borderColor": "#2A3457", "marginTop": "10px", "marginBottom": "15px"}),
        
        dbc.Row([
            dbc.Col(xs=12, sm=6, md=4, className="mb-3", children=[
                html.Div(style={"backgroundColor": "#232D4B", "padding": "15px", "borderRadius": "6px", "borderLeft": f"5px solid {COLOR_CRIT}"}, children=[
                    html.H6("MAX STATUTORY FINES: KSA", style={"color": TEXT_READABLE, "fontSize": "0.75rem", "margin": "0"}),
                    html.H3("SAR 5.0M", style={"fontWeight": "bold", "color": TEXT_LIGHT, "marginTop": "4px", "fontSize": "1.4rem"}),
                    html.Span("[Verified Fact] Royal Decree M/19[cite: 1]", style={"fontSize": "0.65rem", "color": COLOR_OK})
                ])
            ]),
            dbc.Col(xs=12, sm=6, md=4, className="mb-3", children=[
                html.Div(style={"backgroundColor": "#232D4B", "padding": "15px", "borderRadius": "6px", "borderLeft": f"5px solid {COLOR_CRIT}"}, children=[
                    html.H6("MAX STATUTORY FINES: QATAR", style={"color": TEXT_READABLE, "fontSize": "0.75rem", "margin": "0"}),
                    html.H3("QAR 5.0M", style={"fontWeight": "bold", "color": TEXT_LIGHT, "marginTop": "4px", "fontSize": "1.4rem"}),
                    html.Span("[Verified Fact] Privacy Law No.13[cite: 1]", style={"fontSize": "0.65rem", "color": COLOR_OK})
                ])
            ]),
            dbc.Col(xs=12, sm=12, md=4, className="mb-3", children=[
                html.Div(style={"backgroundColor": "#232D4B", "padding": "15px", "borderRadius": "6px", "borderLeft": f"5px solid {COLOR_HIGH}"}, children=[
                    html.H6(enforcement_data["Metric"].upper(), style={"color": TEXT_READABLE, "fontSize": "0.75rem", "margin": "0"}),
                    html.H3(f"{enforcement_data['Value']} Decisions", style={"fontWeight": "bold", "color": TEXT_LIGHT, "marginTop": "4px", "fontSize": "1.4rem"}),
                    html.Span(enforcement_data["Tier"] + "[cite: 1]", style={"fontSize": "0.65rem", "color": ACCENT_CYAN})
                ])
            ]),
        ]),
        
        html.Div(style={"backgroundColor": "#131C38", "padding": "10px", "borderRadius": "6px", "marginBottom": "20px", "border": "1px solid #2A3457"}, children=[
            html.Div("Statutory Enforcement Milestone Timeline [Verified Fact]", style={"color": TEXT_LIGHT, "fontSize": "0.9rem", "fontWeight": "600", "paddingLeft": "5px", "paddingBottom": "5px"}),
            dcc.Graph(figure=fig_timeline, config={"displayModeBar": False}, style={"width": "100%"})
        ]),

        html.H6("Active Penalty Boundary Threshold Frameworks", style={"fontWeight": "600", "fontSize": "0.95rem", "color": TEXT_LIGHT, "marginBottom": "10px"}),
        html.Div(style={"overflowX": "auto", "borderRadius": "6px", "border": "1px solid #2A3457"}, children=[
            dash_table.DataTable(
                data=penalty_data,
                columns=[{"name": i, "id": i} for i in ["Country", "Cap", "Authority", "Tier"]],
                style_header={"backgroundColor": "#232D4B", "fontWeight": "bold", "color": TEXT_LIGHT, "border": "1px solid #2A3457", "fontSize": "0.8rem"},
                style_cell={"backgroundColor": BG_CARD, "color": TEXT_LIGHT, "border": "1px solid #2A3457", "padding": "8px", "textAlign": "left", "fontSize": "0.75rem", "minWidth": "100px"}
            )
        ])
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
        labels={"Score": "Accessibility Tier Weight"},
        template="plotly_dark"
    )
    fig_bar.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(tickvals=[1, 2, 3], ticktext=["Low", "Moderate", "High"], tickfont=dict(size=9)),
        xaxis=dict(showgrid=False, tickfont=dict(size=9), title=None),
        margin=dict(l=10, r=10, t=15, b=10),
        height=240,
        showlegend=False,
        autosize=True
    )

    return html.Div([
        html.H4("REGIONAL ACCESSIBILITY & FEASIBILITY", style={"fontWeight": "bold", "color": ACCENT_CYAN}),
        html.P("Geographic evaluation framework mapping core infrastructure nodes.", style={"color": TEXT_READABLE, "fontSize": "0.85rem"}),
        html.Div([
            html.Span("⚠️ ATTENTION: ", style={"color": COLOR_HIGH, "fontWeight": "bold", "fontSize": "0.75rem"}),
            html.Span("Accessibility Grades represent analytical syntheses derived from regulatory complexity burdens and observed infrastructure traits[cite: 1]. They are not direct measurements.", style={"fontSize": "0.75rem"})
        ], style={"backgroundColor": "#2C2230", "padding": "10px", "borderRadius": "4px", "border": "1px solid #5A3E2B", "marginBottom": "15px"}),
        
        html.Div(style={"backgroundColor": "#131C38", "padding": "10px", "borderRadius": "6px", "marginBottom": "20px", "border": "1px solid #2A3457"}, children=[
            html.Div("Market Entry Accessibility Grading Matrix [Tier E Analyst Inference]", style={"color": TEXT_LIGHT, "fontSize": "0.9rem", "fontWeight": "600", "paddingBottom": "5px"}),
            dcc.Graph(figure=fig_bar, config={"displayModeBar": False}, style={"width": "100%"})
        ]),

        html.H6("Systematic Feasibility Index & Data Routing Requirements", style={"fontWeight": "600", "fontSize": "0.95rem", "color": TEXT_LIGHT, "marginBottom": "10px"}),
        html.Div(style={"overflowX": "auto", "borderRadius": "6px", "border": "1px solid #2A3457"}, children=[
            dash_table.DataTable(
                data=feasibility_matrix,
                columns=[
                    {"name": "Country", "id": "Country"},
                    {"name": "Accessibility Grade", "id": "Accessibility"},
                    {"name": "Sovereign Cloud State", "id": "Sovereign_Cloud"},
                    {"name": "Primary Friction Point", "id": "Friction"},
                    {"name": "Recommended Deployment", "id": "Deployment"}
                ],
                style_header={"backgroundColor": "#232D4B", "fontWeight": "bold", "color": TEXT_LIGHT, "border": "1px solid #2A3457", "fontSize": "0.8rem"},
                style_cell={"backgroundColor": BG_CARD, "color": TEXT_LIGHT, "border": "1px solid #2A3457", "padding": "10px", "textAlign": "left", "fontSize": "0.75rem", "whiteSpace": "normal", "minWidth": "140px"},
                style_data_conditional=[
                    {"if": {"column_id": "Accessibility", "filter_query": "{Accessibility} eq 'High'"}, "color": COLOR_OK, "fontWeight": "bold"},
                    {"if": {"column_id": "Accessibility", "filter_query": "{Accessibility} eq 'Moderate'"}, "color": COLOR_HIGH, "fontWeight": "bold"},
                    {"if": {"column_id": "Accessibility", "filter_query": "{Accessibility} eq 'Low'"}, "color": COLOR_CRIT, "fontWeight": "bold"}
                ],
                page_size=6
            )
        ])
    ])

def render_vertical_appraisals_view():
    fig_bubble = go.Figure()
    
    positions = {
        "Banking & Finance": "top center",
        "Healthcare": "bottom center", 
        "Government & Defense": "top center",
        "Telecommunications": "top left"
    }
    
    sizes = {"Banking & Finance": 35, "Government & Defense": 28, "Telecommunications": 20, "Healthcare": 14}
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
            textfont=dict(color=TEXT_LIGHT, size=10, family="Segoe UI")
        ))

    # FIX: Corrected Title layout parameters to support modern syntax and prevent crashing
    fig_bubble.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title=dict(text="Hosting Restrictions", font=dict(size=11, color=TEXT_LIGHT)), gridcolor="#2A3457", range=[-0.7, 3.7], tickfont=dict(size=9)),
        yaxis=dict(title=dict(text="Transparency Overhead", font=dict(size=11, color=TEXT_LIGHT)), gridcolor="#2A3457", range=[-0.7, 3.7], tickfont=dict(size=9)),
        margin=dict(l=15, r=15, t=25, b=15),
        height=280,
        showlegend=False,
        autosize=True
    )

    return html.Div([
        html.H4("VERTICAL SECTOR VALUATION HIERARCHY", style={"fontWeight": "bold", "color": ACCENT_CYAN}),
        html.P("Priority ordering based strictly on sovereign restrictions and administrative overheads[cite: 1].", style={"color": TEXT_READABLE, "fontSize": "0.85rem"}),
        html.Hr(style={"borderColor": "#2A3457", "marginTop": "10px", "marginBottom": "15px"}),

        html.Div(style={"backgroundColor": "#131C38", "padding": "10px", "borderRadius": "6px", "marginBottom": "20px", "border": "1px solid #2A3457"}, children=[
            html.Div("Procurement Vector Map: Restrictions vs Overheads [Tier E]", style={"color": TEXT_LIGHT, "fontSize": "0.9rem", "fontWeight": "600", "paddingBottom": "5px"}),
            dcc.Graph(figure=fig_bubble, config={"displayModeBar": False}, style={"width": "100%"})
        ]),

        html.H6("Sector Valuation Priorities & Commercial Logic", style={"fontWeight": "600", "fontSize": "0.95rem", "color": TEXT_LIGHT, "marginBottom": "10px"}),
        html.Div(style={"overflowX": "auto", "borderRadius": "6px", "border": "1px solid #2A3457"}, children=[
            dash_table.DataTable(
                data=vertical_data,
                columns=[
                    {"name": "Priority Rank", "id": "Rank"},
                    {"name": "Vertical Target", "id": "Industry"},
                    {"name": "Sovereign Hosting Boundary", "id": "Hosting_Restrictions"},
                    {"name": "Algorithmic Transparency Overhead", "id": "Transparency_Overhead"},
                    {"name": "Commercial Rationale", "id": "Rationale"}
                ],
                style_header={"backgroundColor": "#232D4B", "fontWeight": "bold", "color": TEXT_LIGHT, "border": "1px solid #2A3457", "fontSize": "0.8rem"},
                style_cell={"backgroundColor": BG_CARD, "color": TEXT_LIGHT, "border": "1px solid #2A3457", "padding": "10px", "textAlign": "left", "fontSize": "0.75rem", "minWidth": "110px", "whiteSpace": "normal"},
                sort_action="native"
            )
        ])
    ])

def render_risk_matrix_view():
    return html.Div([
        html.H4("STRATEGIC RISK & RESPONSE ARCHITECTURE", style={"fontWeight": "bold", "color": ACCENT_CYAN}),
        html.P("Operational threats matched strictly to their evidence-linked infrastructure mitigating paths.", style={"color": TEXT_READABLE, "fontSize": "0.85rem"}),
        html.Hr(style={"borderColor": "#2A3457", "marginTop": "10px", "marginBottom": "15px"}),

        dbc.Row([
            dbc.Col(width=12, children=[
                html.Div(
                    style={"backgroundColor": "#232D4B", "padding": "15px", "borderRadius": "6px", "border": "1px solid #2A3457", "marginBottom": "15px"},
                    children=[
                        html.H5("🛡️ Dynamic Risk Infrastructure Playbook", style={"color": ACCENT_CYAN, "fontWeight": "bold", "fontSize": "1rem"}),
                        html.P("Select a row in the compliance intelligence table below to review the corresponding tactical mitigation script.", style={"color": TEXT_LIGHT, "margin": "0", "fontSize": "0.8rem"})
                    ]
                )
            ])
        ]),

        html.Div(style={"overflowX": "auto", "borderRadius": "6px", "border": "1px solid #2A3457"}, children=[
            dash_table.DataTable(
                id="interactive-risk-table",
                data=risk_matrix,
                columns=[
                    {"name": "Identified Risk Matrix Target", "id": "Risk"},
                    {"name": "Impact Level", "id": "Impact"},
                    {"name": "Probability Matrix", "id": "Probability"},
                    {"name": "Evidentiary Strength Class", "id": "Tier"}
                ],
                style_header={"backgroundColor": "#232D4B", "fontWeight": "bold", "color": TEXT_LIGHT, "border": "1px solid #2A3457", "fontSize": "0.8rem"},
                style_cell={"backgroundColor": BG_CARD, "color": TEXT_LIGHT, "border": "1px solid #2A3457", "padding": "12px", "textAlign": "left", "fontSize": "0.75rem", "minWidth": "120px"},
                style_data_conditional=[
                    {"if": {"column_id": "Impact", "filter_query": "{Impact} eq 'Critical'"}, "color": COLOR_CRIT, "fontWeight": "bold"},
                    {"if": {"column_id": "Impact", "filter_query": "{Impact} eq 'High'"}, "color": COLOR_HIGH, "fontWeight": "bold"}
                ],
                row_selectable="single",
                selected_rows=[0]
            )
        ]),

        html.Div(id="risk-mitigation-overlay-panel", className="mt-3")
    ])

def render_intelligence_gaps_view():
    return html.Div([
        html.H4("REGULATORY UNCERTAINTIES & DATA GAPS INDEX", style={"fontWeight": "bold", "color": COLOR_HIGH}),
        html.P("Omitted to protect from corporate liability.", style={"color": TEXT_READABLE, "fontSize": "0.85rem"}),
        html.Hr(style={"borderColor": "#2A3457", "marginTop": "10px", "marginBottom": "15px"}),

        dbc.Row([
            dbc.Col(width=12, children=[
                html.Div(
                    style={"backgroundColor": "#311E26", "padding": "15px", "borderRadius": "6px", "border": f"1px solid {TEXT_MUTED}", "marginBottom": "20px"},
                    children=[
                        html.H6("🚫 BAN ON SYSTEMIC FABRICATION / ESTIMATIONS", style={"color": TEXT_LIGHT, "fontWeight": "bold", "fontSize": "0.9rem"}),
                        html.P("In strict compliance with core architecture visualization rules, competitor financial metrics (revenues, valuations, exact headcounts) are entirely withheld from display below as no verified data fields exist in the source texts[cite: 1].", className="m-0 text-white-50", style={"fontSize": "0.75rem"})
                    ]
                )
            ])
        ]),

        dbc.Row(
            children=[
                dbc.Col(
                    xs=12, sm=12, md=6, className="mb-3",
                    children=[
                        html.Div(
                            style={"backgroundColor": "#1A233A", "padding": "15px", "borderRadius": "6px", "border": "1px solid #2A3457", "height": "100%"},
                            children=[
                                html.H6(f"🚨 {gap['Parameter'].upper()}", style={"color": COLOR_HIGH, "fontWeight": "bold", "fontSize": "0.85rem"}),
                                html.Div([
                                    html.Span("Jurisdiction: ", style={"color": TEXT_READABLE, "fontSize": "0.75rem"}),
                                    html.Span(gap["Jurisdiction"], style={"fontWeight": "600", "color": TEXT_LIGHT, "fontSize": "0.75rem"})
                                ], className="mb-1"),
                                html.Div([
                                    html.Span("System Status: ", style={"color": TEXT_READABLE, "fontSize": "0.75rem"}),
                                    dbc.Badge(gap["Status"], color="danger", className="ms-1 px-2 py-1", style={"fontSize": "0.65rem"})
                                ], className="mb-2"),
                                html.P(gap["Details"], style={"fontSize": "0.8rem", "lineHeight": "1.3", "color": TEXT_LIGHT, "margin": "0"})
                            ]
                        )
                    ]
                ) for gap in intelligence_gaps
            ]
        ),
        
        # Source Transparency Data Panel (Required Dashboard Component)
        html.Div(
            style={"backgroundColor": BG_DARK, "padding": "15px", "borderRadius": "6px", "border": "1px solid #2A3457", "marginTop": "15px"},
            children=[
                html.H5("📋 Data Source Panel & Evidence Transparency Registry", style={"fontWeight": "bold", "fontSize": "0.9rem", "color": ACCENT_CYAN}),
                html.P("Traceability ledger mapping primary and secondary source materials mapped to active visualization pipelines[cite: 1].", style={"fontSize": "0.75rem", "color": TEXT_READABLE}),
                html.Div(style={"overflowX": "auto"}, children=[
                    dash_table.DataTable(
                        data=source_registry,
                        columns=[{"name": i, "id": i} for i in ["ID", "Title", "Type", "Authority", "Tier"]],
                        style_header={"backgroundColor": "#232D4B", "fontWeight": "bold", "color": TEXT_LIGHT, "border": "1px solid #2A3457", "fontSize": "0.8rem"},
                        style_cell={"backgroundColor": BG_CARD, "color": TEXT_LIGHT, "border": "1px solid #2A3457", "padding": "8px", "textAlign": "left", "fontSize": "0.75rem", "minWidth": "100px", "whiteSpace": "normal"},
                        filter_action="native",
                        sort_action="native"
                    )
                ])
            ]
        )
    ])

# =============================================================================
# 4. MASTER ROUTER & SIDEBAR CONTROLLERS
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
    else:
        return render_compliance_control_tower(), True, False, False, False, False

@app.callback(
    Output("risk-mitigation-overlay-panel", "children"),
    [Input("interactive-risk-table", "selected_rows")],
    prevent_initial_call=True
)
def dynamic_risk_overlay_extractor(selected_rows):
    if not selected_rows:
        return html.Div("Select an active row above to investigate auditing targets.", className="text-muted small mt-2", style={"fontSize": "0.8rem"})
    
    selected_idx = selected_rows[0]
    row_data = risk_matrix[selected_idx]
    
    return html.Div(
        style={"backgroundColor": "#172237", "padding": "20px", "borderRadius": "6px", "border": f"2px solid {ACCENT_CYAN}"},
        children=[
            dbc.Badge("EVIDENCE-LINKED MITIGATION PATHWAY", color="success", className="mb-2", style={"fontSize": "0.7rem"}),
            html.H5(row_data["Risk"], style={"fontWeight": "bold", "color": TEXT_LIGHT, "fontSize": "1rem"}),
            html.P([html.Strong("Operational Mitigation Script: "), row_data["Mitigation"]], style={"fontSize": "0.85rem", "lineHeight": "1.4", "marginTop": "8px", "color": TEXT_LIGHT}),
            html.Hr(style={"borderColor": "#2A3457", "marginTop": "15px", "marginBottom": "10px"}),
            html.Span(f"Verification Confidence: {row_data['Tier']}", style={"fontSize": "0.7rem", "color": ACCENT_CYAN, "fontStyle": "italic"})
        ]
    )

if __name__ == "__main__":
    app.run(debug=True)
