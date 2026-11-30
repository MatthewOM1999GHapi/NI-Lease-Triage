import html as _html
import json
import os
import re
import statistics
from datetime import datetime
from typing import Literal

import streamlit as st
from pydantic import BaseModel, Field

st.set_page_config(page_title="NI Valuation Prep Workspace", page_icon="🏢", layout="wide")

# =========================================================
# DESIGN SYSTEM — every colour is a token on :root, so the brand palette
# (navy shell + one accent) can be swapped in one place.
# =========================================================
PALETTE = dict(
    navy="#181719", navy2="#2B2829", accent="#E2001A", accent2="#C72723",
    bg="#FFFAFA", card="#FFFFFF", ink="#181719", muted="#6F6A6B", line="#EEE5E3",
    high="#B42318", med="#EE9B27", low="#22A06B", catc="#8A94A6", up="#2F6FDB", down="#8B5CF6",
)
P = PALETTE

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Montserrat:wght@600;700;800&display=swap');
:root{
  --navy:%(navy)s; --navy2:%(navy2)s; --accent:%(accent)s; --accent2:%(accent2)s;
  --bg:%(bg)s; --card:%(card)s; --ink:%(ink)s; --muted:%(muted)s; --line:%(line)s;
  --high:%(high)s; --med:%(med)s; --low:%(low)s; --catc:%(catc)s; --up:%(up)s; --down:%(down)s;
  --radius:16px; --shadow:0 1px 2px rgba(16,34,64,.04),0 6px 24px rgba(16,34,64,.06);
}
html,body,[class*="css"],.stApp,.stMarkdown,button,input,textarea,select{font-family:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif}
.stApp{background:var(--bg)}
.block-container{padding-top:3.2rem;padding-bottom:3rem;max-width:1440px}
h1,h2,h3,h4,h5,.hero h1,.sec .tt,.kpi .v,.sb-name,.colh{font-family:'Montserrat','Inter',sans-serif!important}
h1,h2,h3,h4,h5{color:var(--ink);letter-spacing:-.01em}

/* ---------- sidebar (navy shell) ---------- */
section[data-testid="stSidebar"]{background:linear-gradient(180deg,var(--navy) 0%%,var(--navy2) 100%%)}
section[data-testid="stSidebar"] *{color:#E8EEF7}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *{color:rgba(232,238,247,.62)!important}
section[data-testid="stSidebar"] input{background:rgba(255,255,255,.08)!important;color:#fff!important;border-radius:10px}
section[data-testid="stSidebar"] [data-testid="stTextInputRootElement"],section[data-testid="stSidebar"] [data-baseweb="input"]{background:rgba(255,255,255,.08)!important;border:1px solid rgba(255,255,255,.14)!important;border-radius:10px}
section[data-testid="stSidebar"] [data-testid="stAlert"]{background:rgba(255,255,255,.06)!important;border:1px solid rgba(255,255,255,.1);border-radius:12px}
section[data-testid="stSidebar"] .stButton>button{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18)}
section[data-testid="stSidebar"] .stButton>button:hover{background:rgba(224,79,58,.25);border-color:var(--high)}
.sb-brand{display:flex;align-items:center;gap:.65rem;padding:.2rem 0 1rem;border-bottom:1px solid rgba(255,255,255,.1);margin-bottom:1rem}
.sb-logo{width:38px;height:38px;border-radius:11px;background:linear-gradient(135deg,var(--accent),var(--accent2));display:grid;place-items:center;font-size:1.15rem}
.sb-name{font-weight:800;font-size:1.02rem;line-height:1.1}
.sb-sub{font-size:.72rem;opacity:.6}
.sb-h{font-size:.68rem;text-transform:uppercase;letter-spacing:.12em;opacity:.55;font-weight:700;margin:.9rem 0 .4rem}
.sb-list{list-style:none;padding:0;margin:0}
.sb-list li{font-size:.8rem;padding:.32rem 0;display:flex;gap:.5rem;opacity:.88}
.sb-list li:before{content:"";width:6px;height:6px;border-radius:50%%;background:var(--accent2);margin-top:.45rem;flex:none}

/* ---------- hero ---------- */
.hero{position:relative;overflow:hidden;border-radius:22px;padding:1.6rem 1.8rem;margin-bottom:1.1rem;color:#fff;
  background:radial-gradient(90%% 130%% at 100%% 0%%,rgba(226,0,26,.38) 0%%,rgba(226,0,26,0) 55%%),linear-gradient(120deg,var(--navy) 0%%,var(--navy2) 100%%)}
.hero:after{content:"";position:absolute;right:-60px;bottom:-80px;width:280px;height:280px;border-radius:50%%;border:40px solid rgba(255,255,255,.05)}
.hero h1{color:#fff;font-size:1.75rem;font-weight:800;margin:0 0 .6rem;padding:0 0 .45rem;text-transform:uppercase;letter-spacing:.01em;border-bottom:2px solid var(--accent);display:inline-block}
.hero p{margin:0;opacity:.78;font-size:.92rem;max-width:760px}
.hero .chips{margin-top:1rem;display:flex;flex-wrap:wrap;gap:.45rem}
.glass{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.22);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);
  border-radius:999px;padding:.3rem .8rem;font-size:.75rem;font-weight:600;color:#fff;display:inline-flex;align-items:center;gap:.4rem}
.dot{width:7px;height:7px;border-radius:50%%;display:inline-block}

/* ---------- tabs as segmented pills ---------- */
.stTabs [role="tablist"]{gap:.35rem;background:var(--card);padding:.35rem;border-radius:14px;box-shadow:var(--shadow);width:fit-content;max-width:100%%;border:none!important}
.stTabs [data-testid="stTab"]{border-bottom:none!important;box-shadow:none!important}
.stTabs [data-testid="stTab"],.stTabs [data-baseweb="tab"]{height:auto;padding:.55rem 1.15rem;border-radius:10px;font-weight:700;color:var(--muted);border:none!important;background:transparent}
.stTabs [data-testid="stTab"] p{font-weight:700;font-size:.92rem}
.stTabs [data-testid="stTab"][aria-selected="true"],.stTabs [aria-selected="true"]{background:var(--navy)!important;color:#fff!important;box-shadow:inset 0 -3px 0 var(--accent)!important}
.stTabs [aria-selected="true"] p{color:#fff!important}
.stTabs [role="tablist"]>*:not([data-testid="stTab"]):not([role="tab"]){display:none!important}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{display:none}
.stTabs [role="tabpanel"]{padding-top:1.1rem}

/* ---------- cards / containers ---------- */
[data-testid="stLayoutWrapper"]>[data-testid="stVerticalBlock"],div[data-testid="stVerticalBlockBorderWrapper"]{
  background:var(--card);border-radius:var(--radius)!important;border-color:var(--line)!important;box-shadow:var(--shadow)}
header[data-testid="stHeader"]{background:transparent}
[data-testid="stAppDeployButton"]{display:none}
[data-testid="stExpander"] details{background:var(--card);border:1px solid var(--line)!important;border-radius:14px!important;box-shadow:var(--shadow)}
[data-testid="stExpander"] summary{font-weight:700}
.sec{display:flex;align-items:center;gap:.7rem;margin:.2rem 0 .9rem;padding-bottom:.55rem;border-bottom:2px solid var(--accent2)}
.sec .n{width:30px;height:30px;border-radius:9px;background:rgba(226,0,26,.08);color:var(--accent);display:grid;place-items:center;font-weight:800;font-size:.85rem;flex:none}
.sec .tt{font-weight:800;font-size:1.02rem;color:var(--ink);line-height:1.15;text-transform:uppercase;letter-spacing:.02em}
.sec .ss{font-size:.78rem;color:var(--muted)}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:1rem 1.1rem;box-shadow:var(--shadow);height:100%%;margin-bottom:.6rem}
.kpi .t{font-size:.7rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);font-weight:700;display:flex;align-items:center;gap:.4rem}
.kpi .v{font-size:1.5rem;font-weight:800;line-height:1.25;color:var(--ink);margin-top:.25rem}
.kpi .s{font-size:.76rem;color:var(--muted);margin-top:.1rem}
.kpi.accent{border-top:3px solid var(--accent)}
.ref.s{background:var(--accent)!important}
.kpi .ic{width:26px;height:26px;border-radius:8px;display:grid;place-items:center;background:rgba(226,0,26,.07);font-size:.85rem}
.panel{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:1rem 1.15rem;box-shadow:var(--shadow);margin-bottom:.8rem;color:var(--ink)}
.panel .ph{margin:0 0 .45rem;font-weight:800;font-size:.78rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}
.panel p{margin:0;font-size:.88rem;line-height:1.5}
.note{border-radius:14px;padding:.8rem 1rem;font-size:.84rem;line-height:1.5;margin:.6rem 0;border:1px solid}
.note.warn{background:#FFF7EA;border-color:#F6D7A4;color:#7A4B07}
.note.info{background:#F7F3F2;border-color:#E6DCD9;color:#3B3638}
.note.danger{background:#FDEEEB;border-color:#F4C2B9;color:#8A2414}
.empty{text-align:center;padding:2.6rem 1.4rem;border:2px dashed var(--line);border-radius:var(--radius);color:var(--muted);background:rgba(255,255,255,.55)}
.empty .big{font-size:2rem}
.empty b{color:var(--ink)}

/* ---------- pills ---------- */
.pill{display:inline-flex;align-items:center;gap:.3rem;padding:.16rem .6rem;border-radius:999px;font-size:.7rem;font-weight:700;border:1px solid transparent;white-space:nowrap}
.risk-high,.cat-c{background:rgba(224,79,58,.1);color:var(--high);border-color:rgba(224,79,58,.28)}
.risk-medium,.cat-b{background:rgba(238,155,39,.12);color:#C2770C;border-color:rgba(238,155,39,.32)}
.risk-low,.cat-a,.good{background:rgba(34,160,107,.1);color:var(--low);border-color:rgba(34,160,107,.28)}
.cat-c{background:rgba(138,148,166,.14);color:#5B6578;border-color:rgba(138,148,166,.35)}
.adj-up{background:rgba(47,111,219,.1);color:var(--up);border-color:rgba(47,111,219,.28)}
.adj-down{background:rgba(139,92,246,.1);color:var(--down);border-color:rgba(139,92,246,.28)}
.adj-eq{background:rgba(138,148,166,.12);color:#5B6578;border-color:rgba(138,148,166,.3)}
.chip{display:inline-flex;align-items:center;gap:.35rem;background:var(--card);border:1px solid var(--line);border-radius:999px;padding:.22rem .7rem;font-size:.75rem;font-weight:600;color:var(--ink);margin:0 .3rem .35rem 0;text-decoration:none!important}
.chip.solid{background:rgba(226,0,26,.06);border-color:rgba(226,0,26,.28);color:var(--accent2)}
a.chip:hover{border-color:var(--accent);color:var(--accent)}

/* ---------- strengths vs risks board ---------- */
.colh{display:flex;align-items:center;justify-content:space-between;padding:.6rem .85rem;border-radius:12px;margin-bottom:.6rem;font-weight:800;font-size:.88rem}
.colh.good{background:rgba(34,160,107,.1);color:var(--low)}
.colh.bad{background:rgba(224,79,58,.09);color:var(--high)}
.colh .ct{background:#fff;border-radius:999px;padding:.05rem .55rem;font-size:.75rem}
.clause{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--line);border-radius:14px;padding:.85rem .95rem;margin-bottom:.65rem;box-shadow:var(--shadow);color:var(--ink)}
.clause.high{border-left-color:var(--high)} .clause.medium{border-left-color:var(--med)} .clause.low,.clause.strength{border-left-color:var(--low)}
.clause .hd{display:flex;align-items:center;justify-content:space-between;gap:.5rem;margin-bottom:.45rem;flex-wrap:wrap}
.clause .cat{font-weight:800;font-size:.86rem}
.clause blockquote{margin:.25rem 0 .45rem;padding:.45rem .7rem;border-left:3px solid var(--line);background:#F7F9FC;border-radius:0 8px 8px 0;font-size:.8rem;font-style:italic;color:#3A475C}
.clause .vb{font-size:.7rem;font-weight:700}
.clause .vb.ok{color:var(--low)} .clause .vb.no{color:#C2770C}
.clause .lbl{font-size:.66rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);font-weight:800;margin-top:.4rem}
.clause p{margin:.1rem 0 0;font-size:.83rem;line-height:1.45}
.clause details{margin-top:.45rem;font-size:.82rem}
.clause ul.why{margin:.1rem 0 0;padding-left:1.1rem;font-size:.84rem;line-height:1.45}
.clause ul.why li{margin:.15rem 0}
.clause ul.why li::marker{color:var(--low)}
.clause summary{cursor:pointer;font-weight:700;color:var(--accent);font-size:.78rem}
.legend{display:flex;flex-direction:column;gap:.35rem;font-size:.82rem;color:var(--ink);margin-top:.4rem}
.mini{font-weight:800;font-size:.7rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.legend div{display:flex;align-items:center;gap:.5rem}
.legend b{margin-left:auto}

/* ---------- tables ---------- */
.wrap{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:var(--radius);box-shadow:var(--shadow)}
table.mx{border-collapse:separate;border-spacing:0;width:100%%;font-size:.83rem;color:var(--ink)}
table.mx th{text-align:left;font-size:.68rem;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);font-weight:800;background:#F7F9FC;border-bottom:1px solid var(--line);padding:.7rem .75rem;white-space:nowrap}
table.mx th,table.mx td{border-left:none!important;border-right:none!important;border-top:none!important}
table.mx{margin:0!important}
.pc{display:flex;align-items:flex-start;gap:.55rem}.pc b{padding-top:.4rem}
table.mx td{border-bottom:1px solid var(--line);padding:.65rem .75rem;vertical-align:top}
table.mx tr:last-child td{border-bottom:none}
table.mx tbody tr:hover td{background:#F9FBFD}
table.mx tr.subj td{background:rgba(226,0,26,.04);font-weight:600}
table.mx small{color:var(--muted)}
.ref{display:inline-grid;place-items:center;min-width:32px;height:32px;padding:0 .35rem;border-radius:10px;background:var(--navy);color:#fff;font-weight:800;font-size:.75rem}
.ref.s{background:var(--accent)}
.num{font-variant-numeric:tabular-nums;white-space:nowrap}
.checks{list-style:none;padding:0;margin:0}
.checks li{display:flex;gap:.6rem;padding:.55rem 0;border-bottom:1px solid var(--line);font-size:.85rem;line-height:1.45;color:var(--ink)}
.checks li:last-child{border-bottom:none}
.checks li:before{content:"✓";flex:none;width:20px;height:20px;border-radius:6px;border:1.5px solid var(--accent);color:var(--accent);font-size:.7rem;font-weight:800;display:grid;place-items:center;margin-top:.1rem}
.checks.flags li:before{content:"!";border-color:var(--med);color:var(--med)}

/* ---------- controls ---------- */
.stButton>button,.stDownloadButton>button{border-radius:12px;font-weight:700;padding:.55rem 1rem}
.stButton>button[kind="primary"],button[data-testid="stBaseButton-primary"]{background:var(--ink);color:#fff;border:none;box-shadow:0 6px 16px rgba(24,23,25,.18)}
.stButton>button[kind="primary"]:hover,button[data-testid="stBaseButton-primary"]:hover{background:var(--accent);color:#fff}
[data-baseweb="select"]>div,[data-baseweb="input"],.stTextArea textarea,.stNumberInput input{border-radius:10px!important}
.stTextArea textarea{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.8rem}
@media (max-width:640px){.hero{padding:1.2rem}.hero h1{font-size:1.35rem}.kpi .v{font-size:1.25rem}}
</style>
""" % PALETTE
st.markdown(CSS, unsafe_allow_html=True)

RICS_REMINDER = (
    "**RICS Registered Valuer Verification Required:** this is an automated preliminary triage. All evidence, "
    "measurements, figures and legal interpretations must be verified against source documents and reviewed by a "
    "RICS Registered Valuer before use in any valuation or appraisal, in line with the RICS Red Book (Global Standards)."
)
CAUTION = (
    "DRAFT TRIAGE ONLY — requires physical inspection, full title/lease verification, "
    "and RICS Registered Valuer sign-off before adoption in any valuation."
)


def esc(x) -> str:
    return _html.escape(str(x))


def md_bold(s: str) -> str:
    """Escape text, then render **bold** markdown as <b>."""
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(s))


def card(title, value, sub="", icon="", accent=False):
    ic = f'<span class="ic">{icon}</span>' if icon else ""
    return (f'<div class="kpi{" accent" if accent else ""}"><div class="t">{ic}{esc(title)}</div>'
            f'<div class="v">{esc(value)}</div><div class="s">{esc(sub)}</div></div>')


def section(title, sub="", n=""):
    badge = f'<div class="n">{esc(n)}</div>' if n else ""
    st.markdown(f'<div class="sec">{badge}<div><div class="tt">{esc(title)}</div><div class="ss">{esc(sub)}</div></div></div>',
                unsafe_allow_html=True)


def note(text, kind="info"):
    st.markdown(f'<div class="note {kind}">{md_bold(text)}</div>', unsafe_allow_html=True)


def html(s):
    st.markdown(s, unsafe_allow_html=True)


def donut(values, labels, colors, centre, sub="Total", height=190):
    import plotly.graph_objects as go
    vals = values if sum(values) else [1]
    cols = colors if sum(values) else [P["line"]]
    fig = go.Figure(go.Pie(values=vals, labels=labels if sum(values) else [""], hole=.74, sort=False, direction="clockwise",
                           marker=dict(colors=cols, line=dict(color="#fff", width=3)), textinfo="none",
                           hoverinfo="label+value" if sum(values) else "skip"))
    fig.update_layout(showlegend=False, margin=dict(l=0, r=0, t=0, b=0), height=height,
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Inter, sans-serif", color=P["ink"]),
                      annotations=[dict(text=f"<b style='font-size:30px'>{centre}</b><br><span style='font-size:12px;color:{P['muted']}'>{sub}</span>",
                                        showarrow=False, x=.5, y=.5)])
    return fig


def legend(items):
    return '<div class="legend">' + "".join(
        f'<div><span class="dot" style="background:{c}"></span>{esc(l)}<b>{v}</b></div>' for l, v, c in items) + "</div>"


def plot(fig):
    st.plotly_chart(fig, config={"displayModeBar": False}, width="stretch")


def gbp(x, dp=0):
    return f"£{x:,.{dp}f}"


# =========================================================
# GEMINI HELPER (model fallback chain, structured output)
# =========================================================
def _models():
    chain = []
    pref = os.environ.get("GEMINI_MODEL", "").strip()
    if pref:
        chain.append(pref)
    chain += ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash"]
    return list(dict.fromkeys(chain))


def call_gemini(schema, system: str, prompt: str, api_key: str):
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    last = None
    for model in _models():
        try:
            r = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system,
                    response_mime_type="application/json",
                    response_schema=schema,
                    temperature=0.1,
                ),
            )
            if isinstance(getattr(r, "parsed", None), schema):
                return r.parsed, model
            raw = re.sub(r"^```(?:json)?|```$", "", (r.text or "").strip(), flags=re.M).strip()
            return schema(**json.loads(raw)), model
        except Exception as e:  # try next model
            last = e
    raise last


# =========================================================
# LOCAL PII / ENTITY REDACTOR
# =========================================================
def redact_sensitive_entities(text: str):
    redacted, log = text, []
    pc = r"\b[A-Z]{1,2}\d[A-Z\d]?\s*\d[A-Z]{2}\b"
    if re.search(pc, redacted):
        redacted = re.sub(pc, "[POSTCODE_REDACTED]", redacted)
        log.append("postcodes masked")

    company = r"\b[A-Z][\w&()\-]*(?:[ \t]+[\w&()\-]+){0,5}?[ \t]+(?:Ltd|Limited|PLC|plc|LLP)\b\.?"
    names = list(dict.fromkeys(m.group(0) for m in re.finditer(company, redacted)))
    mapping = {n: f"[ENTITY_{i}]" for i, n in enumerate(names, 1)}
    for n in sorted(mapping, key=len, reverse=True):
        redacted = redacted.replace(n, mapping[n])
    if names:
        log.append(f"{len(names)} corporate name(s) masked")

    suffix = r"(?:Road|Street|Square|Estate|Avenue|Lane|Park|Place)"
    mixed = rf"\b(?:\d+[A-Za-z]?|Unit[ \t]+\d+),?[ \t]+[A-Z][A-Za-z]*(?:[ \t]+[A-Z][A-Za-z]*){{0,3}}?[ \t]+{suffix}(?:[ \t]+(?:East|West|North|South))?\b"
    upper = r"\b(?:UNIT[ \t]+\d+,[ \t]+)?(?:[A-Z]{3,}[ \t]+){1,3}(?:ROAD|STREET|SQUARE|ESTATE|AVENUE|LANE|PARK|PLACE)(?:[ \t]+(?:EAST|WEST|NORTH|SOUTH))?\b"
    changed = False
    for pat in (mixed, upper):
        if re.search(pat, redacted):
            redacted = re.sub(pat, "[PROPERTY_ADDRESS_REDACTED]", redacted)
            changed = True
    if changed:
        log.append("street/unit addresses masked")
    return redacted, log


# =========================================================
# TAB 1 — LEASE RISK TRIAGE
# =========================================================
Category = Literal[
    "Term & Break Options", "Rent Review Mechanism", "Repairing Obligations",
    "Service Charge & Caps", "Alienation & User Clause", "Incentives & Side Letters",
]


class ClauseRisk(BaseModel):
    category: Category
    risk_level: Literal["High", "Medium", "Low"]
    source_quote: str = Field(description="Exact verbatim snippet from the input text, or 'Not stated in extract'")
    valuation_impact: str = Field(description="How this affects ERV, net operating income, WAULT, capex deductions, or yield")
    surveyor_verification_question: str = Field(description="Specific due-diligence question a chartered surveyor must verify")


class LeaseStrength(BaseModel):
    category: Category
    source_quote: str = Field(description="Exact verbatim snippet from the input text that evidences the favourable term")
    why_favourable: str = Field(description="Why this term supports income security, value or liquidity for an investor/landlord")


class LeaseTriageReport(BaseModel):
    sector_detected: str
    headline_summary: str
    wault_and_income_note: str
    net_effective_rent_note: str
    strengths: list[LeaseStrength] = Field(description="Favourable / investor-positive lease terms evidenced in the text")
    risk_items: list[ClauseRisk]
    overall_valuation_caution: str


SECTORS = ["Industrial / Logistics", "City Centre Office", "High Street Retail", "Mixed-Use / Investment"]
PLACEHOLDER = "Select a sample NI lease extract..."
SAMPLE_LEASES = {
    PLACEHOLDER: ("", SECTORS[0]),
    "Sample 1: Belfast Industrial Unit (Duncrue / Mallusk)": (
        """HEADS OF TERMS & LEASE EXTRACT - UNIT 4, DUNCRUE INDUSTRIAL ESTATE, BELFAST BT3 9BP
Landlord: Lagan Harbour Developments Ltd
Tenant: Ulster Freight & Logistics (NI) Ltd
Demise: Detached warehouse of 18,500 sq ft GIA with concrete service yard.
Term: 10 years from 1 May 2024, governed by the Business Tenancies (Northern Ireland) Order 1996.
Break Option: Tenant-only option to determine on 1 May 2027 (Year 3) upon giving not less than 6 months' prior written notice, conditional upon payment of principal rent up to the break date and delivery of vacant possession. No break penalty payable.
Passing Rent: £129,500 per annum exclusive (£7.00 per sq ft), payable quarterly in advance.
Rent Review: Upward-only open market rent review at Year 5 (1 May 2029), assuming a willing landlord and willing tenant on a 5-year term, disregarding tenant's voluntary fit-out works.
Repairing Liability: Full Repairing and Insuring (FRI), save that the Tenant's obligation to put and keep the roof cladding and structural steelwork in repair shall be limited by reference to a photographic Schedule of Condition dated April 2024 (which notes extensive cut-edge corrosion to the south roof slope).
Alienation: Assignment of whole permitted with Landlord's consent (not to be unreasonably withheld), subject to an Authorised Guarantee Agreement (AGA). Subletting of part prohibited.""",
        "Industrial / Logistics",
    ),
    "Sample 2: Belfast City Centre Office Suite (Linen Quarter)": (
        """LEASE & SIDE LETTER SUMMARY - 3RD FLOOR, DONEGALL SQUARE EAST, BELFAST BT1 5HD
Landlord: Clarendon Commercial Properties PLC
Tenant: FinTech Advisory Solutions UK Ltd
Demise: 6,200 sq ft NIA Grade A open-plan office suite plus 4 basement car spaces.
Term: 5 years from 1 September 2025.
Passing Rent: Headline rent of £142,600 per annum (£23.00 per sq ft).
Side Letter Concession: By a personal side letter dated 28 August 2025, the Landlord granted the Tenant a 12-month rent-free period from term commencement, plus a £31,000 capital contribution toward partitioning works.
Rent Review: None during the 5-year term.
Service Charge: Tenant pays a fair proportion (18.4%) of building running costs, subject to an all-inclusive Service Charge Cap of £4.50 per sq ft per annum (£27,900), indexed annually to CPI capped at 3%. Note: Current building service charge budget is running at £6.15 per sq ft due to lift modernization and M&E energy costs.
User Clause: Restricted strictly to Class B1(a) financial and professional services offices.""",
        "City Centre Office",
    ),
    "Sample 3: High Street Retail Unit (Lisburn Road, Belfast)": (
        """EXTRACT OF LEASE - 412 LISBURN ROAD, BELFAST BT9 6GN
Landlord: Malone Retail Investments Ltd
Tenant: Artisan Roastery & Bakery (Belfast) Ltd
Demise: Ground floor retail unit (1,450 sq ft) and basement storage (400 sq ft).
Term: 15 years from 1 January 2021.
Passing Rent: £42,000 per annum exclusive.
Rent Review: 5-yearly upward-only open market rent review (next review 1 January 2026). Hypothetical lease assumptions require the unit to be valued as fully fitted-out for high-end cafe/bakery use including extraction plant installed by the Tenant at a cost of £65,000.
User Clause: Use permitted solely as an artisan coffee shop and bakery; general Class A1 retail use is expressly prohibited without Landlord's absolute discretion.
Repair & Insurance: Internal repairing only for the Tenant; Landlord responsible for structure and exterior, with no mechanism in the lease to recover structural roof repairs via service charge.""",
        "High Street Retail",
    ),
}
LEVEL_ORDER = {"High": 0, "Medium": 1, "Low": 2}


def _parse_date(s: str):
    try:
        return datetime.strptime(" ".join(s.split()), "%d %B %Y")
    except ValueError:
        return None


def _money(s: str) -> float:
    return float(s.replace(",", ""))


def wault_figures(text: str):
    """Numeric term data shared by the WAULT note and the KPI cards. None if the term can't be read."""
    m = re.search(r"Term:\s*(\d+)\s*years?\s*from\s*(\d{1,2}\s+[A-Za-z]+\s+\d{4})", text, re.I)
    if not m:
        return None
    years, start = int(m.group(1)), _parse_date(m.group(2))
    if not start:
        return dict(years=years, start=None)
    expiry, now = start.replace(year=start.year + years), datetime.now()
    b = re.search(r"(?:break|determine)[^\n]*?\bon\s+(\d{1,2}\s+[A-Za-z]+\s+\d{4})", text, re.I)
    brk = _parse_date(b.group(1)) if b else None
    return dict(years=years, start=start, expiry=expiry, unexpired=max((expiry - now).days / 365.25, 0),
                brk=brk, to_break=(brk - now).days / 365.25 if brk else None)


def _wault_note(text: str) -> str:
    w = wault_figures(text)
    if w is None:
        return "Could not extract the term from this text. Confirm commencement, expiry and any breaks before relying on a WAULT figure."
    years, start = w["years"], w["start"]
    if not start:
        return f"Term of {years} years identified but the start date could not be read — verify manually."
    note = f"Term of {years} years from {start:%d %B %Y} expires {w['expiry']:%d %B %Y} (c. {w['unexpired']:.1f} years unexpired from today)."
    brk, tb = w["brk"], w["to_break"]
    if brk:
        note += (f" A break on {brk:%d %B %Y} cuts the income-secure period to c. {tb:.1f} years: WAULT to break, not expiry, is the prudent basis."
                 if tb > 0 else f" A break date of {brk:%d %B %Y} appears to have passed — confirm whether it was exercised or lapsed.")
    return note


def ner_figures(text: str):
    """Headline vs net effective rent from the lease text. None if no incentives or figures can't be read."""
    rent = re.search(r"(?:Passing Rent|Headline rent|Rent)[^£\n]*£\s*([\d,]+)", text, re.I)
    term = re.search(r"Term:\s*(\d+)\s*years?", text, re.I)
    free = re.search(r"(\d+)[- ]month rent[- ]free", text, re.I)
    cap = re.search(r"£\s*([\d,]+)\s*capital contribution", text, re.I)
    if not (free or cap):
        return dict(status="none")
    if not (rent and term):
        return dict(status="unreadable")
    r, n = _money(rent.group(1)), int(term.group(1))
    f = int(free.group(1)) if free else 0
    c = _money(cap.group(1)) if cap else 0
    ner = (r * (n - f / 12) - c) / n
    return dict(status="ok", rent=r, term=n, free=f, cap=c, ner=ner, pct=(1 - ner / r) * 100)


def _ner_note(text: str) -> str:
    d = ner_figures(text)
    if d["status"] == "none":
        return "No rent-free period or capital contribution identified in the extract. Confirm there is no separate side letter or agreement for lease."
    if d["status"] == "unreadable":
        return "Incentives identified but headline rent or term could not be extracted — calculate net effective rent manually."
    r, n, f, c, ner = d["rent"], d["term"], d["free"], d["cap"], d["ner"]
    return (f"Headline rent £{r:,.0f} pa. After a {f}-month rent-free and £{c:,.0f} capital contribution spread over {n} years, "
            f"net effective rent is c. £{ner:,.0f} pa ({(1 - ner / r) * 100:.0f}% below headline). Valuing at headline without adjustment would overstate value.")


def _lease_rules(text: str):
    def brk(l): return "High" if re.search(r"tenant", l, re.I) else "Medium"

    def review(l):
        if re.search(r"fully fitted|installed by the tenant", l, re.I) and not re.search(r"disregard", l, re.I):
            return "High"
        if re.search(r"\bnone\b|no rent review", l, re.I):
            return "Medium"
        if re.search(r"upward[- ]only", l, re.I) and not re.search(r"assum|disregard", l, re.I):
            return "Low"
        return "Medium"

    def sc(l):
        return "High" if re.search(r"\bcap\b", text, re.I) and re.search(r"budget|running at|exceed", text, re.I) else "Medium"

    def repair(l):
        if re.search(r"schedule of condition|corrosion|no mechanism|not recover|defect", l, re.I):
            return "High"
        if re.search(r"internal repairing|internal only", l, re.I):
            return "Medium"
        return "Low" if re.search(r"full repairing|\bFRI\b", l, re.I) else "Medium"

    def user(l):
        return "High" if re.search(r"solely|strictly|expressly prohibited|absolute discretion", l, re.I) else "Medium"

    return [
        ("Term & Break Options", r"break option|option to determine|\bbreak\b", brk,
         "A break shortens the income-secure term. WAULT should be run to the break, and void/re-letting exposure pushes the equivalent yield out.",
         "Has break notice been served, or are renewal/re-gear talks under way? What are the break conditions and any penalty?"),
        ("Incentives & Side Letters", r"rent[- ]free|capital contribution|side letter|reverse premium|incentive", lambda l: "High",
         "Headline rent overstates net effective rent. The valuation should reflect unexpired incentives and any side-letter terms.",
         "Obtain every side letter / agreement for lease. Have the rent-free and contribution expired or been paid? Is headline or net effective rent the right capitalisation basis?"),
        ("Rent Review Mechanism", r"rent review", review,
         "Review assumptions and disregards drive reversionary ERV. Unusual assumptions or no review limit income growth.",
         "Are the review assumptions and disregards standard? Does passing rent sit above or below current ERV for comparable units?"),
        ("Service Charge & Caps", r"service charge", sc,
         "A cap below actual running costs creates landlord leakage that reduces net operating income and net yield.",
         "Obtain the latest service charge accounts and budget. How large is the shortfall against the cap, and is it recoverable?"),
        ("Repairing Obligations", r"repairing|repair|schedule of condition|\bFRI\b", repair,
         "Limited repair liability or non-recoverable structural costs may justify a capex deduction and reduce dilapidations recovery.",
         "Obtain the Schedule of Condition and a building surveyor's cost estimate for outstanding structural / roof works."),
        ("Alienation & User Clause", r"alienation|assign|sublet|subletting", lambda l: "Medium",
         "Restrictions on assignment and subletting limit tenant flexibility and the investment's liquidity on re-letting.",
         "Check covenant strength of tenant and any guarantor / AGA. Are restrictions typical for the local market?"),
        ("Alienation & User Clause", r"user clause|use permitted|restricted (strictly )?to|permitted use", user,
         "A narrow user clause shrinks the pool of future tenants, which widens the yield and lengthens void assumptions.",
         "Is the permitted use consistent with planning consent? How marketable is the unit for alternative uses?"),
    ]


# Favourable (investor-positive) terms: (category, pattern, why it helps, optional exclusion pattern on the same line)
STRENGTH_RULES = [
    ("Repairing Obligations", r"full repairing|\bFRI\b",
     "Full repairing & insuring basis: repair and insurance costs pass to the tenant, supporting a clean net income (check any Schedule of Condition carve-outs).", None),
    ("Rent Review Mechanism", r"upward[- ]only",
     "Upward-only review protects passing rent: income cannot fall at review.", None),
    ("Rent Review Mechanism", r"disregard",
     "Standard disregards (e.g. tenant's improvements) keep the review hypothesis market-facing and defensible.", None),
    ("Alienation & User Clause", r"authorised guarantee agreement|\bAGA\b",
     "AGA on assignment keeps the outgoing tenant liable, preserving covenant strength.", None),
    ("Alienation & User Clause", r"subletting of part prohibited|no subletting",
     "Prohibition on subletting part avoids fragmented occupation and multi-let management.", None),
    ("Service Charge & Caps", r"fair proportion",
     "Service charge recoverable from the tenant on a fair-proportion basis.", None),
    ("Term & Break Options", r"Term:\s*(1[0-9]|[2-9]\d)\s*years",
     "Long term certain (10+ years) supports WAULT and investment liquidity, subject to any break.", None),
    ("Incentives & Side Letters", r"personal side letter|\bpersonal\b",
     "Concession is personal to the original tenant, so it should fall away on assignment (confirm wording).", None),
    ("Term & Break Options", r"payment of principal rent|vacant possession",
     "Break is conditional (rent paid up / vacant possession), which gives the landlord some protection.", None),
]


def lease_strengths_offline(text: str):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    out, seen = [], set()
    has_break = re.search(r"break option|option to determine", text, re.I)
    for cat, pat, why, excl in STRENGTH_RULES:
        if has_break and why.startswith("Long term certain"):
            continue  # a break undermines term certainty; flagged as a risk instead
        for line in lines:
            if re.search(pat, line, re.I) and not (excl and re.search(excl, line, re.I)):
                if why not in seen:
                    out.append(LeaseStrength(category=cat, source_quote=line[:300], why_favourable=why))
                    seen.add(why)
                break
    return out


def analyze_lease_offline(text: str, sector: str) -> LeaseTriageReport:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    items = []
    for cat, pat, lvl, impact, q in _lease_rules(text):
        best, hits = None, 0
        for line in lines:
            h = len(re.findall(pat, line, re.I))
            if h > hits:
                best, hits = line, h
        if best:
            items.append(ClauseRisk(category=cat, risk_level=lvl(best), source_quote=best[:300],
                                    valuation_impact=impact, surveyor_verification_question=q))
    items.sort(key=lambda i: LEVEL_ORDER[i.risk_level])
    counts = {k: sum(1 for i in items if i.risk_level == k) for k in LEVEL_ORDER}
    highs = [i.category for i in items if i.risk_level == "High"]
    summary = (f"Rule-based scan flagged {counts['High']} high, {counts['Medium']} medium and {counts['Low']} low risk items. "
               + (f"Priority areas: {', '.join(highs)}." if highs else "No high-risk items detected by keyword rules.")
               ) if items else "No recognisable lease clauses were detected. Check the pasted text includes clause wording."
    return LeaseTriageReport(sector_detected=f"{sector} (Northern Ireland)", headline_summary=summary,
                             wault_and_income_note=_wault_note(text), net_effective_rent_note=_ner_note(text),
                             strengths=lease_strengths_offline(text), risk_items=items, overall_valuation_caution=CAUTION)


LEASE_SYSTEM = """
You are a Commercial Property Valuation & Lease Advisory Assistant operating in Northern Ireland (UK).
Analyze the provided commercial lease extract or Heads of Terms strictly from a valuation perspective.
RULES:
1. NEVER invent clauses, dates, or figures not present in the text.
2. Always quote the exact supporting phrase from the input text in 'source_quote'. If a topic is not covered, omit it or use 'Not stated in extract'.
3. Focus on valuation drivers: WAULT (to break vs expiry), net effective rent vs headline rent, service charge leakage/caps, repairing liabilities (FRI vs Schedule of Condition), rent-review assumptions/disregards.
4. Use Northern Ireland context (Business Tenancies (Northern Ireland) Order 1996), not the English Landlord & Tenant Act 1954.
5. Give practical, specific verification questions for a chartered surveyor.
6. Redacted placeholders such as [ENTITY_1] are intentional; do not comment on them.
7. Use today's date (provided) to compute unexpired term.
8. overall_valuation_caution must say this is draft triage requiring RICS Registered Valuer sign-off.
9. strengths: list the investor-favourable terms actually evidenced in the text (e.g. FRI repairing basis, upward-only
   review, AGA on assignment, long unexpired term, recoverable service charge, personal concessions), each with an exact
   verbatim source_quote and a one-sentence why_favourable. Never invent strengths; return an empty list if none.
"""


def _norm(s: str) -> str:
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", s).strip().lower()


def quote_verified(quote: str, source: str):
    if quote.strip().lower().startswith("not stated"):
        return None
    segs = [s.strip(" \"'") for s in re.split(r"\.{3}|…", quote) if s.strip(" \"'")]
    src = _norm(source)
    return bool(segs) and all(_norm(s) in src for s in segs)


def lease_markdown(report: LeaseTriageReport, source_text: str, sector: str, engine: str) -> str:
    lines = [
        "## Part A — Lease & Rent-Review Risk Triage", f"**Sector:** {sector} | **Engine:** {engine}", "",
        "### Executive Summary", report.headline_summary, "",
        f"- **WAULT & Term Security:** {report.wault_and_income_note}",
        f"- **Net Effective Rent & Incentives:** {report.net_effective_rent_note}", "", "### Strengths (favourable terms)",
    ]
    for s in report.strengths:
        lines.append(f"- **{s.category}:** {s.why_favourable} — *\"{s.source_quote}\"*")
    if not report.strengths:
        lines.append("- None identified in the extract.")
    lines += ["", "### Clause-by-Clause Risk Log"]
    for it in report.risk_items:
        v = quote_verified(it.source_quote, source_text)
        tag = "" if v is None else (" ✅ verified in text" if v else " ⚠️ not found verbatim — check")
        lines += [f"#### [{it.risk_level.upper()}] {it.category}", f"- **Lease text:** *\"{it.source_quote}\"*{tag}",
                  f"- **Valuation impact:** {it.valuation_impact}", f"- **Verification action:** {it.surveyor_verification_question}", ""]
    return "\n".join(lines)


# =========================================================
# TAB 2 — COMPARABLE EVIDENCE & APPRAISAL PREP
# =========================================================
ASSET_CLASSES = ["Retail", "Office", "Residential & Development Land", "Specialist & Industrial"]
Basis = Literal["Completed letting", "Agreed terms / under offer", "Asking / quoting", "Market commentary"]
Similarity = Literal["Direct", "Adjacent / indirect"]


class Comp(BaseModel):
    ref: str
    description: str = Field(description="Location, type and specification")
    area_sqft: float = Field(description="Area in sq ft; 0 if not stated")
    headline_rent_pa: float = Field(description="Headline rent £ per annum; 0 if not stated")
    term_years: float = Field(description="Term certain in years (to first break if earlier); 0 if not stated")
    rent_free_months: float
    capital_contribution: float = Field(description="Landlord capital contribution in £")
    basis: Basis
    similarity: Similarity
    date: str = Field(description="Transaction / quoting date, e.g. 'Sep 2026'")
    zone_a_psf: float = Field(description="Zone A £/sq ft if stated (retail), else 0")
    notes: str
    adjustment_hint: Literal["+", "-", "="] = Field(description="Location/specification adjustment of THIS comp to reflect the SUBJECT: + adjust up, - adjust down")
    adjustment_reason: str


class CompExtraction(BaseModel):
    subject: Comp
    comps: list[Comp]
    market_flags: list[str]
    verification_questions: list[str]


CLASS_CHECKS = {
    "Retail": [
        "Confirm ITZA / Zone A measurement basis for the subject and every comp so Zone A £/sq ft is like-for-like.",
        "Identify turnover-linked rents: adopt base rent only unless turnover is evidenced and the top-up is reliable.",
        "Obtain current NAV and rate poundage from Land & Property Services (LPS) / the council and test occupancy cost and service charge affordability.",
        "Confirm permitted use against the Planning (Use Classes) Order (Northern Ireland) 2015 and any user restrictions in the lease.",
    ],
    "Office": [
        "Separate car parking from office rent (£ per space) so office-only £/sq ft is comparable.",
        "Check EPC ratings and energy-efficiency requirements in Northern Ireland (these differ from England's MEES regime) and price refurbishment capex for E–G rated space.",
        "For flex / serviced comps confirm strip-out, reinstatement and dilapidations liabilities.",
        "Verify incentives (rent-free, capital contributions, breaks) directly with the agents or tenants.",
    ],
    "Residential & Development Land": [
        "Investment units: reconcile gross to net yield (voids, management, repairs, insurance, service charge leakage).",
        "Development land: prepare a residual appraisal (GDV, build cost, fees, finance, profit on GDV, abnormals) with sensitivities.",
        "Check planning status and conditions via the Planning Portal NI / council, plus developer contributions.",
        "Confirm NI Water capacity (e.g. Wastewater Impact Assessment), drainage/flood constraints and abnormal ground costs.",
    ],
    "Specialist & Industrial": [
        "Compare eaves height, yard depth/ratio, loading doors, floor loading and power supply with each comp.",
        "Leisure/specialist: obtain 3 years' accounts to establish Fair Maintainable Operating Profit (FMOP) before applying the profits method.",
        "Test trading potential against alternative use value and confirm licensing and planning use class.",
        "Check contamination, specialist plant and any special purchaser assumptions.",
    ],
}

SAMPLE_COMPS = {
    "Select a sample NI comparable pack...": ("", "Retail"),
    "Pack 1: Belfast / Lisburn Retail (Lisburn Road ITZA)": (
        """# ROLE | Ref | Description | Sq ft | Headline rent pa | Term yrs | Rent-free months | Capital contribution | Basis | Similarity | Date | Zone A £psf | Notes
SUBJECT | S1 | Ground floor retail, Lisburn Road Belfast, 22 ft frontage | 1,650 | 0 | 0 | 0 | 0 | n/a | Direct | Nov 2026 | 0 | Subject unit, A1 retail, 1,650 sq ft ITZA basis
COMP | C1 | Adjacent unit Lisburn Road Belfast, cafe use | 1,400 | 38,500 | 10 | 3 | 0 | Completed letting | Direct | Oct 2026 | 62 | Turnover-linked top-up of 7% above base; tenant fit-out contribution nil
COMP | C2 | High street unit, Bow Street Lisburn | 1,800 | 32,400 | 5 | 0 | 0 | Completed letting | Adjacent | Jun 2026 | 45 | Secondary pitch to subject; service charge nil
COMP | C3 | Belfast city centre prime pitch, Royal Avenue | 2,200 | 88,000 | 10 | 6 | 20,000 | Completed letting | Adjacent | Jan 2026 | 100 | Prime core pitch, much higher footfall than subject
COMP | C4 | Retail park unit, Lisburn (overall rate) | 10,000 | 125,000 | 15 | 12 | 0 | Completed letting | Adjacent | Mar 2026 | 0 | Overall £/sq ft basis; service charge £2.10 psf; turnover rent flag
COMP | C5 | Lisburn Road vacant unit quoting | 1,500 | 45,000 | 10 | 0 | 0 | Asking / quoting | Direct | Nov 2026 | 68 | Quoting only; no tenant identified
COMP | C6 | Belfast suburban retail background commentary | 0 | 0 | 0 | 0 | 0 | Market commentary | Adjacent | Q3 2026 | 0 | Agent research: suburban Zone A £55-£70 psf""",
        "Retail",
    ),
    "Pack 2: Belfast Office (CBD Grade A vs suburban vs flex)": (
        """# ROLE | Ref | Description | Sq ft | Headline rent pa | Term yrs | Rent-free months | Capital contribution | Basis | Similarity | Date | Zone A £psf | Notes
SUBJECT | S1 | Grade A office, Linen Quarter Belfast (CBD) | 5,000 | 0 | 0 | 0 | 0 | n/a | Direct | Nov 2026 | 0 | EPC B; 6 car spaces available at separate licence
COMP | C1 | Grade A office, Adelaide Street CBD | 4,200 | 99,750 | 5 | 6 | 0 | Completed letting | Direct | Sep 2026 | 0 | EPC B; 2 car spaces included in rent
COMP | C2 | Grade A office, CBD larger floor | 9,800 | 215,600 | 10 | 12 | 40,000 | Completed letting | Direct | Jun 2026 | 0 | EPC B; heavy incentive package
COMP | C3 | Suburban business park office, Belfast outskirts | 3,800 | 47,500 | 5 | 3 | 0 | Completed letting | Adjacent | Mar 2026 | 0 | EPC D; free parking 1:250 sq ft
COMP | C4 | Grade A office CBD asking | 5,500 | 143,000 | 5 | 0 | 0 | Asking / quoting | Direct | Nov 2026 | 0 | Quoting only; EPC B; incentives usually negotiated
COMP | C5 | Serviced flex office, strip-out liability | 3,000 | 66,000 | 2 | 0 | 0 | Completed letting | Adjacent | Aug 2025 | 0 | EPC E; flex operator; strip-out on exit
COMP | C6 | Belfast CBD prime background commentary | 0 | 0 | 0 | 0 | 0 | Market commentary | Adjacent | Q3 2026 | 0 | Agent research: prime headline quoting £25-£27 psf""",
        "Office",
    ),
    "Pack 3: Mallusk / Newtownabbey Industrial & Logistics": (
        """# ROLE | Ref | Description | Sq ft | Headline rent pa | Term yrs | Rent-free months | Capital contribution | Basis | Similarity | Date | Zone A £psf | Notes
SUBJECT | S1 | Detached warehouse, Mallusk Belfast, 8 m eaves | 25,000 | 0 | 0 | 0 | 0 | n/a | Direct | Nov 2026 | 0 | 8 m eaves; 6 dock level doors; yard c. 40% of site
COMP | C1 | Warehouse Mallusk, 8 m eaves | 22,000 | 143,000 | 10 | 3 | 0 | Completed letting | Direct | Sep 2026 | 0 | 8 m eaves; 5 dock doors; good yard
COMP | C2 | Distribution unit Newtownabbey | 40,000 | 260,000 | 15 | 6 | 0 | Completed letting | Direct | Jun 2026 | 0 | 9 m eaves; 10 dock doors; larger quantum
COMP | C3 | Industrial unit Duncrue Belfast Harbour | 15,000 | 108,750 | 10 | 0 | 0 | Completed letting | Adjacent | Feb 2026 | 0 | 6 m eaves; tight yard; port-adjacent
COMP | C4 | Distribution unit Craigavon | 60,000 | 330,000 | 10 | 9 | 0 | Completed letting | Adjacent | Apr 2025 | 0 | 10 m eaves; outer location; historic deal
COMP | C5 | Warehouse Mallusk quoting | 20,000 | 170,000 | 10 | 0 | 0 | Asking / quoting | Direct | Nov 2026 | 0 | 8 m eaves; quoting only""",
        "Specialist & Industrial",
    ),
}
COMP_FORMAT_HELP = (
    "**Offline format (one line each, `|` separated):**  \n"
    "`ROLE | Ref | Description | Sq ft | Headline rent pa | Term yrs | Rent-free months | Capital contribution | Basis | Similarity | Date | Zone A £psf | Notes`  \n"
    "ROLE = SUBJECT or COMP. Basis = Completed letting / Agreed terms / Asking / Market commentary. Similarity = Direct or Adjacent. "
    "With a Gemini key, free-text evidence (emails, agent schedules) is also accepted."
)


# ---- deterministic calculators -------------------------------------------------
def net_effective_pa(rent: float, term: float, rf_months: float, cap: float) -> float:
    if term <= 0:
        return rent
    free_years = min(rf_months / 12, term)
    return (rent * (term - free_years) - cap) / term


def months_ago(date_str: str):
    s = date_str.strip()
    for fmt in ("%b %Y", "%B %Y", "%d %B %Y", "%d %b %Y", "%Y"):
        try:
            d = datetime.strptime(s, fmt)
            now = datetime.now()
            return (now.year - d.year) * 12 + now.month - d.month
        except ValueError:
            continue
    m = re.match(r"Q([1-4])\s*(\d{4})", s, re.I)
    if m:
        return (datetime.now().year - int(m.group(2))) * 12 + datetime.now().month - int(m.group(1)) * 3
    return None


def rics_category(c: Comp):
    """Deterministic RICS comparable hierarchy tagging."""
    if c.basis == "Market commentary" or c.area_sqft <= 0 or c.headline_rent_pa <= 0:
        return "C", "Background market data (no transaction detail)"
    if c.basis == "Asking / quoting":
        return "B", "Asking/quoting evidence — not an achieved rent"
    if c.basis == "Agreed terms / under offer":
        return "B", "Agreed terms not yet completed"
    age = months_ago(c.date)
    if age is not None and age > 12:
        return "B", f"Historic deal ({age} months old) — needs time adjustment"
    if c.similarity != "Direct":
        return "B", "Completed but adjacent/indirect — needs adjustment"
    return "A", "Direct completed transaction"


def _epc(text: str):
    m = re.search(r"epc\s*(?:rating\s*)?([a-g])\b", text, re.I)
    return ord(m.group(1).upper()) if m else None


def _eaves(text: str):
    m = re.search(r"(\d+(?:\.\d+)?)\s*m\s*eaves|eaves[^0-9]{0,12}(\d+(?:\.\d+)?)\s*m", text, re.I)
    return float(m.group(1) or m.group(2)) if m else None


def infer_hint(subject: Comp, c: Comp):
    """Offline heuristic for location/spec adjustment direction (surveyor must confirm)."""
    s, t = f"{subject.description} {subject.notes}".lower(), f"{c.description} {c.notes}".lower()
    ups = downs = 0
    why = []
    weak = ("suburban", "business park", "flex", "serviced", "secondary")
    if "grade a" in s and "grade a" not in t:
        ups += 1; why.append("comp lower specification than the Grade A subject")
    if "grade a" in t and "grade a" not in s:
        downs += 1; why.append("comp higher specification than subject")
    if any(w in t for w in weak) and not any(w in s for w in weak):
        ups += 1; why.append("secondary/suburban/flex comp vs stronger subject")
    es, et = _epc(s), _epc(t)
    if es and et and et != es:
        if et > es: ups += 1; why.append("comp has weaker EPC")
        else: downs += 1; why.append("comp has stronger EPC")
    vs, vt = _eaves(s), _eaves(t)
    if vs and vt and vs != vt:
        if vt < vs: ups += 1; why.append(f"comp eaves {vt:g} m lower than subject {vs:g} m")
        else: downs += 1; why.append(f"comp eaves {vt:g} m higher than subject {vs:g} m")
    if "prime" in t and "prime" not in s:
        downs += 1; why.append("prime pitch/location superior to subject")
    if "secondary pitch" in t:
        ups += 1; why.append("weaker pitch than subject")
    if "retail park" in t and "retail park" not in s:
        why.append("overall £/sq ft retail park basis — not like-for-like with Zone A")
    hint = "+" if ups > downs else "-" if downs > ups else "="
    txt = "; ".join(why)
    return hint, (txt[:1].upper() + txt[1:] if txt else "")


def comp_adjustment(subject: Comp, c: Comp):
    if rics_category(c)[0] == "C":
        return "=", "Background data — not adjusted"
    ups = downs = 0
    why = []
    if c.adjustment_hint == "+": ups += 1
    if c.adjustment_hint == "-": downs += 1
    if c.adjustment_reason:
        why.append(c.adjustment_reason)
    if subject.area_sqft > 0 and c.area_sqft > 0:
        ratio = c.area_sqft / subject.area_sqft
        if ratio > 1.5: ups += 1; why.append("comp materially larger (quantum discount)")
        elif ratio < 0.67: downs += 1; why.append("comp materially smaller (small-unit premium)")
    if c.basis == "Asking / quoting":
        downs += 1; why.append("asking rent typically above achieved")
    age = months_ago(c.date)
    if c.basis == "Completed letting" and age is not None and age > 12:
        why.append("date adjustment needed (±)")
    d = "+" if ups > downs else "-" if downs > ups else "="
    return d, "; ".join(w for w in why if w) or "No adjustment indicated — confirm location/spec on inspection"


def comp_alerts(c: Comp, cls: str, ner: float):
    t = f"{c.description} {c.notes}".lower()
    a = []
    if c.headline_rent_pa > 0 and ner < c.headline_rent_pa * 0.95:
        a.append(f"Headline overstates net effective rent by {(1 - ner / c.headline_rent_pa) * 100:.0f}% — adopt net effective.")
    if c.basis == "Asking / quoting":
        a.append("Asking evidence only — do not treat as achieved rent.")
    if cls == "Retail":
        if "turnover" in t: a.append("Turnover rent element — adopt base rent only unless turnover is evidenced.")
        if "service charge" in t and not re.search(r"service charge\s*(nil|£?0\b)", t): a.append("Service charge noted — test affordability against NAV rates and occupancy cost.")
        if c.zone_a_psf == 0 and c.area_sqft > 0: a.append("Overall £/sq ft only (no Zone A) — not directly comparable with ITZA/Zone A evidence.")
    if cls == "Office":
        e = _epc(t)
        if e and e >= ord("E"): a.append(f"EPC {chr(e)} — energy-efficiency / refurbishment capex obsolescence risk.")
        if re.search(r"car space|parking|spaces", t) and "included" in t: a.append("Parking included in rent — separate office-only £/sq ft.")
        if re.search(r"flex|serviced|strip-out", t): a.append("Flex/serviced — strip-out and reinstatement liabilities.")
    if cls == "Specialist & Industrial":
        ev = _eaves(t)
        if ev and ev < 8: a.append(f"Eaves {ev:g} m below modern logistics norm — spec discount likely.")
        if "yard" in t and re.search(r"tight|limited", t): a.append("Constrained yard — adjust for HGV circulation.")
    return a


def analyse_comps(ext: CompExtraction, cls: str):
    rows = []
    for c in ext.comps:
        ner = net_effective_pa(c.headline_rent_pa, c.term_years, c.rent_free_months, c.capital_contribution)
        cat, cat_why = rics_category(c)
        adj, adj_why = comp_adjustment(ext.subject, c)
        has = c.area_sqft > 0 and c.headline_rent_pa > 0
        rows.append(dict(
            comp=c, ner_pa=ner, headline_psf=c.headline_rent_pa / c.area_sqft if has else None,
            ner_psf=ner / c.area_sqft if has else None, cat=cat, cat_why=cat_why, adj=adj, adj_why=adj_why,
            alerts=comp_alerts(c, cls, ner)))
    return rows


def _num(s: str) -> float:
    s = re.sub(r"[£,\s]|sq\s*ft|months?|years?|yrs?", "", s, flags=re.I)
    m = re.search(r"-?\d+(?:\.\d+)?", s)
    return float(m.group()) if m else 0.0


def parse_comp_table(text: str):
    subject, comps, errs = None, [], []
    for n, line in enumerate(text.splitlines(), 1):
        if "|" not in line or line.strip().startswith("#"):
            continue
        p = [x.strip() for x in line.split("|")]
        role = p[0].upper()
        if role not in ("SUBJECT", "COMP"):
            continue
        if len(p) < 11:
            errs.append(f"Line {n}: expected at least 11 columns, found {len(p)}.")
            continue
        p += [""] * (13 - len(p))
        b = p[8].lower()
        basis = ("Completed letting" if re.search(r"complet|let", b) else "Agreed terms / under offer" if re.search(r"agreed|offer", b)
                 else "Asking / quoting" if re.search(r"ask|quot", b) else "Market commentary" if re.search(r"comment|background|market", b) else "Completed letting")
        if role == "SUBJECT":
            basis = "Completed letting"
        c = Comp(ref=p[1] or f"C{n}", description=p[2], area_sqft=_num(p[3]), headline_rent_pa=_num(p[4]), term_years=_num(p[5]),
                 rent_free_months=_num(p[6]), capital_contribution=_num(p[7]), basis=basis,
                 similarity="Direct" if re.search(r"direct", p[9], re.I) else "Adjacent / indirect", date=p[10],
                 zone_a_psf=_num(p[11]), notes=p[12], adjustment_hint="=", adjustment_reason="")
        if role == "SUBJECT":
            subject = c
        else:
            comps.append(c)
    if not comps:
        return None, errs or ["No COMP lines found."]
    if subject is None:
        subject = Comp(ref="S1", description="Subject not specified", area_sqft=0, headline_rent_pa=0, term_years=0, rent_free_months=0,
                       capital_contribution=0, basis="Completed letting", similarity="Direct", date="", zone_a_psf=0, notes="",
                       adjustment_hint="=", adjustment_reason="")
    for c in comps:
        c.adjustment_hint, c.adjustment_reason = infer_hint(subject, c)
    return CompExtraction(subject=subject, comps=comps, market_flags=[], verification_questions=[]), errs


COMP_SYSTEM = """
You are a Northern Ireland commercial property comparable-evidence analyst supporting a RICS Registered Valuer.
Extract the subject asset and every comparable from the evidence text into the schema.
RULES:
1. NEVER invent figures. If a value is not stated use 0 (numbers) or "" (text).
2. headline_rent_pa is total £ per annum (convert £ per sq ft x area only if both are stated). term_years is term certain, to the first break if earlier.
3. basis: 'Completed letting' only for completed transactions; asking/quoting rents are 'Asking / quoting'; agreed but unsigned are 'Agreed terms / under offer'; agent commentary is 'Market commentary'.
4. similarity: 'Direct' if same sub-market and use/specification; otherwise 'Adjacent / indirect'.
5. adjustment_hint: judge only location/specification differences of each comp relative to the SUBJECT ('+' adjust comp rent up, '-' down, '=' none) and explain briefly in adjustment_reason. Do not adjust for size, date or incentives (computed separately).
6. market_flags: 3-6 short risk flags specific to the asset class (e.g. Retail: ITZA/Zone A vs overall rate, turnover rents, LPS NAV rates and service charge affordability; Office: Grade A vs suburban vs flex, car parking separation, EPC/capex obsolescence; Residential & Development: gross-to-net yield leakage, residual/GDV, planning, NI Water constraints; Specialist & Industrial: eaves height, yard ratio, loading doors, FMOP profits method).
7. verification_questions: 3-5 specific checks for the Registered Valuer. Use Northern Ireland context (LPS, Business Tenancies (NI) Order 1996, NI Planning), not England-only rules.
8. Redacted placeholders such as [ENTITY_1] are intentional.
"""


# ---- rendering helpers ----------------------------------------------------------
ADJ_PILL = {"+": ("adj-up", "▲ Adjust up"), "-": ("adj-down", "▼ Adjust down"), "=": ("adj-eq", "= Neutral")}


def matrix_html(subject: Comp, rows) -> str:
    head = ["Ref", "Location / type", "Size (sq ft)", "Headline £/sq ft", "Net eff. £/sq ft", "RICS cat.", "Adj.", "Reasoning"]
    h = '<div class="wrap"><table class="mx"><thead><tr>' + "".join(f"<th>{x}</th>" for x in head) + "</tr></thead><tbody>"
    h += (f'<tr class="subj"><td><span class="ref s">{esc(subject.ref)}</span></td><td>{esc(subject.description)}<br><small>Subject asset</small></td>'
          f'<td class="num">{subject.area_sqft:,.0f}</td><td>—</td><td>—</td><td>—</td><td>—</td><td><small>Benchmark for adjustments</small></td></tr>')
    for r in rows:
        c = r["comp"]
        cls, label = ADJ_PILL[r["adj"]]
        hp = gbp(r["headline_psf"], 2) if r["headline_psf"] else "n/a"
        np_ = gbp(r["ner_psf"], 2) if r["ner_psf"] else "n/a"
        h += (f'<tr><td><span class="ref">{esc(c.ref)}</span></td><td>{esc(c.description)}<br><small>{esc(c.date)} · {esc(c.basis)}</small></td>'
              f'<td class="num">{c.area_sqft:,.0f}</td><td class="num">{hp}</td><td class="num"><b>{np_}</b></td>'
              f'<td><span class="pill cat-{r["cat"].lower()}">Cat {r["cat"]}</span></td>'
              f'<td><span class="pill {cls}">{label}</span></td><td><small>{esc(r["adj_why"])}</small></td></tr>')
    return h + "</tbody></table></div>"


def scout_table_html(rows) -> str:
    head = ["Property", "Location", "Area (sq ft)", "Quoting rent pa", "Asking price", "£/sq ft", "Spec notes", "Evidence", "Source"]
    h = '<div class="wrap"><table class="mx"><thead><tr>' + "".join(f"<th>{x}</th>" for x in head) + "</tr></thead><tbody>"
    for i, r in enumerate(rows, 1):
        area = f"{r['area']:,.0f}" if r["area"] else "n/a"
        h += (f'<tr><td><div class="pc"><span class="ref">C{i}</span><b>{esc(r["property"])}</b></div></td><td>{esc(r["location"])}</td>'
              f'<td class="num">{area}</td>'
              f'<td class="num">{gbp(r["rent"]) if r["rent"] else "n/a"}</td><td class="num">{gbp(r["price"]) if r["price"] else "n/a"}</td>'
              f'<td class="num"><b>{"£%.2f" % r["psf"] if r["psf"] else "n/a"}</b></td><td><small>{esc(r["spec"])}</small></td>'
              f'<td><span class="pill cat-b">Cat B</span></td><td><small>{esc(r["source"])}</small></td></tr>')
    return h + "</tbody></table></div>"


def strength_html(category, quote, source, reasons):
    """One card per lease clause, listing every favourable point it evidences."""
    v = quote_verified(quote, source)
    vb = "" if v is None else ('<span class="vb ok">✓ Verified in text</span>' if v else '<span class="vb no">⚠ Not found verbatim — check</span>')
    pts = "".join(f"<li>{esc(r)}</li>" for r in reasons)
    return (f'<div class="clause strength"><div class="hd"><span class="cat">{esc(category)}</span><span class="pill good">✓ Strength</span></div>'
            f'<ul class="why">{pts}</ul><details><summary>Lease wording</summary><blockquote>“{esc(quote)}”</blockquote>{vb}</details></div>')


def clause_html(kind, category, quote, source, body_label, body, check=None):
    """kind: high / medium / low / strength."""
    pill = {"high": ("risk-high", "High risk"), "medium": ("risk-medium", "Medium risk"),
            "low": ("risk-low", "Low risk"), "strength": ("good", "✓ Strength")}[kind]
    v = quote_verified(quote, source)
    vb = "" if v is None else ('<span class="vb ok">✓ Verified in text</span>' if v else '<span class="vb no">⚠ Not found verbatim — check</span>')
    h = (f'<div class="clause {kind}"><div class="hd"><span class="cat">{esc(category)}</span><span class="pill {pill[0]}">{pill[1]}</span></div>'
         f'<blockquote>“{esc(quote)}”</blockquote>{vb}<div class="lbl">{esc(body_label)}</div><p>{esc(body)}</p>')
    if check:
        h += f'<details><summary>Surveyor verification check</summary><p>{esc(check)}</p></details>'
    return h + "</div>"


def evidence_range(rows):
    for cats in (("A",), ("B",)):
        v = [r["ner_psf"] for r in rows if r["cat"] in cats and r["ner_psf"]]
        if v:
            return min(v), statistics.median(v), max(v), cats[0]
    return None


def comp_markdown(ext: CompExtraction, rows, cls: str, engine: str) -> str:
    lines = [
        "## Part B — Comparable Evidence & Appraisal Prep", f"**Asset class:** {cls} | **Engine:** {engine}", "",
        f"**Subject:** {ext.subject.description} ({ext.subject.area_sqft:,.0f} sq ft)", "",
        "| Ref | Location / type | Size | Headline £/sq ft | Net eff. £/sq ft | RICS cat. | Adj. | Reasoning |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        c = r["comp"]
        hp = f"{r['headline_psf']:.2f}" if r["headline_psf"] else "n/a"
        np_ = f"{r['ner_psf']:.2f}" if r["ner_psf"] else "n/a"
        lines.append(f"| {c.ref} | {c.description} | {c.area_sqft:,.0f} | {hp} | {np_} | {r['cat']} | {r['adj']} | {r['adj_why']} |")
    rg = evidence_range(rows)
    if rg:
        lines += ["", f"**Indicative net effective evidence range (Category {rg[3]}):** £{rg[0]:.2f} – £{rg[2]:.2f} per sq ft (median £{rg[1]:.2f}). "
                  "Not a valuation opinion."]
    lines += ["", "### Comparable Alerts"]
    for r in rows:
        for a in r["alerts"]:
            lines.append(f"- **{r['comp'].ref}:** {a}")
    lines += ["", "### Market Flags"] + [f"- {x}" for x in ext.market_flags]
    lines += ["", "### Registered Valuer Verification Checklist"] + [f"- [ ] {x}" for x in ext.verification_questions]
    return "\n".join(lines)


# =========================================================
# STEP A — CATEGORY B PUBLIC MARKET COMP SCOUT
# =========================================================
SCOUT_CLASSES = ["Retail", "Office", "Industrial / Warehouse", "Residential / Land", "Specialist / Leisure"]
DEAL_TYPES = ["To Let (Quoting Rents)", "Investment / For Sale"]
SCOUT_TO_STEP_B = {
    "Retail": "Retail", "Office": "Office", "Industrial / Warehouse": "Specialist & Industrial",
    "Residential / Land": "Residential & Development Land", "Specialist / Leisure": "Specialist & Industrial",
}
SCOUT_BANNER = (
    "**RICS governance:** public listings are **Category B (quoting / asking) evidence**. They are not achieved rents. "
    "Verify against completed deals (Category A) and confidential incentives (rent-free, capital contributions, breaks) before relying on them."
)
SCOUT_SYSTEM = """
You are a Northern Ireland commercial property market researcher supporting a RICS Registered Valuer.
Use Google Search to find CURRENT public listings in Northern Ireland that match the request. Preferred sources include
PropertyPal Commercial, LoopNet UK, McConnell, CBRE NI, Savills NI, Osborne King, Lisney and BRG Gibson Auctions.
RULES:
1. Return 3 to 5 comparables that you actually found. NEVER invent listings, figures or sources. Write n/a for any value the listing does not state.
2. Output ONLY a Markdown table with exactly these 8 columns, in this order, then nothing else except up to two short lines starting with "Note:":
| Property | Location | Floor area (sq ft) | Quoting rent pa (£) | Asking price (£) | £/sq ft | Spec notes | Source |
3. Use plain numbers in the numeric columns (e.g. 49500, not "£49.5k"). If only £/sq ft is quoted, multiply by the area for rent pa when the area is stated.
4. For investment / for-sale searches, put the asking price in 'Asking price' and any stated passing rent in 'Quoting rent pa'.
5. Source = the agent or site name (e.g. "PropertyPal", "McConnell"). These are quoting / asking figures only; do not describe them as achieved rents.
6. Use Northern Ireland terminology (LPS, NAV, Business Tenancies (NI) Order 1996) where relevant.
"""

# Synthetic, clearly-labelled offline sample comps: (property, location, sq ft, rent pa, price, spec)
SCOUT_FALLBACK = {
    "Retail": [
        ("Ground floor retail unit", "Lisburn Road, Belfast BT9", 1650, 49500, 650000, "Prime frontage; A1/A3 consent; fitted"),
        ("High street shop", "Bow Street, Lisburn BT28", 1800, 32400, 420000, "Secondary pitch; basement storage"),
        ("Retail unit with first floor", "Church Street, Ballymena BT43", 2200, 28600, 360000, "Corner unit; part vacant first floor"),
        ("Retail park unit", "Sprucefield, Lisburn BT27", 10000, 125000, 1650000, "Overall basis; service charge £2.10 psf; turnover rent flag"),
    ],
    "Office": [
        ("Grade A open-plan suite", "Linen Quarter, Belfast BT1", 4200, 99750, 1350000, "EPC B; 2 car spaces; raised floors"),
        ("Second floor office suite", "Great Victoria Street, Belfast BT2", 3000, 51000, 680000, "Grade B; EPC C; lift; no parking"),
        ("Business park office", "Dundonald, Belfast BT16", 3800, 47500, 640000, "Suburban business park; EPC D; free parking 1:250 sq ft"),
        ("Refurbished office floor", "Lisburn BT28", 2500, 35000, 470000, "EPC C; 10 car spaces; Cat A fit-out"),
    ],
    "Industrial / Warehouse": [
        ("Detached warehouse", "Mallusk, Newtownabbey BT36", 22000, 143000, 2100000, "8 m eaves; 5 dock doors; secure yard"),
        ("Distribution unit", "Newtownabbey BT36", 40000, 260000, 3900000, "9 m eaves; 10 dock doors; larger quantum"),
        ("Industrial unit", "Duncrue, Belfast BT3", 15000, 108750, 1500000, "6 m eaves; tight yard; port-adjacent"),
        ("Trade counter unit", "Boucher Road, Belfast BT12", 5000, 40000, 560000, "5.5 m eaves; showroom frontage"),
    ],
    "Residential / Land": [
        ("Block of 6 apartments (investment)", "Malone Road, Belfast BT9", 5400, 72000, 1050000, "Fully let; gross yield c. 6.9%; service charge leakage to check"),
        ("HMO investment", "Stranmillis, Belfast BT9", 3200, 48000, 690000, "Student let; 8 rooms; HMO licensing to confirm"),
        ("Residential development site", "Lisburn BT27", 0, 0, 1800000, "2.1 acres; outline planning for 28 units; NI Water capacity to confirm"),
        ("Edge-of-settlement land", "Newtownabbey BT36", 0, 0, 950000, "4 acres; zoned housing; abnormal ground costs likely"),
    ],
    "Specialist / Leisure": [
        ("Gym / leisure unit", "Boucher Road, Belfast BT12", 12000, 96000, 1300000, "Former fitness operator; high ceiling; FMOP needed"),
        ("Day nursery premises", "Lisburn BT28", 4500, 54000, 720000, "Purpose-built; registered childcare use; trading-based value"),
        ("Hotel (30 bedrooms)", "Antrim BT41", 0, 0, 2400000, "Trading hotel; accounts needed; profits method"),
        ("Car wash / forecourt site", "Newtownards BT23", 0, 0, 850000, "Trading site; FMOP; licence to confirm"),
    ],
}


def scout_fallback(p: dict):
    rows = []
    for prop, loc, area, rent, price, spec in SCOUT_FALLBACK[p["cls"]]:
        sale = p["deal"] == DEAL_TYPES[1]
        rows.append(dict(property=prop, location=loc, area=float(area), rent=float(rent),
                         price=float(price) if sale else 0.0, psf=(rent / area if area and rent else 0.0),
                         spec=spec, source="Offline sample (synthetic)"))
    return rows


def extract_grounding_links(resp):
    """Clickable source URLs from grounding metadata; safe if metadata is empty or missing."""
    links = []
    try:
        gm = resp.candidates[0].grounding_metadata
        for ch in (getattr(gm, "grounding_chunks", None) or []):
            w = getattr(ch, "web", None)
            uri = getattr(w, "uri", None) if w else None
            if uri:
                links.append((getattr(w, "title", None) or uri, uri))
    except Exception:
        pass
    return list(dict.fromkeys(links))


def scout_with_google_search(api_key: str, p: dict):
    """Google Search grounding. NOTE: no response_mime_type / schema here (not supported together with search)."""
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    prompt = (
        f"Today's date: {datetime.now():%d %B %Y}\n"
        f"Find current public Northern Ireland commercial property listings.\n"
        f"Asset class: {p['cls']}\nLocation / postcode: {p['loc']}\nSize band: {p['size']}\nDeal type: {p['deal']}\n"
        "Return the Markdown table as instructed."
    )
    last = None
    for model in _models():
        try:
            r = client.models.generate_content(
                model=model, contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SCOUT_SYSTEM,
                    tools=[types.Tool(google_search=types.GoogleSearch())],
                    temperature=0.2,
                ),
            )
            text = (r.text or "").strip()
            if not text:
                raise ValueError("empty response")
            return text, extract_grounding_links(r), model
        except Exception as e:
            last = e
    raise last


def parse_scout_table(text: str):
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 8 or cells[0].lower().startswith("property") or set(cells[0]) <= set("-: "):
            continue
        area, rent, price = _num(cells[2]), _num(cells[3]), _num(cells[4])
        psf = _num(cells[5]) or (rent / area if area and rent else 0.0)
        if not rent and psf and area:
            rent = psf * area
        rows.append(dict(property=cells[0], location=cells[1], area=area, rent=rent, price=price, psf=psf,
                         spec=cells[6], source=cells[7]))
    return rows


def scout_to_step_b_text(rows, p: dict) -> str:
    """Convert scouted comps into the pipe format the Step B analyser reads."""
    clean = lambda x: re.sub(r"\s+", " ", str(x).replace("|", "/")).strip()
    nums = [float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*", p["size"])]
    subj_area = sum(nums[:2]) / len(nums[:2]) if nums else 0
    date = datetime.now().strftime("%b %Y")
    lines = [
        "# ROLE | Ref | Description | Sq ft | Headline rent pa | Term yrs | Rent-free months | Capital contribution | Basis | Similarity | Date | Zone A £psf | Notes",
        f"SUBJECT | S1 | {clean(p['cls'])} subject, {clean(p['loc'])} | {subj_area:,.0f} | 0 | 0 | 0 | 0 | n/a | Direct | {date} | 0 | "
        "Subject from Comp Scout inputs — edit size, spec and EPC/eaves details",
    ]
    for i, r in enumerate(rows, 1):
        extra = [clean(r["spec"])]
        if r["price"]:
            extra.append(f"Asking price £{r['price']:,.0f}" + (f" (£{r['price'] / r['area']:,.0f}/sq ft)" if r["area"] else ""))
        extra.append(f"Source: {clean(r['source'])}")
        lines.append(
            f"COMP | C{i} | {clean(r['property'])}, {clean(r['location'])} | {r['area']:,.0f} | {r['rent']:,.0f} | 0 | 0 | 0 | "
            f"Asking / quoting | Direct | {date} | 0 | {' · '.join(extra)}")
    return "\n".join(lines)


def push_scout_to_step_b(rows, p: dict):
    st.session_state["c_text"] = scout_to_step_b_text(rows, p)
    st.session_state["c_class"] = SCOUT_TO_STEP_B[p["cls"]]
    st.session_state["c_sample"] = list(SAMPLE_COMPS)[0]
    for k in ("c_result", "c_sig"):
        st.session_state.pop(k, None)


# =========================================================
# SESSION STATE + CALLBACKS
# =========================================================
def _env_key() -> str:
    k = os.environ.get("GEMINI_API_KEY", "")
    if not k:
        try:
            k = st.secrets.get("GEMINI_API_KEY", "")
        except Exception:
            k = ""
    return k


MODE_AI, MODE_OFF = "Gemini AI analysis", "Offline rule-based mode (no API key)"
_k = _env_key()
for key, val in {"sample_choice": PLACEHOLDER, "lease_text": "", "sector": SECTORS[0], "api_key_input": _k,
                 "mode": MODE_AI if _k else MODE_OFF, "c_sample": list(SAMPLE_COMPS)[0], "c_text": "", "c_class": ASSET_CLASSES[0],
                 "s_class": SCOUT_CLASSES[0], "s_loc": "Belfast BT1", "s_size": "1,500 - 3,000 sq ft", "s_deal": DEAL_TYPES[0]}.items():
    st.session_state.setdefault(key, val)


def load_lease_sample():
    text, sector = SAMPLE_LEASES[st.session_state["sample_choice"]]
    st.session_state["lease_text"], st.session_state["sector"] = text, sector
    for k in ("last_report", "last_sig", "last_engine", "last_source", "last_sector"):
        st.session_state.pop(k, None)


def load_comp_sample():
    text, cls = SAMPLE_COMPS[st.session_state["c_sample"]]
    st.session_state["c_text"], st.session_state["c_class"] = text, cls
    for k in ("c_result", "c_sig"):
        st.session_state.pop(k, None)


def purge():
    st.session_state.clear()


# =========================================================
# SIDEBAR
# =========================================================
with st.sidebar:
    html('<div class="sb-brand"><div class="sb-logo">🏢</div><div><div class="sb-name">NI Valuation Prep</div>'
         '<div class="sb-sub">Valuer &amp; appraisals workspace</div></div></div>')
    html('<div class="sb-h">Data governance</div>')
    enable_redaction = st.toggle("Auto-redact client & property names", value=True,
                                 help="Masks company names, postcodes and street addresses locally before any text is sent to the AI model.")
    html('<ul class="sb-list"><li>Stateless session (no database)</li><li>Local entity masking before any API call</li>'
         '<li>Synthetic NI test cases only</li><li>Registered Valuer sign-off required</li></ul>')
    st.button("🗑️ Purge session data", width="stretch", on_click=purge)
    html('<div class="sb-h">Analysis engine</div>')
    st.radio("Mode", [MODE_AI, MODE_OFF], key="mode", label_visibility="collapsed")
    st.text_input("Gemini API key", type="password", key="api_key_input",
                  help="Or set GEMINI_API_KEY as an environment variable. Held for this session only.")
    if st.session_state["mode"] == MODE_AI and not st.session_state["api_key_input"]:
        st.warning("No API key — enter one, or switch to offline mode.")
    st.caption("Model order: " + " → ".join(_models()))

use_ai = st.session_state["mode"] == MODE_AI and bool(st.session_state["api_key_input"])

# =========================================================
# HERO
# =========================================================
_eng = ("Gemini AI", P["low"]) if use_ai else ("Offline rules", P["med"])
html(f'''<div class="hero"><h1>NI Valuation Prep Workspace</h1>
<p>Break lengthy leases down into strengths and graded risks, then gather Category B comparable evidence for the
RICS Red Book — early-stage triage to support a Registered Valuer.</p>
<div class="chips"><span class="glass"><span class="dot" style="background:{_eng[1]}"></span>Engine: {_eng[0]}</span>
<span class="glass"><span class="dot" style="background:{P['low'] if enable_redaction else P['high']}"></span>Redaction {"on" if enable_redaction else "off"}</span>
<span class="glass">📍 Northern Ireland context</span><span class="glass">📘 RICS Red Book aligned</span></div></div>''')

tab1, tab2 = st.tabs(["📄  Lease Analysis", "📊  Comparables · Category B"])

# =========================================================
# TAB 1 — LEASE ANALYSIS
# =========================================================
with tab1:
    c_in, c_out = st.columns([1, 1.55], gap="large")
    with c_in:
        with st.container(border=True):
            section("Lease / Heads of Terms", "Load a Northern Ireland test case or paste your own clauses", "1")
            st.selectbox("Load a pre-built Northern Ireland test case:", list(SAMPLE_LEASES), key="sample_choice", on_change=load_lease_sample)
            st.selectbox("Property sector:", SECTORS, key="sector")
            st.text_area("Paste anonymised lease clauses or Heads of Terms (editable):", key="lease_text", height=320,
                         placeholder="Paste a commercial lease extract, rent review clause, break option or Heads of Terms here...")
            raw, sector = st.session_state["lease_text"], st.session_state["sector"]
            if enable_redaction and raw.strip():
                processed, rlog = redact_sensitive_entities(raw)
                with st.expander("🔍 Preview redacted text sent to AI"):
                    st.success("Applied local masks: " + ", ".join(rlog)) if rlog else st.write("No sensitive entities detected.")
                    st.code(processed, language="text")
            else:
                processed = raw
            run_lease = st.button("⚡ Analyse lease", type="primary", width="stretch")
    sig1 = hash((processed, sector))

    with c_out:
        section("Strengths & risk breakdown", "What works in the investor's favour, and what needs pricing or verifying", "2")
        if run_lease:
            if not processed.strip():
                st.warning("Select a sample lease or paste lease text first.")
            else:
                engine = "Offline rule-based scan"
                with st.spinner("Extracting covenants and valuation sensitivities..."):
                    try:
                        if use_ai:
                            prompt = f"Today's date: {datetime.now():%d %B %Y}\nProperty Sector: {sector}\n\nLease / Heads of Terms Extract:\n{processed}"
                            rep, model = call_gemini(LeaseTriageReport, LEASE_SYSTEM, prompt, st.session_state["api_key_input"])
                            engine = f"Gemini ({model})"
                        else:
                            rep = analyze_lease_offline(processed, sector)
                    except Exception as e:
                        st.error(f"Gemini call failed: {e}. Showing the offline scan of YOUR text instead.")
                        rep, engine = analyze_lease_offline(processed, sector), "Offline rule-based scan (AI call failed)"
                st.session_state.update(last_report=rep, last_sig=sig1, last_engine=engine, last_source=processed, last_sector=sector)

        if "last_report" in st.session_state:
            rep = st.session_state["last_report"]
            src = st.session_state.get("last_source", processed)
            if st.session_state.get("last_sig") != sig1:
                note("The input has changed since this report was generated — click **Analyse lease** to refresh.", "info")
            html(f'<span class="chip solid">⚙️ {esc(st.session_state.get("last_engine"))}</span><span class="chip">🏷️ {esc(rep.sector_detected)}</span>')

            highs = [i for i in rep.risk_items if i.risk_level == "High"]
            meds = [i for i in rep.risk_items if i.risk_level == "Medium"]
            lows = [i for i in rep.risk_items if i.risk_level == "Low"]
            groups = {}  # strengths grouped by the lease clause that evidences them
            for s in rep.strengths:
                groups.setdefault(s.source_quote, (s.category, []))[1].append(s.why_favourable)
            n_good = len(groups) + len(lows)

            # ---- KPI row: balance donut + term + incentives
            k_d, k_ab = st.columns([1, 1.25])
            k_a, k_b = k_ab, k_ab
            with k_d:
                with st.container(border=True):
                    html('<div class="mini">Clause balance</div>')
                    plot(donut([n_good, len(meds), len(highs)], ["Strengths", "Medium risk", "High risk"],
                               [P["low"], P["med"], P["high"]], n_good + len(meds) + len(highs), "Clauses", height=150))
                    html(legend([("Strengths", n_good, P["low"]), ("Medium risk", len(meds), P["med"]), ("High risk", len(highs), P["high"])]))
            w = wault_figures(src)
            if w and w.get("start"):
                if w["to_break"] is not None and w["to_break"] > 0:
                    k_a.markdown(card("Income secure", f"{w['to_break']:.1f} yrs", f"to break · {w['unexpired']:.1f} yrs to expiry", "⏳", True), unsafe_allow_html=True)
                else:
                    k_a.markdown(card("Unexpired term", f"{w['unexpired']:.1f} yrs", f"to expiry {w['expiry']:%b %Y}", "⏳", True), unsafe_allow_html=True)
            else:
                k_a.markdown(card("Unexpired term", "n/a", "Term not readable — verify", "⏳", True), unsafe_allow_html=True)
            nf = ner_figures(src)
            if nf["status"] == "ok":
                k_b.markdown(card("Incentive leakage", f"−{nf['pct']:.0f}%", f"NER {gbp(nf['ner'])} vs {gbp(nf['rent'])} pa", "💷", True), unsafe_allow_html=True)
            else:
                k_b.markdown(card("Incentive leakage", "Nil" if nf["status"] == "none" else "Check",
                                  "No rent-free / contribution found" if nf["status"] == "none" else "Calculate manually", "💷", True), unsafe_allow_html=True)

            html(f'<div class="panel"><div class="ph">Executive summary</div><p>{esc(rep.headline_summary)}</p></div>')
            p1, p2 = st.columns(2)
            p1.markdown(f'<div class="panel"><div class="ph">⏳ WAULT & income security</div><p>{esc(rep.wault_and_income_note)}</p></div>', unsafe_allow_html=True)
            p2.markdown(f'<div class="panel"><div class="ph">💷 Net effective rent & incentives</div><p>{esc(rep.net_effective_rent_note)}</p></div>', unsafe_allow_html=True)

            # ---- strengths vs risks board
            b_good, b_bad = st.columns(2, gap="medium")
            with b_good:
                html(f'<div class="colh good"><span>✓ Strengths</span><span class="ct">{n_good}</span></div>')
                for q, (cat_, reasons) in groups.items():
                    html(strength_html(cat_, q, src, reasons))
                for it in lows:
                    html(clause_html("low", it.category, it.source_quote, src, "Valuation impact", it.valuation_impact, it.surveyor_verification_question))
                if not n_good:
                    html('<div class="empty" style="padding:1.2rem">No favourable terms evidenced in the extract.</div>')
            with b_bad:
                html(f'<div class="colh bad"><span>⚠ Risks to price or verify</span><span class="ct">{len(highs) + len(meds)}</span></div>')
                for it in highs + meds:
                    html(clause_html(it.risk_level.lower(), it.category, it.source_quote, src, "Valuation impact",
                                     it.valuation_impact, it.surveyor_verification_question))
                if not (highs or meds):
                    html('<div class="empty" style="padding:1.2rem">No medium or high risks flagged.</div>')

            note(rep.overall_valuation_caution, "warn")
            lease_note = ("# VALUATION & LEASE ADVISORY — PRELIMINARY RISK TRIAGE NOTE\n"
                          f"**Generated:** {datetime.now():%d %B %Y, %H:%M}\n\n> Automated preliminary triage only.\n\n"
                          + lease_markdown(rep, src, st.session_state.get("last_sector", sector), st.session_state.get("last_engine", "n/a"))
                          + "\n\n---\n" + RICS_REMINDER)
            st.download_button("📥 Download lease file note (.md)", lease_note, "NI_Lease_Triage_Note.md", "text/markdown", width="stretch")
        else:
            html('<div class="empty"><div class="big">📄</div><b>Ready when you are.</b><br>Pick a sample on the left (or paste your own lease text), '
                 'then click <b>Analyse lease</b> to see strengths vs graded risks, WAULT to break vs expiry, net effective rent '
                 'and a surveyor verification checklist.</div>')

# =========================================================
# TAB 2 — COMPARABLES
# =========================================================
with tab2:
    with st.container(border=True):
        section("Category B market scout", "Live search of public Northern Ireland listings — quoting / asking evidence. "
                "Search terms only: don't type client names or confidential details.", "A")
        sa, sb, sc_, sd = st.columns(4)
        sa.selectbox("Asset class", SCOUT_CLASSES, key="s_class")
        sb.text_input("NI location / postcode", key="s_loc", placeholder="e.g. Belfast BT1, Lisburn BT28, Mallusk / Newtownabbey")
        sc_.text_input("Size band (sq ft)", key="s_size", placeholder="e.g. 1,500 - 3,000 sq ft")
        sd.selectbox("Deal type", DEAL_TYPES, key="s_deal")
        note(SCOUT_BANNER, "warn")
        run_scout = st.button("🔍 Scout public NI comparables", type="primary", width="stretch")

        if run_scout:
            sp = dict(cls=st.session_state["s_class"], loc=st.session_state["s_loc"].strip() or "Belfast",
                      size=st.session_state["s_size"].strip(), deal=st.session_state["s_deal"])
            s_rows, s_raw, s_links, s_live, s_engine = [], "", [], False, ""
            with st.spinner("Searching public Northern Ireland sources..."):
                if use_ai:
                    try:
                        s_raw, s_links, s_model = scout_with_google_search(st.session_state["api_key_input"], sp)
                        s_rows = parse_scout_table(s_raw)
                        if s_rows:
                            s_live, s_engine = True, f"Gemini + Google Search ({s_model})"
                        else:
                            st.warning("The search returned results in an unexpected format — loading offline sample comps instead.")
                    except Exception as e:
                        st.error(f"Live search failed ({e}). Loading offline sample comps instead.")
                else:
                    st.info("Offline mode or no API key — loading pre-built NI Category B sample comps.")
                if not s_rows:
                    s_rows, s_links = scout_fallback(sp), []
                    s_engine = "Offline sample (synthetic, not live listings)"
            st.session_state["scout"] = dict(rows=s_rows, raw=s_raw, links=s_links, live=s_live, engine=s_engine, params=sp)
            push_scout_to_step_b(s_rows, sp)

        scout = st.session_state.get("scout")
        if scout:
            Pm = scout["params"]
            html(f'<span class="chip solid">⚙️ {esc(scout["engine"])}</span>' + "".join(
                f'<span class="chip">{esc(x)}</span>' for x in (Pm["cls"], Pm["loc"], Pm["size"], Pm["deal"]) if x))
            if not scout["live"]:
                note("Showing synthetic illustrative Category B comps — **not live listings**. Add a Gemini API key for live search.", "warn")
            html(scout_table_html(scout["rows"]))
            if scout["links"]:
                html('<div style="margin-top:.7rem"><b style="font-size:.8rem">Source links (Google Search grounding)</b><br>' + "".join(
                    f'<a class="chip" href="{esc(u)}" target="_blank" rel="noopener">🔗 {esc(t[:60])}</a>' for t, u in scout["links"][:10]) + "</div>")
            elif scout["live"]:
                st.caption("No grounding links were returned — verify each listing with the agent directly.")
            note(f"✅ {len(scout['rows'])} comparable(s) loaded into **Step B** below. Edit them if needed, then click **Run comparable analysis**.", "info")
            if scout["raw"] and scout["live"]:
                with st.expander("Raw search output"):
                    st.markdown(scout["raw"])

    st.write("")
    d_in, d_out = st.columns([1, 1.6], gap="large")
    with d_in:
        with st.container(border=True):
            section("Comparable evidence", "Subject + comps — from the scout, a sample pack, or pasted", "B")
            st.selectbox("One-click NI sample comp pack:", list(SAMPLE_COMPS), key="c_sample", on_change=load_comp_sample)
            st.selectbox("Asset class:", ASSET_CLASSES, key="c_class")
            st.text_area("Paste subject + comparables (editable):", key="c_text", height=300,
                         placeholder="SUBJECT | S1 | Description | 5,000 | 0 | 0 | 0 | 0 | n/a | Direct | Nov 2026 | 0 | Notes\nCOMP | C1 | Description | 4,200 | 99,750 | 5 | 6 | 0 | Completed letting | Direct | Sep 2026 | 0 | Notes")
            with st.expander("ℹ️ Input format"):
                st.markdown(COMP_FORMAT_HELP)
            cls, craw = st.session_state["c_class"], st.session_state["c_text"]
            if enable_redaction and craw.strip():
                cproc, clog = redact_sensitive_entities(craw)
                if clog:
                    st.caption("Local masks applied before AI: " + ", ".join(clog))
            else:
                cproc = craw
            run_comps = st.button("⚡ Run comparable analysis", type="primary", width="stretch")
    csig = hash((cproc, cls))

    with d_out:
        section("Evidence analysis & appraisal prep", "RICS A/B/C hierarchy, net effective rents and adjustment matrix")
        if run_comps:
            if not cproc.strip():
                st.warning("Load a sample comp pack or paste evidence on the left first.")
            else:
                ext, engine = None, ""
                with st.spinner("Tagging evidence, calculating net effective rents and building the adjustment matrix..."):
                    if use_ai:
                        try:
                            prompt = f"Today's date: {datetime.now():%d %B %Y}\nAsset class: {cls}\n\nEvidence:\n{cproc}"
                            ext, model = call_gemini(CompExtraction, COMP_SYSTEM, prompt, st.session_state["api_key_input"])
                            engine = f"Gemini ({model})"
                        except Exception as e:
                            st.error(f"Gemini call failed: {e}. Trying the offline parser on your text instead.")
                    if ext is None:
                        ext, errs = parse_comp_table(cproc)
                        engine = "Offline parser" if not use_ai else "Offline parser (AI call failed)"
                        if ext is None:
                            st.error("Couldn't read the evidence offline. " + " ".join(errs))
                            st.markdown(COMP_FORMAT_HELP)
                        else:
                            for e_ in errs: st.warning(e_)
                            ext.market_flags = ["Offline mode: location/spec adjustments are keyword heuristics — confirm each one."]
                            ext.verification_questions = CLASS_CHECKS[cls]
                if ext is not None:
                    st.session_state["c_result"] = dict(ext=ext, engine=engine, cls=cls, sig=csig)

        res = st.session_state.get("c_result")
        if res:
            ext, rows, rcls = res["ext"], analyse_comps(res["ext"], res["cls"]), res["cls"]
            if res["sig"] != csig:
                note("The evidence or asset class has changed since this analysis — click **Run comparable analysis** to refresh.", "info")
            html(f'<span class="chip solid">⚙️ {esc(res["engine"])}</span><span class="chip">🏷️ {esc(rcls)}</span>')
            cats = [r["cat"] for r in rows]
            rg = evidence_range(rows)
            k1, k2 = st.columns(2)
            k3, k4 = st.columns(2)
            k1.markdown(card("Subject size", f"{ext.subject.area_sqft:,.0f} sq ft", ext.subject.ref, "📐", True), unsafe_allow_html=True)
            k2.markdown(card("Comparables", str(len(rows)), f"A: {cats.count('A')} · B: {cats.count('B')} · C: {cats.count('C')}", "🗂️", True), unsafe_allow_html=True)
            k3.markdown(card("Net effective range", f"£{rg[0]:.2f}–£{rg[2]:.2f}" if rg else "n/a",
                             f"Category {rg[3]} evidence, per sq ft" if rg else "No usable evidence", "📊", True), unsafe_allow_html=True)
            k4.markdown(card("Median net effective", f"£{rg[1]:.2f}" if rg else "n/a", "per sq ft — indicative only", "🎯", True), unsafe_allow_html=True)
            if rg and rg[3] == "B":
                note("No Category A evidence: the range is built from Category B comps and needs adjustment before use.", "warn")

            # ---- evidence mix donut + NER chart
            g1, g2 = st.columns([1, 1.7])
            with g1:
                with st.container(border=True):
                    html('<div class="mini">RICS evidence mix</div>')
                    plot(donut([cats.count("A"), cats.count("B"), cats.count("C")], ["Category A", "Category B", "Category C"],
                               [P["low"], P["med"], P["catc"]], len(rows), "Comps", height=160))
                    html(legend([("Cat A · completed, direct", cats.count("A"), P["low"]),
                                 ("Cat B · asking / adjusted", cats.count("B"), P["med"]),
                                 ("Cat C · background", cats.count("C"), P["catc"])]))
            with g2:
                with st.container(border=True):
                    html('<div class="mini">Net effective £/sq ft by comparable</div>')
                    pr = [r for r in rows if r["ner_psf"]]
                    if pr:
                        import plotly.graph_objects as go
                        ccol = {"A": P["low"], "B": P["med"], "C": P["catc"]}
                        fig = go.Figure(go.Bar(
                            y=[r["comp"].ref for r in pr][::-1], x=[r["ner_psf"] for r in pr][::-1], orientation="h",
                            marker=dict(color=[ccol[r["cat"]] for r in pr][::-1], cornerradius=6),
                            text=[f"£{r['ner_psf']:.2f}" for r in pr][::-1], textposition="outside", cliponaxis=False,
                            hovertext=[r["comp"].description for r in pr][::-1], hoverinfo="text+x"))
                        if rg:
                            fig.add_vline(x=rg[1], line=dict(color=P["navy"], dash="dot", width=2),
                                          annotation_text=f"Median £{rg[1]:.2f}", annotation_position="top",
                                          annotation_font=dict(size=11, color=P["navy"]))
                        fig.update_layout(height=max(190, 36 * len(pr) + 60), margin=dict(l=0, r=40, t=24, b=0),
                                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                          font=dict(family="Inter, sans-serif", color=P["ink"], size=12),
                                          xaxis=dict(showgrid=True, gridcolor=P["line"], tickprefix="£", zeroline=False),
                                          yaxis=dict(showgrid=False), bargap=.35)
                        plot(fig)
                    else:
                        st.caption("No comparables with both area and rent to chart.")

        else:
            html('<div class="empty"><div class="big">📊</div><b>No analysis yet.</b><br>Run the <b>Category B scout</b> above, or choose a '
                 '<b>sample comp pack</b> on the left, then <b>Run comparable analysis</b>. You\'ll get RICS Category A/B/C tags, '
                 'net effective rents, an adjustment matrix and a Registered Valuer checklist.</div>')

    if res:
        st.write("")
        section("Side-by-side adjustment matrix", "Adj. = direction the comp's rent should move to reflect the subject. "
                "Net effective = headline less rent-free and capital contributions, spread over the term certain.")
        html(matrix_html(ext.subject, rows))
        st.write("")

        section("Comparable detail")
        for r in rows:
            c = r["comp"]
            with st.expander(f"{c.ref} — {c.description}  ·  Cat {r['cat']}"):
                html(f'<span class="pill cat-{r["cat"].lower()}">Category {r["cat"]}</span> &nbsp;<small>{esc(r["cat_why"])}</small>')
                if r["ner_psf"]:
                    st.markdown(f"- **Headline:** {gbp(c.headline_rent_pa)} pa ({gbp(r['headline_psf'], 2)} /sq ft) over {c.term_years:g} yrs\n"
                                f"- **Incentives:** {c.rent_free_months:g} months rent-free, {gbp(c.capital_contribution)} contribution\n"
                                f"- **Net effective:** {gbp(r['ner_pa'])} pa ({gbp(r['ner_psf'], 2)} /sq ft)"
                                + (f"\n- **Zone A:** {gbp(c.zone_a_psf, 2)} /sq ft" if c.zone_a_psf else ""))
                if c.notes: st.markdown(f"- **Notes:** {c.notes}")
                for a in r["alerts"]: st.markdown(f"⚠️ {a}")

        f1, f2 = st.columns(2)
        if ext.market_flags:
            f1.markdown(f'<div class="panel"><div class="ph">🚩 {esc(rcls)} market flags</div><ul class="checks flags">'
                        + "".join(f"<li>{esc(x)}</li>" for x in ext.market_flags) + "</ul></div>", unsafe_allow_html=True)
        (f2 if ext.market_flags else f1).markdown(
            '<div class="panel"><div class="ph">✅ Registered Valuer checklist</div><ul class="checks">'
            + "".join(f"<li>{esc(q)}</li>" for q in (ext.verification_questions or CLASS_CHECKS[rcls])) + "</ul></div>", unsafe_allow_html=True)
        note(RICS_REMINDER, "warn")

        parts = ["# VALUATION PREP NOTE — LEASE TRIAGE & COMPARABLE EVIDENCE", f"**Generated:** {datetime.now():%d %B %Y, %H:%M}", ""]
        if "last_report" in st.session_state:
            parts += [lease_markdown(st.session_state["last_report"], st.session_state.get("last_source", ""),
                                     st.session_state.get("last_sector", ""), st.session_state.get("last_engine", "n/a")), ""]
        else:
            parts += ["*(No lease triage run in this session — Part A omitted.)*", ""]
        parts += [comp_markdown(ext, rows, rcls, res["engine"]), ""]
        _sc = st.session_state.get("scout")
        if _sc and _sc.get("live") and _sc.get("links"):
            parts += ["### Public Listing Sources (Category B — quoting evidence)"] + [f"- [{t}]({u})" for t, u in _sc["links"][:10]] + [""]
        parts += ["---", RICS_REMINDER]
        st.download_button("📥 Download combined valuation prep note (.md)", "\n".join(parts), "NI_Valuation_Prep_Note.md",
                           "text/markdown", width="stretch")

    # ---- calculators ----------------------------------------------------------
    st.write("")
    section("Calculators", "Deterministic arithmetic — no AI", "∑")
    cc1, cc2, cc3 = st.columns(3, gap="medium")
    with cc1:
        with st.container(border=True):
            html('<div class="sec"><div class="tt" style="font-size:.95rem">💷 Net effective rent</div></div>')
            a1, a2 = st.columns(2)
            hr = a1.number_input("Headline rent (£ pa)", 0.0, value=100000.0, step=1000.0, key="k_hr")
            ar = a2.number_input("Floor area (sq ft)", 1.0, value=5000.0, step=100.0, key="k_ar")
            tm = a1.number_input("Term to break (yrs)", 0.0, value=5.0, step=0.5, key="k_tm")
            rfm = a2.number_input("Rent-free (months)", 0.0, value=6.0, step=1.0, key="k_rf")
            cap_ = a1.number_input("Capital contribution (£)", 0.0, value=0.0, step=1000.0, key="k_cap")
            n_ = net_effective_pa(hr, tm, rfm, cap_)
            html(card("Net effective rent", f"{gbp(n_ / ar, 2)}/sq ft",
                      f"{gbp(n_)} pa · headline {gbp(hr / ar, 2)}/sq ft · {(1 - n_ / hr) * 100 if hr else 0:.1f}% leakage", accent=True))
    with cc2:
        with st.container(border=True):
            html('<div class="sec"><div class="tt" style="font-size:.95rem">📈 Yield & capital value</div></div>')
            b1, b2 = st.columns(2)
            nr = b1.number_input("Net rent (£ pa)", 0.0, value=100000.0, step=1000.0, key="k_nr")
            ny = b2.number_input("Net initial yield (%)", 0.1, value=7.5, step=0.25, key="k_ny")
            pc = b1.number_input("Purchaser's costs (%)", 0.0, value=6.8, step=0.1, key="k_pc")
            cx = b2.number_input("Capex deduction (£)", 0.0, value=0.0, step=5000.0, key="k_cx")
            gross = nr / (ny / 100)
            val = gross / (1 + pc / 100) - cx
            html(card("Net value after costs & capex", gbp(val), f"Gross value before costs {gbp(gross)}", accent=True))
            st.caption("Illustrative arithmetic: yield evidence must come from comparable investment sales.")
    with cc3:
        with st.container(border=True):
            html(f'<div class="sec"><div class="tt" style="font-size:.95rem">🧩 Asset-class helper</div></div><span class="chip solid">{esc(cls)}</span>')
            if cls == "Retail":
                r1, r2 = st.columns(2)
                rent_ = r1.number_input("Rent (£ pa)", 0.0, value=40000.0, step=1000.0, key="k_rr")
                nav = r2.number_input("NAV (£)", 0.0, value=35000.0, step=1000.0, key="k_nav")
                pp = r1.number_input("Poundage (p in £) — LPS", 0.0, value=58.0, step=1.0, key="k_pp")
                sc = r2.number_input("Service charge (£ pa)", 0.0, value=3000.0, step=500.0, key="k_sc")
                to = r1.number_input("Tenant turnover (£ pa)", 0.0, value=350000.0, step=10000.0, key="k_to")
                rates = nav * pp / 100
                ocr = (rent_ + rates + sc) / to * 100 if to else 0
                html(card("Occupancy cost", f"{ocr:.1f}% of turnover", f"Rates {gbp(rates)} pa · total {gbp(rent_ + rates + sc)} pa", accent=True))
                st.caption("Poundage is illustrative — obtain current figures from LPS. Benchmark occupancy cost by trade; high ratios signal affordability risk.")
            elif cls == "Office":
                o1, o2 = st.columns(2)
                orent = o1.number_input("Headline rent (£ pa)", 0.0, value=99750.0, step=1000.0, key="k_or")
                oar = o2.number_input("Area (sq ft)", 1.0, value=4200.0, step=100.0, key="k_oa")
                spc = o1.number_input("Car spaces included", 0, value=2, key="k_sp")
                spr = o2.number_input("Value per space (£ pa)", 0.0, value=1500.0, step=100.0, key="k_spr")
                html(card("Office-only rent", f"{gbp((orent - spc * spr) / oar, 2)}/sq ft", f"All-in {gbp(orent / oar, 2)}/sq ft", accent=True))
            elif cls == "Residential & Development Land":
                st.markdown("**Gross-to-net yield (multi-unit)**")
                g1_, g2_ = st.columns(2)
                price = g1_.number_input("Price (£)", 1.0, value=2000000.0, step=50000.0, key="k_pr")
                grent = g2_.number_input("Gross rent (£ pa)", 0.0, value=150000.0, step=1000.0, key="k_gr")
                leak = g1_.number_input("Leakage (% of gross)", 0.0, value=22.0, step=1.0, key="k_lk",
                                        help="Voids + management + repairs + insurance")
                net_ = grent * (1 - leak / 100)
                html(card("Net yield", f"{net_ / price / (1.068) * 100:.2f}%",
                          f"Gross {grent / price * 100:.2f}% · after {leak:.0f}% leakage and 6.8% costs", accent=True))
                st.markdown("**Residual land value**")
                s1, s2 = st.columns(2)
                gdv = s1.number_input("GDV (£)", 0.0, value=12000000.0, step=100000.0, key="k_gdv")
                bc = s2.number_input("Build cost (£)", 0.0, value=7000000.0, step=100000.0, key="k_bc")
                fees = s1.number_input("Fees + contingency (%)", 0.0, value=12.0, step=0.5, key="k_fee")
                fin = s2.number_input("Finance (% of costs)", 0.0, value=7.0, step=0.5, key="k_fin")
                prof = s1.number_input("Profit (% of GDV)", 0.0, value=17.5, step=0.5, key="k_prof")
                ab = s2.number_input("Abnormals / NI Water / S76 (£)", 0.0, value=250000.0, step=10000.0, key="k_ab")
                costs = bc * (1 + fees / 100) + ab
                resid = (gdv * 0.98 - gdv * prof / 100 - costs * (1 + fin / 100)) / 1.068
                html(card("Indicative residual land value", gbp(resid), "Assumes 2% sales costs and 6.8% acquisition costs", accent=True))
            else:
                i1, i2 = st.columns(2)
                bld = i1.number_input("Building (sq ft)", 1.0, value=25000.0, step=500.0, key="k_bld")
                site = i2.number_input("Site (sq ft)", 1.0, value=62500.0, step=500.0, key="k_site")
                html(card("Site cover", f"{bld / site * 100:.0f}%", f"Yard-to-building ratio {max(site - bld, 0) / bld:.2f}:1", accent=True))
                st.markdown("**Profits method (FMOP)**")
                f1_, f2_ = st.columns(2)
                fm = f1_.number_input("FMOP EBITDA (£ pa)", 0.0, value=400000.0, step=10000.0, key="k_fm")
                opr = f2_.number_input("Operator's return (£ pa)", 0.0, value=150000.0, step=10000.0, key="k_op")
                yl = f1_.number_input("Yield (%)", 0.1, value=8.0, step=0.25, key="k_yl")
                div = max(fm - opr, 0)
                html(card("Capital value (profits)", gbp(div / (yl / 100)),
                          f"Divisible balance {gbp(div)} pa · rent cover {fm / div if div else 0:.2f}x", accent=True))
                st.caption("Profits method inputs must come from verified trading accounts (3 years) and an assessment of the operator's return.")
