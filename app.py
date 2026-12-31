import math
import streamlit as st
import pandas as pd
import plotly.express as px
from supabase import create_client
import hashlib
from datetime import datetime, date, timedelta
import io
import os
import urllib.request
import json

try:
    from fpdf import FPDF
    import arabic_reshaper
    from bidi.algorithm import get_display
    PDF_AVAILABLE = True
except Exception:
    PDF_AVAILABLE = False

# =========================================================================
# إعدادات الصفحة والتنسيق العام (هوية بصرية موحدة + PWA + استجابة الموبايل)
# =========================================================================
st.set_page_config(
    page_title="معامل أ.د/ أسامة عبدالمتعال",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<meta name="theme-color" content="#0e4d92">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="المخازن">
<link rel="manifest" href="./app/static/manifest.json">

<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');

html, body, .stApp, [data-testid="stMain"], .main .block-container {
    font-family: 'Cairo', sans-serif !important;
    font-size: 14px !important;
    direction: rtl !important;
    text-align: right !important;
    background: linear-gradient(160deg, #f1f5f9 0%, #e0f2fe 50%, #f8fafc 100%) !important;
    color: #0f172a !important;
    overflow-x: hidden !important;
}

[data-testid="stDataFrame"], [data-testid="stDataFrame"] > div {
    direction: rtl !important;
    text-align: right !important;
}

p, span, label, h1, h2, h3, h4, h5, h6, div[data-testid="stMarkdownContainer"],
[data-testid="stWidgetLabel"], [data-testid="stAlert"], .stSelectbox, .stMultiSelect, .stTextInput, .stNumberInput, .stDateInput {
    direction: rtl !important;
    text-align: right !important;
    font-size: 14px !important;
}

.page-header-banner {
    background: linear-gradient(135deg, #ffffff 0%, #f0f9ff 100%);
    border: 1.5px solid #bae6fd;
    border-right: 7px solid #0e4d92;
    border-left: 7px solid #0284c7;
    border-radius: 18px;
    padding: 16px 20px;
    margin-bottom: 18px;
    box-shadow: 0 6px 20px rgba(14, 77, 146, 0.08);
    text-align: center !important;
}
.page-header-banner h1 {
    text-align: center !important;
    color: #0e4d92 !important;
    font-size: 28px !important;
    font-weight: 800 !important;
    margin: 0 !important;
    padding: 0 !important;
}

.unified-tbl {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0 6px;
    direction: rtl !important;
    text-align: center !important;
    margin-bottom: 12px;
}
.unified-tbl thead th {
    background: linear-gradient(90deg, #0e4d92 0%, #0284c7 100%);
    color: #ffffff;
    font-size: 14px;
    font-weight: 800;
    padding: 10px 8px;
    text-align: center !important;
    border: none;
}
.unified-tbl thead th:first-child {
    border-top-right-radius: 10px;
    border-bottom-right-radius: 10px;
}
.unified-tbl thead th:last-child {
    border-top-left-radius: 10px;
    border-bottom-left-radius: 10px;
}
.unified-tbl tbody td {
    background-color: #ffffff;
    color: #0f172a;
    font-size: 14px;
    font-weight: 700;
    padding: 10px 8px;
    text-align: center !important;
    border-top: 1px solid #cbd5e1;
    border-bottom: 1px solid #cbd5e1;
    vertical-align: middle;
}
.unified-tbl tbody td:first-child {
    border-right: 1px solid #cbd5e1;
    border-top-right-radius: 10px;
    border-bottom-right-radius: 10px;
}
.unified-tbl tbody td:last-child {
    border-left: 1px solid #cbd5e1;
    border-top-left-radius: 10px;
    border-bottom-left-radius: 10px;
}
.unified-tbl tbody tr:hover td {
    filter: brightness(0.98);
}

.tbl-hdr-cell {
    background: linear-gradient(90deg, #0e4d92 0%, #0284c7 100%);
    color: #ffffff;
    font-size: 14px;
    font-weight: 800;
    padding: 10px 6px;
    border-radius: 8px;
    text-align: center !important;
    margin-bottom: 6px;
}
.tbl-row-cell {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 10px 6px;
    font-size: 14px;
    font-weight: 700;
    color: #0f172a;
    text-align: center !important;
    min-height: 46px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 6px;
    word-break: break-word;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 10px !important;
    flex-wrap: wrap !important;
    direction: rtl !important;
    justify-content: center !important;
    align-items: center !important;
    width: fit-content !important;
    max-width: 100% !important;
    margin: 0 auto 18px auto !important;
    background-color: #f8fafc !important;
    padding: 8px 12px !important;
    border-radius: 22px !important;
    border: 1.5px solid #cbd5e1 !important;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06) !important;
}
.stTabs [data-baseweb="tab"] {
    background: #ffffff !important;
    color: #0f172a !important;
    border-radius: 14px !important;
    padding: 9px 22px !important;
    font-weight: 800 !important;
    font-size: 16px !important;
    border: 1.5px solid #e2e8f0 !important;
    box-shadow: 0 2px 5px rgba(15, 23, 42, 0.05) !important;
    transition: all 0.18s ease !important;
    height: auto !important;
    min-height: 44px !important;
}
.stTabs [data-baseweb="tab"] p {
    font-weight: 800 !important;
    font-size: 16px !important;
    margin: 0 !important;
    color: inherit !important;
}
.stTabs [data-baseweb="tab"]:hover {
    border-color: #cbd5e1 !important;
    background: #f1f5f9 !important;
    transform: translateY(-1px);
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #c23b4e 0%, #b92b3f 100%) !important;
    color: #ffffff !important;
    border-color: #a62638 !important;
    box-shadow: 0 5px 14px rgba(185, 43, 63, 0.28) !important;
}
.stTabs [aria-selected="true"] p {
    color: #ffffff !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    display: none !important;
}

[data-testid="stForm"], [data-testid="stExpander"], div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #ffffff !important;
    border: 1.5px solid #cbd5e1 !important;
    border-radius: 16px !important;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05) !important;
}

[data-baseweb="input"], [data-baseweb="select"] > div {
    background-color: #ffffff !important;
    border: 1.5px solid #94a3b8 !important;
    border-radius: 10px !important;
    color: #0f172a !important;
}
[data-baseweb="select"] span, [data-baseweb="select"] div, [data-baseweb="input"] input {
    color: #0f172a !important;
}
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within {
    border-color: #0284c7 !important;
    background-color: #ffffff !important;
    box-shadow: 0 0 0 3px rgba(2, 132, 199, 0.15) !important;
}

.stButton > button, [data-testid="stFormSubmitButton"] > button,
[data-testid="stDownloadButton"] > button {
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    padding: 8px 16px !important;
    min-height: 40px !important;
}

.stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] > button[kind="primary"],
[data-testid="stDownloadButton"] > button[kind="primary"] {
    background: linear-gradient(90deg, #0e4d92 0%, #0284c7 100%) !important;
    color: #ffffff !important;
    border: none !important;
    box-shadow: 0 3px 8px rgba(14, 77, 146, 0.18) !important;
}
.stButton > button[kind="primary"]:hover, [data-testid="stFormSubmitButton"] > button[kind="primary"]:hover,
[data-testid="stDownloadButton"] > button[kind="primary"]:hover {
    background: linear-gradient(90deg, #0b3d75 0%, #0369a1 100%) !important;
    transform: translateY(-1px);
}

[data-testid="stDownloadButton"] > button[kind="secondary"] {
    background: linear-gradient(90deg, #b91c1c 0%, #dc2626 100%) !important;
    color: #ffffff !important;
    border: none !important;
    box-shadow: 0 3px 8px rgba(185, 28, 28, 0.2) !important;
}
[data-testid="stDownloadButton"] > button[kind="secondary"]:hover {
    background: linear-gradient(90deg, #991b1b 0%, #b91c1c 100%) !important;
    transform: translateY(-1px);
}

.kpi-card {
    background: #ffffff;
    border-radius: 16px;
    padding: 20px 16px;
    text-align: center !important;
    box-shadow: 0 6px 18px rgba(15, 23, 42, 0.06);
    border: 1.5px solid #cbd5e1;
    transition: transform 0.25s ease, box-shadow 0.25s ease;
    margin-bottom: 10px;
}
.kpi-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 24px rgba(14, 77, 146, 0.14);
}
.kpi-title {
    font-size: 14px;
    font-weight: 700;
    color: #334155;
    margin-bottom: 8px;
    text-align: center !important;
}
.kpi-value {
    font-size: 26px;
    font-weight: 800;
    text-align: center !important;
}

.home-hero-banner {
    background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
    border: 1.5px solid #e2e8f0;
    border-radius: 16px;
    padding: 16px 24px;
    margin-bottom: 20px;
    box-shadow: 0 6px 20px rgba(15, 23, 42, 0.06);
    text-align: center !important;
}
.home-hero-title {
    color: #0e4d92 !important;
    font-size: 24px !important;
    font-weight: 900 !important;
    margin: 0 !important;
    text-align: center !important;
}
.home-hero-sub {
    color: #475569 !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    margin-top: 4px !important;
    text-align: center !important;
}
.group-section-title {
    color: #0e4d92;
    font-size: 17px;
    font-weight: 900;
    margin: 12px 0 6px 0;
    padding-bottom: 4px;
    border-bottom: 1.5px solid #cbd5e1;
}
/* كروت الصفحة الرئيسية: مسافات متقاربة وصف واحد في الإعدادات والإدارة */
div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) {
    gap: 0 !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    width: 100% !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) > div.element-container:has(.uhc-marker) {
    display: none !important;
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) div.stButton {
    width: 97% !important;
    max-width: 345px !important;
    margin: 0 auto 8px auto !important;
    display: flex !important;
    justify-content: center !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) div.stButton > button {
    width: 100% !important;
    height: 64px !important;
    min-height: 64px !important;
    max-height: 64px !important;
    border-radius: 16px !important;
    border: 1.5px solid #cbd5e1 !important;
    border-bottom: 4px solid #94a3b8 !important;
    box-shadow: 0 6px 16px rgba(15, 23, 42, 0.08), inset 0 1px 0 #ffffff !important;
    padding: 10px 14px !important;
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 10px !important;
    direction: rtl !important;
    transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease !important;
    cursor: pointer !important;
    overflow: hidden !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) div.stButton > button:hover {
    transform: translateY(-2px) !important;
    border-color: #0284c7 !important;
    border-bottom-color: #0284c7 !important;
    box-shadow: 0 11px 22px rgba(14, 77, 146, 0.15) !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) div.stButton > button:active {
    transform: translateY(1px) !important;
    border-bottom-width: 2px !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) div.stButton > button::before {
    width: 38px !important;
    height: 38px !important;
    min-width: 38px !important;
    border-radius: 12px !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    font-size: 21px !important;
    line-height: 1 !important;
    box-shadow: inset 0 1px 1px rgba(255, 255, 255, 0.85), 0 3px 8px rgba(15, 23, 42, 0.1) !important;
    flex-shrink: 0 !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) div.stButton > button > div,
div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) div.stButton > button [data-testid="stMarkdownContainer"] {
    width: auto !important;
    flex: 0 1 auto !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    margin: 0 !important;
    padding: 0 !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) div.stButton > button p,
div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) div.stButton > button span {
    font-family: 'Cairo', sans-serif !important;
    font-size: 17px !important;
    font-weight: 900 !important;
    color: #0f172a !important;
    line-height: 1.25 !important;
    margin: 0 !important;
    text-align: center !important;
    white-space: nowrap !important;
}
/* ضبط صف الإعدادات والإدارة ليتسع لـ 5 كروت في صف واحد متقارب */
.settings-five-row div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) div.stButton {
    width: 96% !important;
    max-width: 240px !important;
}
.settings-five-row div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) div.stButton > button {
    padding: 10px 10px !important;
    gap: 8px !important;
}
.settings-five-row div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) div.stButton > button::before {
    width: 38px !important;
    height: 38px !important;
    min-width: 38px !important;
    font-size: 18px !important;
}
.settings-five-row div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) div.stButton > button p,
.settings-five-row div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-marker) div.stButton > button span {
    font-size: 16px !important;
}

.section-center-title {
    text-align: center !important;
    color: #0e4d92 !important;
    font-weight: 800 !important;
    margin: 12px 0 16px 0 !important;
    background: #ffffff;
    padding: 10px;
    border-radius: 12px;
    border: 1px solid #bae6fd;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #ffffff 0%, #e0f2fe 100%) !important;
    border-left: 2px solid #93c5fd !important;
    direction: rtl !important;
    text-align: right !important;
}
[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 8px !important;
    width: 100% !important;
}
[data-testid="stSidebar"] div[role="radiogroup"] label {
    background-color: #ffffff !important;
    border: 1.5px solid #cbd5e1 !important;
    border-radius: 12px !important;
    padding: 10px 14px !important;
    margin: 0 !important;
    width: 100% !important;
    transition: all 0.2s ease-in-out !important;
    box-shadow: 0 2px 5px rgba(15, 23, 42, 0.04) !important;
    cursor: pointer !important;
    justify-content: flex-start !important;
}
[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    border-color: #0284c7 !important;
    background-color: #f0f9ff !important;
    transform: translateX(-3px);
}
[data-testid="stSidebar"] div[role="radiogroup"] label p {
    font-size: 15px !important;
    font-weight: 700 !important;
    color: #0f172a !important;
    line-height: 1.4 !important;
    text-align: right !important;
}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(90deg, #0e4d92 0%, #0284c7 100%) !important;
    border-color: #0e4d92 !important;
    box-shadow: 0 4px 12px rgba(14, 77, 146, 0.25) !important;
}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {
    color: #ffffff !important;
}
[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {
    display: none !important;
}
[data-testid="stSidebar"] .stButton > button {
    width: 100% !important;
    background-color: #fee2e2 !important;
    color: #b91c1c !important;
    border: 1.5px solid #fca5a5 !important;
    border-radius: 12px !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    padding: 9px 12px !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background-color: #dc2626 !important;
    color: #ffffff !important;
}

@media (max-width: 768px) {
    .main .block-container {
        padding-left: 0.65rem !important;
        padding-right: 0.65rem !important;
        padding-top: 0.9rem !important;
        max-width: 100% !important;
    }
    .page-header-banner {
        padding: 12px 14px !important;
        border-radius: 14px !important;
        border-right-width: 5px !important;
        border-left-width: 5px !important;
    }
    .page-header-banner h1 {
        font-size: 20px !important;
        line-height: 1.4 !important;
    }
    .stTabs [data-baseweb="tab"] {
        font-size: 14px !important;
        padding: 8px 12px !important;
    }
    .stTabs [data-baseweb="tab"] p {
        font-size: 14px !important;
    }
    .unified-tbl {
        display: block !important;
        width: 100% !important;
        overflow-x: auto !important;
        -webkit-overflow-scrolling: touch !important;
    }
    .unified-tbl thead th, .unified-tbl tbody td {
        white-space: nowrap !important;
        font-size: 13px !important;
        padding: 8px 10px !important;
    }
    .kpi-value {
        font-size: 22px !important;
    }
}
</style>
""", unsafe_allow_html=True)

def render_page_header(title_text: str):
    st.markdown(f'<div class="page-header-banner"><h1>{title_text}</h1></div>', unsafe_allow_html=True)

def render_styled_table(headers: list, rows_data: list, row_bg_colors: list = None):
    if not rows_data:
        return

    ths = "".join([f"<th>{str(h) if h is not None else ''}</th>" for h in headers])
    trs_list = []
    for r_idx, r_item in enumerate(rows_data):
        bg_color = row_bg_colors[r_idx] if (row_bg_colors and r_idx < len(row_bg_colors) and row_bg_colors[r_idx]) else "#ffffff"
        tds_list = []
        for cell_val in r_item:
            if isinstance(cell_val, tuple):
                raw_txt = cell_val[0]
                style_str = cell_val[1] if len(cell_val) > 1 and cell_val[1] else ""
            else:
                raw_txt = cell_val
                style_str = ""
            safe_txt = _clean_ui_text(raw_txt, "-")
            tds_list.append(f'<td style="background-color:{bg_color}; {style_str}">{safe_txt}</td>')
        trs_list.append("<tr>" + "".join(tds_list) + "</tr>")

    html_table = f'<table class="unified-tbl"><thead><tr>{ths}</tr></thead><tbody>{"".join(trs_list)}</tbody></table>'
    st.markdown(html_table, unsafe_allow_html=True)

def df_to_styled_table(df: pd.DataFrame):
    if df is None or df.empty:
        return
    headers = [str(c) for c in df.columns]
    rows_data = []
    for _, row in df.iterrows():
        rows_data.append(["" if pd.isna(row[c]) else str(row[c]) for c in df.columns])
    render_styled_table(headers, rows_data)

@st.cache_resource
def get_arabic_font_path():
    font_path = "/tmp/Amiri-Regular.ttf"
    if not os.path.exists(font_path):
        try:
            url = "https://github.com/google/fonts/raw/main/ofl/amiri/Amiri-Regular.ttf"
            urllib.request.urlretrieve(url, font_path)
        except Exception:
            return None
    return font_path if os.path.exists(font_path) else None

def ar_text(text: str) -> str:
    if PDF_AVAILABLE:
        try:
            reshaped = arabic_reshaper.reshape(str(text))
            return get_display(reshaped)
        except Exception:
            return str(text)
    return str(text)

def _ascii_safe(text: str) -> str:
    return str(text).encode("latin1", errors="replace").decode("latin1")

def generate_pdf_report(df_rep: pd.DataFrame, report_title: str, subtitle_info: str = "") -> bytes:
    if df_rep is None or df_rep.empty:
        return b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<< /Root 1 0 R >>\n%%EOF"

    df_clean = df_rep.fillna("-")

    if not PDF_AVAILABLE:
        txt_payload = f"{report_title}\n{subtitle_info}\n\n" + df_clean.to_string(index=False)
        return _ascii_safe(txt_payload).encode("latin1", errors="replace")

    font_path = get_arabic_font_path()
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()

    use_ar_font = bool(font_path)
    if use_ar_font:
        try:
            pdf.add_font("Amiri", "", font_path)
            pdf.set_font("Amiri", size=15)
        except Exception:
            try:
                pdf.add_font("Amiri", "", font_path, uni=True)
                pdf.set_font("Amiri", size=15)
            except Exception:
                use_ar_font = False
                pdf.set_font("Helvetica", size=14)
    else:
        pdf.set_font("Helvetica", size=14)

    pdf.set_text_color(14, 77, 146)
    header_line = f"معامل أ.د/ أسامة عبدالمتعال - {report_title}" if use_ar_font else _ascii_safe(f"Lab ERP - {report_title}")
    pdf.cell(0, 11, ar_text(header_line) if use_ar_font else header_line, new_x="LMARGIN", new_y="NEXT", align="C")

    if use_ar_font:
        pdf.set_font("Amiri", size=10)
    else:
        pdf.set_font("Helvetica", size=10)
    pdf.set_text_color(51, 65, 85)
    sub_line = subtitle_info if subtitle_info else f"تاريخ الطباعة: {date.today()}"
    if not use_ar_font:
        sub_line = _ascii_safe(f"Date: {date.today()}")
    pdf.cell(0, 8, ar_text(sub_line) if use_ar_font else sub_line, new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(3)

    cols = list(df_clean.columns)[::-1]
    col_w = 276.0 / max(len(cols), 1)
    row_h = 9

    pdf.set_fill_color(14, 77, 146)
    pdf.set_text_color(255, 255, 255)
    for col_name in cols:
        c_lbl = ar_text("" if col_name is None else str(col_name)) if use_ar_font else _ascii_safe(str(col_name))
        pdf.cell(col_w, row_h, c_lbl, border=1, align="C", fill=True)
    pdf.ln(row_h)

    pdf.set_text_color(15, 23, 42)
    for row_idx, (_, row) in enumerate(df_clean.iterrows()):
        fill_row = (row_idx % 2 == 1)
        if fill_row:
            pdf.set_fill_color(241, 245, 249)
        else:
            pdf.set_fill_color(255, 255, 255)
        for col_name in cols:
            val = row[col_name]
            if val is None or (isinstance(val, float) and pd.isna(val)) or str(val).strip() == "None":
                val_str = "-"
            elif isinstance(val, float):
                val_str = f"{val:,.2f}"
            elif isinstance(val, int):
                val_str = f"{val:,}"
            else:
                val_str = str(val).strip()
            cell_lbl = ar_text(val_str) if use_ar_font else _ascii_safe(val_str)
            pdf.cell(col_w, row_h, cell_lbl, border=1, align="C", fill=True)
        pdf.ln(row_h)

    out = pdf.output()
    if isinstance(out, (bytes, bytearray)):
        return bytes(out)
    return str(out).encode("latin1", errors="replace")

def _find_local_arabic_font():
    candidates = [
        "/tmp/Amiri-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in candidates:
        if os.path.exists(p) and os.path.getsize(p) > 50000:
            return p
    return get_arabic_font_path()

def _safe_ar_cell_text(text: str, use_ar_font: bool) -> str:
    s = "" if text is None else str(text).strip()
    if not s:
        return ""
    if use_ar_font:
        # Check if arabic_reshaper + bidi are available; if not, keep UTF-8 string directly
        if PDF_AVAILABLE:
            try:
                reshaped = arabic_reshaper.reshape(s)
                return get_display(reshaped)
            except Exception:
                return s
        return s
    return _ascii_safe(s)

def generate_supplier_po_pdf(df_po: pd.DataFrame, supplier_name: str = "الكل", months_cover: int = 3, scope_label: str = "") -> bytes:
    if df_po is None or df_po.empty:
        return b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<< /Root 1 0 R >>\n%%EOF"

    font_path = _find_local_arabic_font()
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=22)

    use_ar_font = False
    font_name = "ArFont"
    if font_path and os.path.exists(font_path):
        try:
            pdf.add_font(font_name, "", font_path)
            pdf.set_font(font_name, size=11)
            use_ar_font = True
        except Exception:
            try:
                pdf.add_font(font_name, "", font_path, uni=True)
                pdf.set_font(font_name, size=11)
                use_ar_font = True
            except Exception:
                use_ar_font = False
                font_name = "Helvetica"
                pdf.set_font(font_name, size=11)
    else:
        font_name = "Helvetica"
        pdf.set_font(font_name, size=11)

    def _f_sz(sz):
        pdf.set_font(font_name, size=sz)

    def _t(s):
        return _safe_ar_cell_text(s, use_ar_font)

    def _draw_two_sided_header():
        top_y = 10
        pdf.set_text_color(15, 23, 42)
        # Left side (tax details) — center left completely blank for pre-printed logo
        left_lines = [
            "تسجيل ضريبي: 761004653",
            "تاريخ إصدارها: 2024/02/01",
            "كود النشاط: 8690"
        ]
        # Right side (lab details — without "مدير وحدة دلالات الأورام في جامعة الأزهر")
        right_lines = [
            "معامل التحاليل الطبية",
            "وأبحاث الدم والغدد",
            "أ.د / أسامة عبد المتعال منصور",
            "دكتوراه الكيمياء الحيوية"
        ]
        _f_sz(10.5)
        for i in range(4):
            pdf.set_y(top_y + (i * 5.8))
            pdf.set_x(12)
            if i < len(left_lines):
                pdf.cell(62, 5.5, _t(left_lines[i]), align="L")
            pdf.set_x(132)
            if i < len(right_lines):
                pdf.cell(66, 5.5, _t(right_lines[i]), align="R")

        pdf.set_y(top_y + 26)
        pdf.set_draw_color(14, 77, 146)
        pdf.set_line_width(0.4)
        pdf.line(12, pdf.get_y(), 198, pdf.get_y())
        pdf.ln(5)

    def _draw_signature_and_footer():
        # Temporarily pause auto page break so footer never spills onto an extra page
        prev_apb = pdf.auto_page_break
        prev_b_margin = pdf.b_margin
        pdf.set_auto_page_break(auto=False, margin=5)

        sig_box_x = 122
        sig_box_w = 76
        sig_top_y = 244

        pdf.set_text_color(15, 23, 42)
        try:
            pdf.set_font(font_name, "B", 11.5)
        except Exception:
            _f_sz(11.5)
        pdf.set_xy(sig_box_x, sig_top_y)
        pdf.cell(sig_box_w, 6, _t("مدير المعمل"), align="C")

        # Blank line between "مدير المعمل" and the name
        _f_sz(11)
        pdf.set_xy(sig_box_x, sig_top_y + 12)
        pdf.cell(sig_box_w, 6, _t("د. محمد النصيري عبده النصيري"), align="C")

        # Date directly below name without "التاريخ:" label
        _f_sz(10)
        pdf.set_text_color(71, 85, 105)
        pdf.set_xy(sig_box_x, sig_top_y + 18.5)
        pdf.cell(sig_box_w, 5.5, _t(date.today().strftime("%Y-%m-%d")), align="C")

        # Footer address on every page at the bottom
        pdf.set_draw_color(203, 213, 225)
        pdf.set_line_width(0.35)
        pdf.line(12, 279, 198, 279)
        _f_sz(9.5)
        pdf.set_text_color(51, 65, 85)
        pdf.set_xy(12, 281)
        pdf.cell(186, 6, _t("78 شارع طلعت حرب، مدينة العمال، إمبابة، الجيزة"), align="C")

        pdf.set_auto_page_break(auto=prev_apb, margin=prev_b_margin)

    # Group by supplier so every supplier starts on a fresh page
    if "المورد" in df_po.columns:
        sup_groups = [(str(sn), grp.copy()) for sn, grp in df_po.groupby("المورد", sort=True)]
    else:
        sup_groups = [(str(supplier_name), df_po.copy())]

    # Table columns in RTL visual order for FPDF: العلب | الوحدة | الكمية | الجهاز | الصنف | م
    cols_po = ["العلب", "الوحدة", "الكمية", "الجهاز", "الصنف", "م"]
    col_widths_po = [26.0, 22.0, 22.0, 50.0, 62.0, 14.0]
    row_h = 8.5

    for sup_lbl, grp_df in sup_groups:
        # Sort alphabetically by item name and renumber 1..N
        grp_df = grp_df.sort_values(by="الصنف", key=lambda s: s.astype(str).str.strip().str.casefold())

        pdf.add_page()
        _draw_two_sided_header()

        # Formal request greeting paragraph (no slashes)
        pdf.set_text_color(14, 77, 146)
        _f_sz(12.5)
        sup_clean_hdr = "" if (not sup_lbl or str(sup_lbl).strip() in ("-", "None", "nan")) else str(sup_lbl).strip()
        greeting_txt = f"السادة شركة {sup_clean_hdr}" if sup_clean_hdr else "السادة"
        pdf.cell(0, 7, _t(greeting_txt), new_x="LMARGIN", new_y="NEXT", align="R")
        pdf.set_text_color(30, 41, 59)
        _f_sz(11)
        pdf.cell(0, 7, _t("تحية طيبة وبعد،"), new_x="LMARGIN", new_y="NEXT", align="R")
        pdf.cell(0, 7, _t("نرجو من سيادتكم التكرم بتوريد الأصناف الموضحة في الجدول التالي:"), new_x="LMARGIN", new_y="NEXT", align="R")
        pdf.ln(3)

        # Table header
        pdf.set_fill_color(14, 77, 146)
        pdf.set_text_color(255, 255, 255)
        _f_sz(11)
        pdf.set_x(12)
        for col_name, cw in zip(cols_po, col_widths_po):
            pdf.cell(cw, row_h, _t(col_name), border=1, align="C", fill=True)
        pdf.ln(row_h)

        # Table rows
        pdf.set_text_color(15, 23, 42)
        _f_sz(10.5)
        for i_r, (_, r_po) in enumerate(grp_df.iterrows(), start=1):
            if pdf.get_y() > 232:
                _draw_signature_and_footer()
                pdf.add_page()
                _draw_two_sided_header()
                pdf.set_fill_color(14, 77, 146)
                pdf.set_text_color(255, 255, 255)
                _f_sz(11)
                pdf.set_x(12)
                for col_name, cw in zip(cols_po, col_widths_po):
                    pdf.cell(cw, row_h, _t(col_name), border=1, align="C", fill=True)
                pdf.ln(row_h)
                pdf.set_text_color(15, 23, 42)
                _f_sz(10.5)

            fill_b = (i_r % 2 == 0)
            pdf.set_fill_color(241, 245, 249) if fill_b else pdf.set_fill_color(255, 255, 255)
            dev_merged = str(r_po.get("الجهاز") or r_po.get("الشركة المصنعة وكود الجهاز") or "-").strip()
            vals_rtl = [
                str(r_po.get("العلب المطلوبة") or "-"),
                str(r_po.get("الوحدة") or "-"),
                f"{int(round(float(r_po.get('الكمية المطلوبة') or 0))):,}",
                dev_merged,
                str(r_po.get("الصنف") or "-"),
                str(i_r)
            ]
            pdf.set_x(12)
            for val_s, cw in zip(vals_rtl, col_widths_po):
                pdf.cell(cw, row_h, _t(val_s), border=1, align="C", fill=True)
            pdf.ln(row_h)

        _draw_signature_and_footer()

    out = pdf.output()
    if isinstance(out, (bytes, bytearray)):
        return bytes(out)
    return str(out).encode("latin1", errors="replace")

def _clean_ui_text(val, fallback: str = "-") -> str:
    """تنظيف أي قيمة للعرض في الواجهة بحيث لا تظهر None أو NaN أو nan مطلقاً."""
    if val is None:
        return fallback
    try:
        if pd.isna(val):
            return fallback
    except Exception:
        pass
    s = str(val).strip()
    if not s or s.lower() in ("none", "nan", "null", "nat"):
        return fallback
    return s

def _pdf_safe_str(val, fallback: str = "-") -> str:
    if val is None:
        return fallback
    try:
        if pd.isna(val):
            return fallback
    except Exception:
        pass
    s = str(val).strip()
    if not s or s.lower() in ("nan", "none", "null", "nat"):
        return fallback
    return s

def generate_auto_transfer_pdf(df_auto: pd.DataFrame, loc_name: str, target_month_label: str) -> bytes:
    """
    توليد PDF رسمي لطلبية (إذن الصرف أوتوميشن):
    - العنوان: طلبية شهر {الشهر التالي} الخاصة بـ {الفرع/الوحدة}
    - الأعمدة: م | اسم الصنف | الجهاز / الماركة | الكمية المطلوبة بالعلبة | الكمية المطلوبة بالوحدة
    """
    if df_auto is None or df_auto.empty:
        return b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<< /Root 1 0 R >>\n%%EOF"

    font_path = _find_local_arabic_font()
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=22)

    use_ar_font = False
    font_name = "ArFont"
    if font_path and os.path.exists(font_path):
        try:
            pdf.add_font(font_name, "", font_path)
            pdf.set_font(font_name, size=11)
            use_ar_font = True
        except Exception:
            try:
                pdf.add_font(font_name, "", font_path, uni=True)
                pdf.set_font(font_name, size=11)
                use_ar_font = True
            except Exception:
                use_ar_font = False
                font_name = "Helvetica"
                pdf.set_font(font_name, size=11)
    else:
        font_name = "Helvetica"
        pdf.set_font(font_name, size=11)

    def _f_sz(sz):
        pdf.set_font(font_name, size=sz)

    def _t(s):
        return _safe_ar_cell_text(_pdf_safe_str(s, "-"), use_ar_font)

    pdf.add_page()
    pdf.set_text_color(14, 77, 146)
    _f_sz(15)
    title_txt = f"طلبية شهر {target_month_label} الخاصة بـ {loc_name}"
    pdf.cell(0, 10, _t(title_txt), new_x="LMARGIN", new_y="NEXT", align="C")

    pdf.set_text_color(71, 85, 105)
    _f_sz(10.5)
    pdf.cell(0, 7, _t(f"تاريخ الإصدار: {date.today().strftime('%Y-%m-%d')}"), new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(3)

    cols_rtl = [
        "الكمية المطلوبة بالوحدة",
        "الكمية المطلوبة بالعلبة",
        "الجهاز / الماركة",
        "اسم الصنف",
        "م"
    ]
    col_widths = [38.0, 38.0, 52.0, 48.0, 12.0]
    row_h = 8.5

    pdf.set_fill_color(14, 77, 146)
    pdf.set_text_color(255, 255, 255)
    _f_sz(10.5)
    pdf.set_x(11)
    for col_name, cw in zip(cols_rtl, col_widths):
        pdf.cell(cw, row_h, _t(col_name), border=1, align="C", fill=True)
    pdf.ln(row_h)

    pdf.set_text_color(15, 23, 42)
    _f_sz(10)
    for idx_r, (_, row_r) in enumerate(df_auto.iterrows(), start=1):
        if pdf.get_y() > 258:
            pdf.add_page()
            pdf.set_fill_color(14, 77, 146)
            pdf.set_text_color(255, 255, 255)
            _f_sz(10.5)
            pdf.set_x(11)
            for col_name, cw in zip(cols_rtl, col_widths):
                pdf.cell(cw, row_h, _t(col_name), border=1, align="C", fill=True)
            pdf.ln(row_h)
            pdf.set_text_color(15, 23, 42)
            _f_sz(10)

        fill_b = (idx_r % 2 == 0)
        pdf.set_fill_color(241, 245, 249) if fill_b else pdf.set_fill_color(255, 255, 255)
        vals = [
            _pdf_safe_str(row_r.get("الكمية المطلوبة بالوحدة"), "-"),
            _pdf_safe_str(row_r.get("الكمية المطلوبة بالعلبة"), "-"),
            _pdf_safe_str(row_r.get("الجهاز / الماركة"), "-"),
            _pdf_safe_str(row_r.get("اسم الصنف"), "-"),
            str(idx_r)
        ]
        pdf.set_x(11)
        for val_s, cw in zip(vals, col_widths):
            pdf.cell(cw, row_h, _t(val_s), border=1, align="C", fill=True)
        pdf.ln(row_h)

    out = pdf.output()
    if isinstance(out, (bytes, bytearray)):
        return bytes(out)
    return str(out).encode("latin1", errors="replace")

def generate_orders_pdf_by_supplier(df_ord_in: pd.DataFrame) -> bytes:
    """
    توليد PDF رسمي لزر (تحميل PDF) في شاشة الطلبيات:
    - ترويسة بجدول/إطارين متقابلين (يمين: بيانات المعمل، يسار: البيانات الضريبية، الوسط فارغ للوجو)
    - كل مورد في صفحة مستقلة
    - السادة شركة {المورد}
    - تحية طيبة وبعد، في منتصف السطر وتحتها خط
    - نرجو من سيادتكم التكرم بتوريد الأصناف الموضحة في الجدول التالي:
    - جدول الأعمدة: م | الصنف | الجهاز / الماركة (الشركة المصنعة - كود الجهاز) | الكمية المطلوبة
    - الفوتر: توقيع (مدير المعامل) + مسافة + (د. محمد النصيري عبده النصيري) + تاريخ اليوم على اليسار، والعنوان في الأسفل
    """
    if df_ord_in is None or df_ord_in.empty:
        return b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<< /Root 1 0 R >>\n%%EOF"

    font_path = _find_local_arabic_font()
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=24)

    use_ar_font = False
    font_name = "ArFont"
    if font_path and os.path.exists(font_path):
        try:
            pdf.add_font(font_name, "", font_path)
            pdf.set_font(font_name, size=11)
            use_ar_font = True
        except Exception:
            try:
                pdf.add_font(font_name, "", font_path, uni=True)
                pdf.set_font(font_name, size=11)
                use_ar_font = True
            except Exception:
                use_ar_font = False
                font_name = "Helvetica"
                pdf.set_font(font_name, size=11)
    else:
        font_name = "Helvetica"
        pdf.set_font(font_name, size=11)

    def _f_sz(sz):
        pdf.set_font(font_name, size=sz)

    def _t(s):
        return _safe_ar_cell_text(_pdf_safe_str(s, "-"), use_ar_font)

    def _draw_header_boxes():
        top_y = 10
        box_h = 26
        pdf.set_draw_color(14, 77, 146)
        pdf.set_line_width(0.45)
        pdf.set_text_color(15, 23, 42)

        # Left 3-row mini table (Tax info) — pulled toward left edge
        tax_rows = [
            ("تسجيل ضريبي", "761004653"),
            ("تاريخ الإصدار", "2024/02/01"),
            ("كود النشاط", "8690"),
        ]
        r_h = box_h / 3.0
        _f_sz(9.0)
        # Swap label and value columns while keeping exact outer alignment for pre-printed logo
        for idx_r, (lbl, val) in enumerate(tax_rows):
            y_cur = top_y + idx_r * r_h
            pdf.set_xy(10, y_cur + 1.2)
            pdf.cell(30, r_h - 2, _t(f"{val} :"), align="R")
            pdf.set_xy(40, y_cur + 1.2)
            pdf.cell(28, r_h - 2, _t(lbl), align="L")

        # Center area left completely open (no box) for pre-printed logo

        # Right side lab details — plain text without any border/box, pulled toward right edge
        lab_rows = [
            "معامل التحاليل الطبية وأبحاث الدم والغدد",
            "أ.د / أسامة عبد المتعال منصور",
            "دكتوراه الكيمياء الحيوية",
        ]
        _f_sz(10.0)
        for idx_r, txt_r in enumerate(lab_rows):
            y_cur = top_y + idx_r * (r_h + 0.5)
            pdf.set_xy(136, y_cur + 0.5)
            pdf.cell(64, r_h - 1, _t(txt_r), align="R")

        pdf.set_y(top_y + box_h + 6)

    def _draw_footer_left_sig():
        prev_apb = pdf.auto_page_break
        prev_b_margin = pdf.b_margin
        pdf.set_auto_page_break(auto=False, margin=5)

        sig_x = 12
        sig_w = 82
        sig_y = 238

        pdf.set_text_color(15, 23, 42)
        _f_sz(11.5)
        pdf.set_xy(sig_x, sig_y)
        pdf.cell(sig_w, 6, _t("مدير المعامل"), align="C")

        # Space for signature
        _f_sz(11)
        pdf.set_xy(sig_x, sig_y + 15)
        pdf.cell(sig_w, 6, _t("د. محمد النصيري عبده النصيري"), align="C")

        _f_sz(10)
        pdf.set_text_color(71, 85, 105)
        pdf.set_xy(sig_x, sig_y + 21.5)
        pdf.cell(sig_w, 5.5, _t(date.today().strftime("%Y-%m-%d")), align="C")

        pdf.set_draw_color(203, 213, 225)
        pdf.set_line_width(0.35)
        pdf.line(12, 278, 198, 278)
        _f_sz(9.5)
        pdf.set_text_color(51, 65, 85)
        pdf.set_xy(12, 280)
        pdf.cell(186, 6, _t("78 شارع طلعت حرب، مدينة العمال، إمبابة، الجيزة"), align="C")

        pdf.set_auto_page_break(auto=prev_apb, margin=prev_b_margin)

    df_work = df_ord_in.copy()
    if "المورد" not in df_work.columns:
        df_work["المورد"] = "-"
    df_work["_sup_clean"] = df_work["المورد"].apply(lambda x: _pdf_safe_str(x, "-"))

    # Visual RTL columns: الكمية المطلوبة | الجهاز / الماركة | الصنف | م
    cols_po = ["الكمية المطلوبة", "الجهاز / الماركة", "الصنف", "م"]
    col_widths_po = [36.0, 68.0, 68.0, 14.0]
    row_h = 8.5

    for sup_lbl, grp_df in df_work.groupby("_sup_clean", sort=True):
        grp_df = grp_df.sort_values(by="الصنف", key=lambda s: s.astype(str).str.strip().str.casefold())

        pdf.add_page()
        _draw_header_boxes()

        pdf.set_text_color(14, 77, 146)
        _f_sz(12.5)
        sup_clean_hdr = "" if (not sup_lbl or str(sup_lbl).strip() in ("-", "None", "nan")) else str(sup_lbl).strip()
        greeting_txt = f"السادة شركة {sup_clean_hdr}" if sup_clean_hdr else "السادة"
        pdf.cell(0, 7, _t(greeting_txt), new_x="LMARGIN", new_y="NEXT", align="R")

        pdf.set_text_color(30, 41, 59)
        _f_sz(11.5)
        pdf.cell(0, 7, _t("تحية طيبة وبعد،"), new_x="LMARGIN", new_y="NEXT", align="C")

        pdf.ln(1)
        _f_sz(11)
        pdf.cell(0, 7, _t("نرجو من سيادتكم التكرم بتوريد الأصناف الموضحة في الجدول التالي:"), new_x="LMARGIN", new_y="NEXT", align="R")
        pdf.ln(3)

        pdf.set_fill_color(14, 77, 146)
        pdf.set_text_color(255, 255, 255)
        _f_sz(11)
        pdf.set_x(12)
        for col_name, cw in zip(cols_po, col_widths_po):
            pdf.cell(cw, row_h, _t(col_name), border=1, align="C", fill=True)
        pdf.ln(row_h)

        pdf.set_text_color(15, 23, 42)
        _f_sz(10.5)
        for i_r, (_, r_po) in enumerate(grp_df.iterrows(), start=1):
            if pdf.get_y() > 226:
                _draw_footer_left_sig()
                pdf.add_page()
                _draw_header_boxes()
                pdf.set_fill_color(14, 77, 146)
                pdf.set_text_color(255, 255, 255)
                _f_sz(11)
                pdf.set_x(12)
                for col_name, cw in zip(cols_po, col_widths_po):
                    pdf.cell(cw, row_h, _t(col_name), border=1, align="C", fill=True)
                pdf.ln(row_h)
                pdf.set_text_color(15, 23, 42)
                _f_sz(10.5)

            fill_b = (i_r % 2 == 0)
            pdf.set_fill_color(241, 245, 249) if fill_b else pdf.set_fill_color(255, 255, 255)

            manuf_s = _pdf_safe_str(r_po.get("الشركة المصنعة"), "")
            dev_s = _pdf_safe_str(r_po.get("كود الجهاز"), "")
            if manuf_s != "-" and manuf_s and dev_s != "-" and dev_s:
                dev_brand = f"{manuf_s} - {dev_s}"
            elif manuf_s != "-" and manuf_s:
                dev_brand = manuf_s
            elif dev_s != "-" and dev_s:
                dev_brand = dev_s
            else:
                dev_brand = _pdf_safe_str(r_po.get("الجهاز") or r_po.get("الشركة المصنعة وكود الجهاز"), "-")

            qty_s = _pdf_safe_str(r_po.get("الكمية المطلوبة"), "-")
            item_s = _pdf_safe_str(r_po.get("الصنف"), "-")

            vals_rtl = [qty_s, dev_brand, item_s, str(i_r)]
            pdf.set_x(12)
            for val_s, cw in zip(vals_rtl, col_widths_po):
                pdf.cell(cw, row_h, _t(val_s), border=1, align="C", fill=True)
            pdf.ln(row_h)

        _draw_footer_left_sig()

    out = pdf.output()
    if isinstance(out, (bytes, bytearray)):
        return bytes(out)
    return str(out).encode("latin1", errors="replace")

def generate_orders_excel_by_supplier(df_ord_in: pd.DataFrame) -> bytes:
    """توليد ملف Excel حقيقي (.xlsx) لطلبيات الشركات مع تنسيق منظم وشيت لكل مورد أو شيت مجمع."""
    if df_ord_in is None or df_ord_in.empty:
        df_empty = pd.DataFrame(columns=["المورد", "الصنف", "التصنيف", "الشركة المصنعة", "كود الجهاز", "الكمية المطلوبة"])
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            df_empty.to_excel(writer, index=False, sheet_name="الطلبيات")
        return buf.getvalue()

    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

        wb = openpyxl.Workbook()
        ws_all = wb.active
        ws_all.title = "الطلبيات"
        ws_all.sheet_view.rightToLeft = True

        hdr_fill = PatternFill(start_color="0E4D92", end_color="0E4D92", fill_type="solid")
        hdr_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        zebra_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
        thin_side = Side(border_style="thin", color="CBD5E1")
        border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

        cols_out = ["م", "المورد", "الصنف", "التصنيف", "الشركة المصنعة", "كود الجهاز", "النسبة %", "الكمية المطلوبة"]
        ws_all.append(cols_out)
        for col_idx in range(1, len(cols_out) + 1):
            c = ws_all.cell(row=1, column=col_idx)
            c.fill = hdr_fill
            c.font = hdr_font
            c.alignment = Alignment(horizontal="center", vertical="center")
            c.border = border

        for i, (_, r) in enumerate(df_ord_in.iterrows(), start=1):
            row_vals = [
                i,
                _clean_ui_text(r.get("المورد")),
                _clean_ui_text(r.get("الصنف")),
                _clean_ui_text(r.get("التصنيف")),
                _clean_ui_text(r.get("الشركة المصنعة")),
                _clean_ui_text(r.get("كود الجهاز")),
                _clean_ui_text(r.get("النسبة %")),
                _clean_ui_text(r.get("الكمية المطلوبة")),
            ]
            ws_all.append(row_vals)
            for col_idx in range(1, len(cols_out) + 1):
                c = ws_all.cell(row=i + 1, column=col_idx)
                c.alignment = Alignment(horizontal="center", vertical="center")
                c.border = border
                if i % 2 == 0:
                    c.fill = zebra_fill

        col_widths = [6, 26, 28, 18, 22, 16, 12, 22]
        for idx_w, w in enumerate(col_widths, start=1):
            col_ltr = openpyxl.utils.get_column_letter(idx_w)
            ws_all.column_dimensions[col_ltr].width = w

        if "المورد" in df_ord_in.columns:
            used_titles = {"الطلبيات"}
            for sup_name, grp in df_ord_in.groupby(df_ord_in["المورد"].apply(lambda x: _clean_ui_text(x, "غير محدد")), sort=True):
                safe_title = "".join(ch for ch in str(sup_name) if ch not in "[]:*?/\\")[:28].strip() or "مورد"
                base_title = safe_title
                counter = 2
                while safe_title in used_titles:
                    safe_title = f"{base_title[:24]}_{counter}"
                    counter += 1
                used_titles.add(safe_title)

                ws_s = wb.create_sheet(title=safe_title)
                ws_s.sheet_view.rightToLeft = True
                s_cols = ["م", "الصنف", "الجهاز / الماركة", "الكمية المطلوبة"]
                ws_s.append(s_cols)
                for col_idx in range(1, len(s_cols) + 1):
                    c = ws_s.cell(row=1, column=col_idx)
                    c.fill = hdr_fill
                    c.font = hdr_font
                    c.alignment = Alignment(horizontal="center", vertical="center")
                    c.border = border

                grp_sorted = grp.sort_values(by="الصنف", key=lambda s: s.astype(str).str.strip().str.casefold())
                for j, (_, r) in enumerate(grp_sorted.iterrows(), start=1):
                    manuf_s = _clean_ui_text(r.get("الشركة المصنعة"), "")
                    dev_s = _clean_ui_text(r.get("كود الجهاز"), "")
                    if manuf_s != "-" and manuf_s and dev_s != "-" and dev_s:
                        dev_brand = f"{manuf_s} - {dev_s}"
                    elif manuf_s != "-" and manuf_s:
                        dev_brand = manuf_s
                    elif dev_s != "-" and dev_s:
                        dev_brand = dev_s
                    else:
                        dev_brand = "-"
                    ws_s.append([j, _clean_ui_text(r.get("الصنف")), dev_brand, _clean_ui_text(r.get("الكمية المطلوبة"))])
                    for col_idx in range(1, len(s_cols) + 1):
                        c = ws_s.cell(row=j + 1, column=col_idx)
                        c.alignment = Alignment(horizontal="center", vertical="center")
                        c.border = border
                        if j % 2 == 0:
                            c.fill = zebra_fill
                for idx_w, w in enumerate([6, 32, 34, 24], start=1):
                    ws_s.column_dimensions[openpyxl.utils.get_column_letter(idx_w)].width = w

        out_buf = io.BytesIO()
        wb.save(out_buf)
        return out_buf.getvalue()
    except Exception:
        return df_ord_in.to_csv(index=False).encode("utf-8-sig")

def build_supplier_po_excel_df(df_po: pd.DataFrame, supplier_name: str, months_cover: int) -> pd.DataFrame:
    rows_out = []
    for idx_i, (_, r_po) in enumerate(df_po.iterrows(), start=1):
        rows_out.append({
            "م": idx_i,
            "الصنف": str(r_po.get("الصنف") or "-"),
            "الشركة المصنعة": str(r_po.get("الشركة المصنعة") or "-"),
            "كود الجهاز": str(r_po.get("كود الجهاز") or "-"),
            "الكمية المطلوبة": float(r_po.get("الكمية المطلوبة") or 0),
            "الوحدة": str(r_po.get("الوحدة") or "-"),
            "السعر (يُملأ بواسطة الشركة)": "",
            "الإجمالي (يُملأ بواسطة الشركة)": ""
        })
    return pd.DataFrame(rows_out)


def render_export_buttons(df_export: pd.DataFrame, base_filename: str, report_title: str, subtitle_info: str = "", key_prefix: str = "exp"):
    if df_export is None or df_export.empty:
        return
    st.markdown("<br>", unsafe_allow_html=True)
    csv_bytes = df_export.to_csv(index=False).encode("utf-8-sig")
    pdf_bytes = generate_pdf_report(df_export, report_title, subtitle_info)

    c_ex, c_pdf = st.columns([1, 1])
    with c_ex:
        st.download_button(
            "📥 تحميل التقرير (Excel / CSV)",
            data=csv_bytes,
            file_name=f"{base_filename}.csv",
            mime="text/csv",
            type="primary",
            key=f"{key_prefix}_csv"
        )
    with c_pdf:
        st.download_button(
            "📄 تحميل التقرير (PDF)",
            data=pdf_bytes,
            file_name=f"{base_filename}.pdf",
            mime="application/pdf",
            type="secondary",
            key=f"{key_prefix}_pdf"
        )

@st.cache_resource
def init_supabase():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

try:
    supabase = init_supabase()
except Exception:
    st.error("⚠️ لم يتم ضبط مفاتيح الاتصال بقاعدة البيانات (Secrets) بعد.")
    st.stop()

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def log_user_action(actor: dict, action_type: str, page_name: str, details: str, location_name: str = ""):
    if not actor:
        return
    try:
        supabase.table("audit_logs").insert({
            "user_id": int(actor["id"]) if actor.get("id") is not None else None,
            "username": str(actor.get("username") or ""),
            "full_name": str(actor.get("full_name") or ""),
            "role": str(actor.get("role") or ""),
            "action_type": str(action_type),
            "page_name": str(page_name),
            "location_name": str(location_name),
            "details": str(details)
        }).execute()
    except Exception:
        pass

def issue_transfer_request_by_id(req_id: int, actor: dict):
    req_rows = supabase.table("transfer_requests").select("*, locations!transfer_requests_to_location_id_fkey(name), items(name, unit_name), suppliers(name), batches(lot_number)").eq("id", int(req_id)).execute().data or []
    if not req_rows:
        return False
    req = req_rows[0]
    if req.get("status") != "approved_ready_to_issue":
        return False

    m_inv_list = supabase.table("inventory").select("*").eq("location_id", 1).eq("batch_id", req["batch_id"]).execute().data or []
    if m_inv_list:
        m_inv = m_inv_list[0]
        new_m_kits = float(m_inv["kits_available"]) - float(req["kits_requested"])
        new_m_tests = float(m_inv["tests_available"]) - float(req["tests_requested"])
        supabase.table("inventory").update({
            "kits_available": max(0.0, new_m_kits),
            "tests_available": max(0.0, new_m_tests)
        }).eq("id", m_inv["id"]).execute()

    sub_inv_res = supabase.table("inventory").select("*").eq("location_id", req["to_location_id"]).eq("batch_id", req["batch_id"]).execute().data or []
    if sub_inv_res:
        s_inv = sub_inv_res[0]
        supabase.table("inventory").update({
            "kits_available": float(s_inv["kits_available"]) + float(req["kits_requested"]),
            "tests_available": float(s_inv["tests_available"]) + float(req["tests_requested"])
        }).eq("id", s_inv["id"]).execute()
    else:
        supabase.table("inventory").insert({
            "location_id": req["to_location_id"],
            "batch_id": req["batch_id"],
            "kits_available": float(req["kits_requested"]),
            "tests_available": float(req["tests_requested"])
        }).execute()

    supabase.table("transfer_requests").update({
        "status": "issued",
        "issued_by": int(actor["id"]),
        "issued_at": datetime.now().isoformat()
    }).eq("id", int(req_id)).execute()

    to_loc_n = req["locations"]["name"] if req.get("locations") else str(req["to_location_id"])
    it_n = req["items"]["name"] if req.get("items") else str(req["item_id"])
    u_n = req["items"]["unit_name"] if req.get("items") else "علبة"
    lot_n = req["batches"]["lot_number"] if req.get("batches") else "-"
    log_user_action(
        actor,
        "تنفيذ صرف إذن",
        "أذونات الصرف المعتمدة",
        f"صرف {req['kits_requested']} {u_n} ({req['tests_requested']} اختبار/قطعة) من صنف ({it_n}) تشغيلة ({lot_n}) إلى ({to_loc_n})",
        to_loc_n
    )
    return True

def reject_approved_request_by_id(req_id: int, actor: dict):
    req_rows = (
        supabase.table("transfer_requests")
        .select("*, locations!transfer_requests_to_location_id_fkey(name), items(name, unit_name), batches(lot_number)")
        .eq("id", int(req_id))
        .execute()
        .data
        or []
    )
    if not req_rows:
        return False
    req = req_rows[0]
    if req.get("status") != "approved_ready_to_issue":
        return False

    supabase.table("transfer_requests").update({
        "status": "rejected",
        "rejected_by": int(actor["id"]),
        "rejected_at": datetime.now().isoformat()
    }).eq("id", int(req_id)).execute()

    to_loc_n = req["locations"]["name"] if req.get("locations") else str(req["to_location_id"])
    it_n = req["items"]["name"] if req.get("items") else str(req["item_id"])
    u_n = req["items"]["unit_name"] if req.get("items") else "علبة"
    lot_n = req["batches"]["lot_number"] if req.get("batches") else "-"
    log_user_action(
        actor,
        "Reject إذن صرف معتمد",
        "صرف من المخزن الرئيسي",
        f"رفض (Reject) إذن صرف معتمد #{req['id']} لصنف ({it_n}) تشغيلة ({lot_n}) كمية ({fmt_num_exact(float(req['kits_requested'] or 0))} {u_n}) وإعادته للمخزن دون صرف",
        to_loc_n
    )
    return True

def render_approved_requests_storekeeper_view(key_prefix: str = "sk_app"):
    approved_res = supabase.table("transfer_requests").select(
        "*, locations!transfer_requests_to_location_id_fkey(name), items(name, variant, unit_name, sub_unit_name), suppliers(name), batches(lot_number, expiry_date, tests_per_kit, manufacturer_name, device_code)"
    ).eq("status", "approved_ready_to_issue").execute()
    all_approved = approved_res.data or []

    if not all_approved:
        st.info("✅ لا توجد أذونات صرف معتمدة من المدير العام بانتظار الصرف حالياً.")
        return

    # تقييد الوحدات الظاهرة حسب صلاحية المستخدم (المشرف/الموظف يرى فرعه أو وحدته فقط)
    all_loc_names = sorted(
        list({r["locations"]["name"] for r in all_approved if r.get("locations") and r["locations"].get("name")}),
        key=_alpha_key
    )
    allowed_issue_loc_ids = get_allowed_main_issue_location_ids(user)
    if allowed_issue_loc_ids is not None:
        loc_name_to_ids = {}
        for r in all_approved:
            loc_obj = r.get("locations") or {}
            ln = loc_obj.get("name")
            lid = r.get("to_location_id")
            if ln and lid is not None:
                loc_name_to_ids.setdefault(ln, set()).add(int(lid))
        loc_opts = [
            ln for ln in all_loc_names
            if (loc_name_to_ids.get(ln, set()) & allowed_issue_loc_ids)
        ]
        if not loc_opts:
            st.info(f"✅ لا توجد أذونات صرف معتمدة متاحة لصلاحياتك ({user_loc_name}) حالياً.")
            return
    else:
        loc_opts = all_loc_names

    if not loc_opts:
        st.info("✅ لا توجد أذونات صرف معتمدة بانتظار الصرف حالياً.")
        return

    sel_loc_key = f"{key_prefix}_selected_loc_btn"
    if sel_loc_key not in st.session_state or st.session_state[sel_loc_key] not in loc_opts:
        st.session_state[sel_loc_key] = loc_opts[0]
    sel_loc = st.session_state[sel_loc_key]

    # تصغير أزرار الوحدات ورفعها للأعلى بدون زر "الكل"
    st.markdown("""
    <style>
    .sk-loc-btn-row .stButton > button {
        height: 30px !important;
        min-height: 30px !important;
        max-height: 30px !important;
        padding: 2px 8px !important;
        font-size: 12px !important;
        font-weight: 800 !important;
        border-radius: 8px !important;
    }
    </style>
    """, unsafe_allow_html=True)

    loc_counts = {}
    for r in all_approved:
        if r.get("locations") and r["locations"].get("name"):
            ln = r["locations"]["name"]
            loc_counts[ln] = loc_counts.get(ln, 0) + 1

    st.markdown("<div class='sk-loc-btn-row'>", unsafe_allow_html=True)
    btn_per_row = 8
    for i in range(0, len(loc_opts), btn_per_row):
        row_opts = loc_opts[i:i + btn_per_row]
        b_cols = st.columns(max(len(row_opts), 1), gap="small")
        for col_obj, opt_name in zip(b_cols, row_opts):
            with col_obj:
                is_active = (sel_loc == opt_name)
                cnt = loc_counts.get(opt_name, 0)
                if st.button(
                    f"{opt_name} ({cnt})",
                    key=f"{key_prefix}_loc_btn_{opt_name}",
                    type="primary" if is_active else "secondary",
                    use_container_width=True
                ):
                    st.session_state[sel_loc_key] = opt_name
                    st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    loc_sub_list = [
        r for r in all_approved
        if r.get("locations") and r["locations"]["name"] == sel_loc
    ]
    item_opts = ["الكل"] + sorted(
        list({r["items"]["name"] for r in loc_sub_list if r.get("items") and r["items"].get("name")}),
        key=_alpha_key
    )
    sel_item = st.selectbox("🧪 تصفية حسب الصنف:", item_opts, key=f"{key_prefix}_item_flt")

    filtered_approved = [
        r for r in loc_sub_list
        if sel_item == "الكل" or (r.get("items") and r["items"]["name"] == sel_item)
    ]
    # ترتيب الشاشة والـ PDF أبجدياً حسب اسم الصنف
    filtered_approved = sorted(
        filtered_approved,
        key=lambda r: _alpha_key((r.get("items") or {}).get("name", ""))
    )

    if not filtered_approved:
        st.warning("لا توجد طلبات مطابقة للفلاتر المختارة.")
        return

    can_reject_approved = (user.get("role") == "general_manager")

    export_rows = []
    for req in filtered_approved:
        sub_u = "اختبار" if req["items"].get("sub_unit_name") == "تست" else (req["items"].get("sub_unit_name") or "اختبار")
        b_obj = req.get("batches") or {}
        export_rows.append({
            "المخزن الفرعي": req["locations"]["name"],
            "الصنف": req["items"]["name"],
            "الشركة المصنعة": b_obj.get("manufacturer_name") or "-",
            "كود الجهاز": b_obj.get("device_code") or "-",
            "الوحدة الكبرى": fmt_major_minor_units(req['kits_requested'], req['tests_requested'], req['items']['unit_name'], sub_u, (req.get('batches') or {}).get('tests_per_kit'))[0],
            "الوحدة الصغرى": fmt_major_minor_units(req['kits_requested'], req['tests_requested'], req['items']['unit_name'], sub_u, (req.get('batches') or {}).get('tests_per_kit'))[1],
            "رقم التشغيلة (Lot Number)": b_obj.get("lot_number") or "-",
            "الصلاحية": b_obj.get("expiry_date") or "-"
        })
    df_app_export = pd.DataFrame(export_rows)

    st.markdown("<br>", unsafe_allow_html=True)

    app_widths = [1.2, 1.1, 1.0, 0.85, 0.9, 1.0, 1.15, 0.95, 1.75 if can_reject_approved else 1.25]
    app_headers = [
        "المخزن الفرعي",
        "الصنف",
        "الشركة المصنعة",
        "كود الجهاز",
        "الوحدة الكبرى",
        "الوحدة الصغرى",
        "رقم التشغيلة (Lot Number)",
        "الصلاحية",
        "تنفيذ الصرف"
    ]
    a_hdr_cols = st.columns(app_widths)
    for idx, h_t in enumerate(app_headers):
        with a_hdr_cols[idx]:
            st.markdown(f"<div class='tbl-hdr-cell'>{h_t}</div>", unsafe_allow_html=True)

    for req in filtered_approved:
        sub_u = "اختبار" if req["items"].get("sub_unit_name") == "تست" else (req["items"].get("sub_unit_name") or "اختبار")
        maj_sk, min_sk, _, _ = fmt_major_minor_units(req['kits_requested'], req['tests_requested'], req['items']['unit_name'], sub_u, (req.get('batches') or {}).get('tests_per_kit'))
        b_obj = req.get("batches") or {}
        m_name = b_obj.get("manufacturer_name") or "-"
        d_code = b_obj.get("device_code") or "-"
        lot_n = b_obj.get("lot_number") or "-"
        exp_d = b_obj.get("expiry_date") or "-"

        r_cols = st.columns(app_widths)
        with r_cols[0]:
            st.markdown(f"<div class='tbl-row-cell' style='color:#0e4d92;'>{req['locations']['name']}</div>", unsafe_allow_html=True)
        with r_cols[1]:
            st.markdown(f"<div class='tbl-row-cell'>{req['items']['name']}</div>", unsafe_allow_html=True)
        with r_cols[2]:
            st.markdown(f"<div class='tbl-row-cell'>{m_name}</div>", unsafe_allow_html=True)
        with r_cols[3]:
            st.markdown(f"<div class='tbl-row-cell'>{d_code}</div>", unsafe_allow_html=True)
        with r_cols[4]:
            st.markdown(f"<div class='tbl-row-cell' style='color:#0e4d92; font-weight:800;'>{maj_sk}</div>", unsafe_allow_html=True)
        with r_cols[5]:
            st.markdown(f"<div class='tbl-row-cell' style='color:#0284c7; font-weight:800;'>{min_sk}</div>", unsafe_allow_html=True)
        with r_cols[6]:
            st.markdown(f"<div class='tbl-row-cell' dir='ltr'>{lot_n}</div>", unsafe_allow_html=True)
        with r_cols[7]:
            st.markdown(f"<div class='tbl-row-cell' dir='ltr'>{exp_d}</div>", unsafe_allow_html=True)
        with r_cols[8]:
            if can_reject_approved:
                b_iss, b_rej = st.columns([1.2, 1.0], gap="small")
                with b_iss:
                    if st.button("صرف من المخزن", key=f"{key_prefix}_iss_{req['id']}", type="primary", use_container_width=True):
                        if issue_transfer_request_by_id(int(req["id"]), user):
                            st.success("🎉 تم الصرف وخصم الكمية من المخزن الرئيسي وترحيلها بنجاح!")
                            st.rerun()
                with b_rej:
                    if st.button("Reject", key=f"{key_prefix}_rej_{req['id']}", use_container_width=True):
                        try:
                            reject_approved_request_by_id(int(req["id"]), user)
                        except Exception:
                            supabase.table("transfer_requests").update({"status": "rejected"}).eq("id", int(req["id"])).execute()
                        st.warning("↩️ تم Reject الإذن وإرجاعه للمخزن دون صرف.")
                        st.rerun()
            else:
                if st.button("صرف من المخزن", key=f"{key_prefix}_iss_{req['id']}", type="primary", use_container_width=True):
                    if issue_transfer_request_by_id(int(req["id"]), user):
                        st.success("🎉 تم الصرف وخصم الكمية من المخزن الرئيسي وترحيلها بنجاح!")
                        st.rerun()

    if len(filtered_approved) > 1:
        st.markdown("<br>", unsafe_allow_html=True)
        if can_reject_approved:
            _, all_iss_col, all_rej_col, _ = st.columns([1.0, 1.4, 1.4, 1.0], gap="small")
            with all_iss_col:
                if st.button(f"صرف من المخزن ({len(filtered_approved)} طلب)", type="primary", key=f"{key_prefix}_iss_all", use_container_width=True):
                    for req in filtered_approved:
                        issue_transfer_request_by_id(int(req["id"]), user)
                    st.success(f"🎉 تم تنفيذ وصرف {len(filtered_approved)} طلب بنجاح!")
                    st.rerun()
            with all_rej_col:
                if st.button(f"Reject all ({len(filtered_approved)} طلب)", key=f"{key_prefix}_rej_all", use_container_width=True):
                    for req in filtered_approved:
                        try:
                            reject_approved_request_by_id(int(req["id"]), user)
                        except Exception:
                            supabase.table("transfer_requests").update({"status": "rejected"}).eq("id", int(req["id"])).execute()
                    st.warning(f"↩️ تم Reject all ({len(filtered_approved)} طلب) وإرجاعها للمخزن دون صرف.")
                    st.rerun()
        else:
            _, all_mid, _ = st.columns([1.5, 1.5, 1.5])
            with all_mid:
                if st.button(f"صرف من المخزن ({len(filtered_approved)} طلب)", type="primary", key=f"{key_prefix}_iss_all", use_container_width=True):
                    for req in filtered_approved:
                        issue_transfer_request_by_id(int(req["id"]), user)
                    st.success(f"🎉 تم تنفيذ وصرف {len(filtered_approved)} طلب بنجاح!")
                    st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    _, dl_c1, dl_c2, _ = st.columns([1.6, 1.3, 1.3, 1.6], gap="small")
    with dl_c1:
        st.download_button(
            "إذن الصرف (PDF)",
            data=generate_pdf_report(
                df_app_export,
                "أذونات الصرف المعتمدة للطباعة",
                f"الجهة: {sel_loc} | الصنف: {sel_item} | التاريخ: {date.today()}"
            ),
            file_name=f"approved_transfers_{sel_loc}_{sel_item}_{date.today()}.pdf",
            mime="application/pdf",
            type="secondary",
            key=f"{key_prefix}_pdf_btn",
            use_container_width=True
        )
    with dl_c2:
        st.download_button(
            "إذن الصرف (Excel)",
            data=df_app_export.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"approved_transfers_{sel_loc}_{sel_item}_{date.today()}.csv",
            mime="text/csv",
            type="primary",
            key=f"{key_prefix}_csv_btn",
            use_container_width=True
        )

# =========================================================================
# نظام تسجيل الدخول
# =========================================================================
if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:
    st.markdown("""
    <style>
        .stApp {
            background: radial-gradient(circle at top right, #bae6fd 0%, #f0f9ff 45%, #e0e7ff 100%) !important;
        }
        .login-header-box {
            max-width: 410px !important;
            margin: 20px auto 16px auto !important;
            text-align: center !important;
            display: flex !important;
            justify-content: center !important;
            align-items: center !important;
        }
        .login-header-title {
            text-align: center !important;
            width: 100% !important;
            background: linear-gradient(90deg, #0e4d92, #0284c7);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 32px !important;
            font-weight: 800 !important;
            margin: 0 !important;
            padding: 0 !important;
        }
        [data-testid="stForm"] {
            max-width: 410px !important;
            margin: 0 auto !important;
            background: rgba(255, 255, 255, 0.98) !important;
            border: 1.5px solid #bae6fd !important;
            border-top: 6px solid #0e4d92 !important;
            border-radius: 24px !important;
            padding: 32px 28px !important;
            box-shadow: 0 20px 40px rgba(14, 77, 146, 0.14) !important;
        }
        [data-testid="stForm"] [data-testid="stWidgetLabel"] {
            display: flex !important;
            justify-content: center !important;
            align-items: center !important;
            width: 100% !important;
            text-align: center !important;
        }
        [data-testid="stForm"] [data-testid="stWidgetLabel"] p {
            text-align: center !important;
            width: 100% !important;
            font-size: 19px !important;
            font-weight: 800 !important;
            color: #0e4d92 !important;
            margin-bottom: 6px !important;
        }
        [data-testid="stForm"] [data-baseweb="input"] {
            background-color: #f0f9ff !important;
            border: 1.5px solid #7dd3fc !important;
            border-radius: 14px !important;
            transition: all 0.2s ease !important;
        }
        [data-testid="stForm"] [data-baseweb="input"]:focus-within {
            border-color: #0284c7 !important;
            box-shadow: 0 0 0 3px rgba(2, 132, 199, 0.2) !important;
            background-color: #ffffff !important;
        }
        [data-testid="stForm"] input {
            text-align: center !important;
            font-size: 18px !important;
            font-weight: 700 !important;
            padding: 10px !important;
            color: #0f172a !important;
        }
        [data-testid="stForm"] [data-testid="InputInstructions"] {
            display: none !important;
        }
        [data-testid="stForm"] button[kind="secondaryFormSubmit"],
        [data-testid="stForm"] button {
            background: linear-gradient(135deg, #0e4d92 0%, #0284c7 50%, #06b6d4 100%) !important;
            color: #ffffff !important;
            font-size: 20px !important;
            font-weight: 800 !important;
            border-radius: 14px !important;
            padding: 11px 0 !important;
            border: none !important;
            margin-top: 12px !important;
            box-shadow: 0 8px 20px rgba(2, 132, 199, 0.3) !important;
            transition: transform 0.2s ease, box-shadow 0.2s ease !important;
        }
        [data-testid="stForm"] button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 12px 24px rgba(14, 77, 146, 0.38) !important;
        }
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="login-header-box"><div class="login-header-title">🧬 معامل أ.د/ أسامة عبدالمتعال</div></div>', unsafe_allow_html=True)

    with st.form("login_form"):
        username = st.text_input("اسم المستخدم")
        password = st.text_input("كلمة المرور", type="password")
        submit = st.form_submit_button("تسجيل الدخول", use_container_width=True)
        if submit:
            res = supabase.table("users").select("*, locations(name, location_type)").eq("username", username.strip()).eq("is_active", True).execute()
            if res.data and res.data[0]["password_hash"] == hash_password(password):
                st.session_state.user = res.data[0]
                log_user_action(
                    res.data[0],
                    "تسجيل دخول",
                    "تسجيل الدخول",
                    f"دخول المستخدم ({res.data[0]['username']}) إلى النظام",
                    res.data[0]["locations"]["name"] if res.data[0].get("locations") else ""
                )
                st.rerun()
            else:
                st.error("❌ اسم المستخدم أو كلمة المرور غير صحيحة، أو الحساب موقوف.")
    st.stop()

user = st.session_state.user
role = user["role"]
user_loc_id = user["location_id"]
user_loc_name = user["locations"]["name"] if user.get("locations") else "غير محدد"

# =========================================================================
# إدارة التنقل والصفحات (بدون قائمة جانبية يمين + فصل الصفحة الرئيسية عن الداش بورد)
# =========================================================================
ROLE_LABELS = {
    "chairman": "رئيس مجلس الإدارة",
    "vice_chairman": "نائب رئيس مجلس الإدارة",
    "general_manager": "المدير العام",
    "main_storekeeper": "أمين المخزن الرئيسي",
    "unit_supervisor": "مشرف وحدة / فرع",
    "employee": "موظف"
}

INVOICE_VIEW_ALLOWED_ROLES = {"chairman", "vice_chairman", "general_manager"}

def can_view_invoice_details(u_obj: dict) -> bool:
    if not u_obj:
        return False
    r_val = str(u_obj.get("role") or "").strip().lower()
    if r_val in INVOICE_VIEW_ALLOWED_ROLES:
        return True
    lbl_val = str(u_obj.get("role_label") or u_obj.get("job_title") or "").strip()
    return lbl_val in {
        "رئيس مجلس الإدارة",
        "نائب رئيس مجلس الإدارة",
        "المدير العام",
    }

def get_default_pages_for_role(r_name: str, store_badge_txt: str = "", gm_badge_txt: str = "") -> list:
    if r_name == "main_storekeeper":
        return [
            "🏠 الصفحة الرئيسية",
            "📊 الداش بورد",
            "🏢 المخزن الرئيسي",
            "↳ ⏳ تنبيهات تاريخ الصلاحية",
            "↳ 🔮 التنبؤ بكفاية المخزون الرئيسي",
            "↳ 🛒 الطلبيات",
            "↳ 📤 طلب من الشركات",
            "↳ 📥 إضافة فاتورة",
            "💳 فواتير الشركات",
            f"📦 صرف من المخزن الرئيسي{store_badge_txt}",
            "⚙️ التكويد",
            "📉 حساب الهدر",
            "👤 بيانات المستخدم"
        ]
    elif r_name in ["chairman", "general_manager"]:
        return [
            "🏠 الصفحة الرئيسية",
            "📊 الداش بورد",
            "🏢 المخزن الرئيسي",
            "↳ ⏳ تنبيهات تاريخ الصلاحية",
            "↳ 🔮 التنبؤ بكفاية المخزون الرئيسي",
            "↳ 🛒 الطلبيات",
            "↳ 📤 طلب من الشركات",
            "↳ 📥 إضافة فاتورة",
            "💳 فواتير الشركات",
            "🧪 المخازن الفرعية",
            "🔄 أذونات الصرف",
            "⚡ إذن الصرف أوتوميشن",
            f"📦 صرف من المخزن الرئيسي{store_badge_txt}",
            f"✍️ الموافقات{gm_badge_txt}",
            "📈 التقارير",
            "⚙️ التكويد",
            "📉 حساب الهدر",
            "👥 الإعدادات والصلاحيات",
            "👤 بيانات المستخدم"
        ]
    elif r_name == "employee":
        return [
            "🏠 الصفحة الرئيسية",
            "🧪 المخازن الفرعية",
            "👤 بيانات المستخدم"
        ]
    else:
        return [
            "🏠 الصفحة الرئيسية",
            "🧪 المخازن الفرعية",
            "↳ ⏳ تنبيهات تاريخ الصلاحية",
            "↳ 🔮 التنبؤ بكفاية المخزون الرئيسي",
            "🔄 أذونات الصرف",
            "⚡ إذن الصرف أوتوميشن",
            f"📦 صرف من المخزن الرئيسي{store_badge_txt}",
            "📉 حساب الهدر",
            "👤 بيانات المستخدم"
        ]

ALL_SYSTEM_PAGES = [
    "🏠 الصفحة الرئيسية",
    "📊 الداش بورد",
    "🏢 المخزن الرئيسي",
    "↳ ⏳ تنبيهات تاريخ الصلاحية",
    "↳ 🔮 التنبؤ بكفاية المخزون الرئيسي",
    "↳ 🛒 الطلبيات",
    "↳ 📤 طلب من الشركات",
    "↳ 📥 إضافة فاتورة",
    "💳 فواتير الشركات",
    "🧪 المخازن الفرعية",
    "🔄 أذونات الصرف",
    "⚡ إذن الصرف أوتوميشن",
    "📦 صرف من المخزن الرئيسي",
    "✍️ الموافقات",
    "📈 التقارير",
    "⚙️ التكويد",
    "📉 حساب الهدر",
    "👥 الإعدادات والصلاحيات",
    "👤 بيانات المستخدم"
]

def set_active_page(page_key: str):
    st.session_state["nav_target_page"] = normalize_page_key(page_key)

def normalize_page_key(p_str: str) -> str:
    clean = str(p_str).strip()
    if clean == "📊 الرئيسية":
        return "📊 الداش بورد"
    if clean.startswith("📦 أذونات الصرف المعتمدة") or clean.startswith("📦 صرف من المخزن الرئيسي"):
        return "📦 صرف من المخزن الرئيسي"
    if clean.startswith("✍️ الموافقات"):
        return "✍️ الموافقات"
    if clean in ["⏳ تنبيهات تاريخ الصلاحية", "🔮 التنبؤ بكفاية المخزون الرئيسي", "🛒 الطلبيات", "📤 طلب من الشركات", "📥 إضافة فاتورة"]:
        return f"↳ {clean}"
    if clean == "📉 شاشة الهدر":
        return "📉 حساب الهدر"
    if clean in ["👥 إدارة المستخدمين", "👥 إدارة المستخدمين والصلاحيات"]:
        return "👥 الإعدادات والصلاحيات"
    if clean in ["💳 متابعة فواتير الشركات", "💳 فلوس الشركات"]:
        return "💳 فواتير الشركات"
    return clean

def parse_custom_pages(raw_val) -> list:
    if not raw_val:
        return []
    if isinstance(raw_val, list):
        return [normalize_page_key(x) for x in raw_val if x]
    try:
        parsed = json.loads(raw_val)
        if isinstance(parsed, list):
            return [normalize_page_key(x) for x in parsed if x]
    except Exception:
        pass
    return [normalize_page_key(p.strip()) for p in str(raw_val).split("||") if p.strip()]

def get_effective_pages_for_user(u_obj: dict, store_badge_txt: str = "", gm_badge_txt: str = "") -> list:
    r_name = u_obj.get("role", "employee")
    default_list = get_default_pages_for_role(r_name, store_badge_txt, gm_badge_txt)
    custom_list = [p for p in parse_custom_pages(u_obj.get("allowed_pages")) if p in ALL_SYSTEM_PAGES]

    if not custom_list:
        return default_list

    custom_set = set(custom_list)
    result = []
    for p in default_list:
        norm_p = normalize_page_key(p)
        if norm_p in custom_set:
            result.append(p)
    for p in ALL_SYSTEM_PAGES:
        lbl = f"📦 صرف من المخزن الرئيسي{store_badge_txt}" if (p == "📦 أذونات الصرف المعتمدة" and store_badge_txt) else (
            f"✍️ الموافقات{gm_badge_txt}" if (p == "✍️ الموافقات" and gm_badge_txt) else p
        )
        if p in custom_set and lbl not in result:
            result.append(lbl)
    if "🏠 الصفحة الرئيسية" not in result:
        result.insert(0, "🏠 الصفحة الرئيسية")
    if "👤 بيانات المستخدم" not in result:
        result.append("👤 بيانات المستخدم")
    return result if result else default_list

approved_count_res = supabase.table("transfer_requests").select("id", count="exact").eq("status", "approved_ready_to_issue").execute()
approved_badge = f" ({approved_count_res.count})" if (approved_count_res.count and approved_count_res.count > 0) else ""

pending_gm_count_res = supabase.table("transfer_requests").select("id", count="exact").eq("status", "pending_gm").execute()
pending_gm_badge = f" ({pending_gm_count_res.count})" if (pending_gm_count_res.count and pending_gm_count_res.count > 0) else ""

menu_options = get_effective_pages_for_user(user, approved_badge, pending_gm_badge)
norm_menu_keys = [normalize_page_key(x) for x in menu_options]

if "nav_target_page" not in st.session_state or st.session_state["nav_target_page"] not in norm_menu_keys:
    st.session_state["nav_target_page"] = "🏠 الصفحة الرئيسية" if "🏠 الصفحة الرئيسية" in norm_menu_keys else norm_menu_keys[0]

selected_page = normalize_page_key(st.session_state["nav_target_page"])

# شريط علوي موحّد داخل كارت أخضر داكن بلمسة قرمزية (v21)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@600;700;800;900&family=Tajawal:wght@700;800;900&display=swap');
.main .block-container {
    padding-top: 0.45rem !important;
    padding-bottom: 1.5rem !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .top-header-card-marker) > div.element-container:has(.top-header-card-marker) {
    display: none !important;
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .top-header-card-marker) {
    background: linear-gradient(125deg, #064e3b 0%, #065f46 55%, #4c0519 100%) !important;
    border: 1.5px solid rgba(255, 255, 255, 0.18) !important;
    border-radius: 16px !important;
    padding: 12px 20px !important;
    margin-bottom: 14px !important;
    box-shadow: 0 10px 24px rgba(6, 78, 59, 0.24), 0 4px 12px rgba(76, 5, 25, 0.16) !important;
}
/* الأيقونة أولاً في RTL لتكون قبل كلمة "معامل" */
.hdr-right-brand {
    display: flex;
    flex-direction: row;
    align-items: center;
    justify-content: flex-start;
    gap: 10px;
    height: 100%;
    direction: rtl;
}
.hdr-logo-before {
    width: 40px;
    height: 40px;
    min-width: 40px;
    border-radius: 11px;
    background: linear-gradient(135deg, #ffffff 0%, #ffe4e6 100%);
    color: #881337;
    border: 1.5px solid rgba(251, 113, 133, 0.5);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 21px;
    font-weight: 900;
    box-shadow: 0 3px 8px rgba(0, 0, 0, 0.22);
    flex-shrink: 0;
}
.hdr-brand-text {
    font-family: 'Tajawal', 'Cairo', sans-serif !important;
    color: #ffffff !important;
    font-size: 20px !important;
    font-weight: 900 !important;
    margin: 0 !important;
    white-space: nowrap !important;
    letter-spacing: 0 !important;
}
/* صورة/أيقونة المستخدم قبل الاسم في RTL، والدور الوظيفي تحت كلمة النصيري */
.hdr-user-before-wrap {
    display: flex;
    flex-direction: row;
    align-items: center;
    justify-content: center;
    gap: 10px;
    direction: rtl;
}
.hdr-avatar-before {
    width: 38px;
    height: 38px;
    min-width: 38px;
    border-radius: 999px;
    background: linear-gradient(135deg, #ffe4e6 0%, #d1fae5 100%);
    color: #064e3b;
    border: 1.5px solid rgba(255, 255, 255, 0.65);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    box-shadow: 0 2px 7px rgba(0, 0, 0, 0.22);
    flex-shrink: 0;
}
.hdr-user-info-col {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    line-height: 1.25;
}
.hdr-user-title {
    font-family: 'Tajawal', 'Cairo', sans-serif !important;
    color: #ffffff !important;
    font-size: 15px !important;
    font-weight: 900 !important;
    text-align: right !important;
    white-space: nowrap !important;
}
.hdr-user-subrole {
    font-family: 'Cairo', sans-serif !important;
    color: #fecdd3 !important;
    font-size: 12px !important;
    font-weight: 800 !important;
    text-align: left !important;
    white-space: nowrap !important;
    margin-top: 2px;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .top-header-card-marker) .hdr-home-btn .stButton > button {
    background: rgba(255, 255, 255, 0.16) !important;
    color: #ffffff !important;
    border: 1.5px solid rgba(255, 255, 255, 0.38) !important;
    border-radius: 11px !important;
    height: 42px !important;
    min-height: 42px !important;
    padding: 4px 14px !important;
    box-shadow: none !important;
    white-space: nowrap !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .top-header-card-marker) .hdr-home-btn .stButton > button:hover {
    background: rgba(255, 255, 255, 0.25) !important;
    border-color: #ffffff !important;
    transform: none !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .top-header-card-marker) .hdr-home-btn .stButton > button p,
div[data-testid="stVerticalBlock"]:has(> div.element-container .top-header-card-marker) .hdr-home-btn .stButton > button span {
    font-family: 'Tajawal', 'Cairo', sans-serif !important;
    color: #ffffff !important;
    font-size: 16px !important;
    font-weight: 900 !important;
    margin: 0 !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .top-header-card-marker) .hdr-exit-btn .stButton > button {
    background: rgba(159, 18, 57, 0.62) !important;
    color: #ffe4e6 !important;
    border: 1.5px solid rgba(253, 164, 175, 0.72) !important;
    border-radius: 11px !important;
    height: 42px !important;
    min-height: 42px !important;
    padding: 4px 14px !important;
    box-shadow: none !important;
    white-space: nowrap !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 8px !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .top-header-card-marker) .hdr-exit-btn .stButton > button::before {
    content: "🚪" !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    font-size: 16px !important;
    line-height: 1 !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .top-header-card-marker) .hdr-exit-btn .stButton > button:hover {
    background: #be123c !important;
    color: #ffffff !important;
    border-color: #fda4af !important;
    transform: none !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .top-header-card-marker) .hdr-exit-btn .stButton > button p,
div[data-testid="stVerticalBlock"]:has(> div.element-container .top-header-card-marker) .hdr-exit-btn .stButton > button span {
    font-family: 'Tajawal', 'Cairo', sans-serif !important;
    color: inherit !important;
    font-size: 16px !important;
    font-weight: 900 !important;
    margin: 0 !important;
}
</style>
""", unsafe_allow_html=True)

with st.container():
    st.markdown('<span class="top-header-card-marker"></span>', unsafe_allow_html=True)
    tb_c1, tb_c2, tb_c3, tb_c4 = st.columns([2.9, 1.3, 2.7, 1.2], gap="small")
    with tb_c1:
        st.markdown("""
        <div class="hdr-right-brand">
            <div class="hdr-logo-before">🧬</div>
            <div class="hdr-brand-text">معامل أ.د. أسامة عبدالمتعال منصور</div>
        </div>
        """, unsafe_allow_html=True)
    with tb_c2:
        st.markdown('<div class="hdr-home-btn">', unsafe_allow_html=True)
        if st.button("🏠 الرئيسية", key="teal_top_home_btn", use_container_width=True):
            set_active_page("🏠 الصفحة الرئيسية")
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    with tb_c3:
        st.markdown(f"""
        <div class="hdr-user-before-wrap">
            <div class="hdr-avatar-before">👤</div>
            <div class="hdr-user-info-col">
                <div class="hdr-user-title">{user['full_name']}</div>
                <div class="hdr-user-subrole">{ROLE_LABELS.get(role, role)}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with tb_c4:
        st.markdown('<div class="hdr-exit-btn">', unsafe_allow_html=True)
        if st.button("خروج", key="teal_top_exit_btn", use_container_width=True):
            log_user_action(user, "تسجيل خروج", "الشريط العلوي", "قام المستخدم بتسجيل الخروج", user_loc_name)
            st.session_state.user = None
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

def _alpha_key(val):
    return str(val or "").strip().casefold()


def calc_boxes_25pct_rule(qty_sub: float, tpk: float) -> int:
    """
    حساب عدد العلب الكاملة فقط بدون أي جبر كسور (تم إلغاء قاعدة الـ 25%):
    - لو qty_sub <= 0 أو tpk <= 0: 0
    - غير ذلك: القسمة الصحيحة (qty_sub // tpk)
    """
    q = float(qty_sub or 0.0)
    t = float(tpk or 0.0)
    if q <= 0 or t <= 0:
        return 0
    return int(q // t)

def fmt_num_exact(val: float) -> str:
    f_val = float(val or 0.0)
    if abs(f_val - round(f_val)) < 1e-9:
        return f"{int(round(f_val)):,}"
    return f"{f_val:g}"

def fmt_major_minor_units(kits_val, tests_val, unit_name: str, sub_unit_name: str, tests_per_kit=None):
    """
    عرض موحّد للوحدة الكبرى والوحدة الصغرى بدون تكرار:
    - لو في وحدة كبرى كاملة (>= 1) ومعروف عدد الوحدات الصغرى في العلبة (tests_per_kit):
      نحسب الفائض/الباقي بعد العلب الكاملة = tests_val - (k_int * tests_per_kit)
      ولو مفيش tests_per_kit نعرض '-' في الوحدة الصغرى لتفادي تكرار إجمالي العلبة.
    - لو مفيش وحدة كبرى كاملة (< 1): نعرض '-' في الوحدة الكبرى والكمية الفعلية في الوحدة الصغرى.
    """
    k_f = float(kits_val or 0.0)
    t_f = float(tests_val or 0.0)
    k_int = int(k_f) if k_f >= 1.0 else 0
    u_lbl = str(unit_name or "علبة")
    su_lbl = "اختبار" if str(sub_unit_name or "") == "تست" else str(sub_unit_name or "اختبار")

    if k_int >= 1:
        major_txt = f"{k_int:,} {u_lbl}"
        if tests_per_kit is not None and float(tests_per_kit or 0.0) > 0:
            tpk_f = float(tests_per_kit)
            rem_t = max(0, int(round(t_f - (k_int * tpk_f))))
            if rem_t <= 0:
                minor_txt = "-"
            else:
                minor_txt = f"{rem_t:,} {su_lbl}"
        else:
            minor_txt = "-"
    else:
        major_txt = "-"
        minor_txt = f"{int(round(t_f)):,} {su_lbl}"

    return major_txt, minor_txt, k_int, t_f

LOCAL_SETTINGS_FILE = "/tmp/lab_erp_app_settings.json"

def _read_local_settings_file() -> dict:
    try:
        if os.path.exists(LOCAL_SETTINGS_FILE):
            with open(LOCAL_SETTINGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
    except Exception:
        pass
    return {}

def _write_local_settings_file(data: dict):
    try:
        with open(LOCAL_SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
    except Exception:
        pass

def _read_auto_pdf_batches() -> dict:
    loaded = {}
    db_ok = False
    try:
        res = (
            supabase.table("app_settings")
            .select("setting_key, setting_value")
            .eq("setting_key", "auto_transfer_pdf_batches")
            .limit(1)
            .execute()
        )
        if res.data and res.data[0].get("setting_value"):
            parsed = json.loads(res.data[0]["setting_value"])
            if isinstance(parsed, dict):
                loaded = parsed
                db_ok = True
    except Exception:
        db_ok = False

    if not db_ok:
        local_all = _read_local_settings_file()
        raw_local = local_all.get("auto_transfer_pdf_batches")
        if isinstance(raw_local, dict):
            loaded = raw_local

    if not loaded and isinstance(st.session_state.get("auto_transfer_pdf_batches"), dict):
        loaded = st.session_state["auto_transfer_pdf_batches"]

    st.session_state["auto_transfer_pdf_batches"] = loaded
    return loaded

def _save_auto_pdf_batches(batches_map: dict):
    clean_map = batches_map if isinstance(batches_map, dict) else {}
    st.session_state["auto_transfer_pdf_batches"] = clean_map

    local_all = _read_local_settings_file()
    local_all["auto_transfer_pdf_batches"] = clean_map
    _write_local_settings_file(local_all)

    payload = {
        "setting_key": "auto_transfer_pdf_batches",
        "setting_value": json.dumps(clean_map, ensure_ascii=False)
    }
    try:
        supabase.table("app_settings").upsert(payload, on_conflict="setting_key").execute()
    except Exception:
        try:
            existing = supabase.table("app_settings").select("id").eq("setting_key", "auto_transfer_pdf_batches").limit(1).execute().data or []
            if existing:
                supabase.table("app_settings").update({"setting_value": payload["setting_value"]}).eq("setting_key", "auto_transfer_pdf_batches").execute()
            else:
                supabase.table("app_settings").insert(payload).execute()
        except Exception:
            pass

def _record_auto_pdf_batch(loc_id: int, loc_name: str, month_label: str, req_ids: list, pdf_rows: list):
    import base64
    batches_map = _read_auto_pdf_batches()
    loc_key = str(int(loc_id))
    loc_list = batches_map.get(loc_key)
    if not isinstance(loc_list, list):
        loc_list = []

    pdf_bytes = generate_auto_transfer_pdf(pd.DataFrame(pdf_rows), loc_name, month_label)
    entry = {
        "ref": datetime.now().strftime("AUTO-%Y%m%d-%H%M%S"),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "month_label": str(month_label),
        "request_ids": [int(x) for x in req_ids if x is not None],
        "pdf_b64": base64.b64encode(pdf_bytes).decode("ascii"),
        "file_name": f"auto_transfer_{loc_name}_{month_label}_{date.today()}.pdf"
    }
    loc_list.insert(0, entry)
    batches_map[loc_key] = loc_list[:15]
    _save_auto_pdf_batches(batches_map)
    return pdf_bytes, entry["file_name"]

def get_branch_pct_settings():
    loaded = {}
    db_ok = False
    try:
        res = supabase.table("app_settings").select("setting_key, setting_value").eq("setting_key", "branch_use_pct_map").limit(1).execute()
        if res.data and res.data[0].get("setting_value"):
            parsed = json.loads(res.data[0]["setting_value"])
            if isinstance(parsed, dict):
                loaded = {str(k): bool(v) for k, v in parsed.items()}
                db_ok = True
    except Exception:
        db_ok = False

    if not db_ok:
        local_all = _read_local_settings_file()
        raw_local = local_all.get("branch_use_pct_map")
        if isinstance(raw_local, dict):
            loaded = {str(k): bool(v) for k, v in raw_local.items()}

    if not loaded and "branch_use_pct_map" in st.session_state and isinstance(st.session_state["branch_use_pct_map"], dict):
        loaded = {str(k): bool(v) for k, v in st.session_state["branch_use_pct_map"].items()}

    st.session_state["branch_use_pct_map"] = loaded
    return loaded

def save_branch_pct_settings(pct_map: dict):
    clean_map = {str(k): bool(v) for k, v in pct_map.items()}
    st.session_state["branch_use_pct_map"] = clean_map

    # Persist to local /tmp file as reliable fallback
    local_all = _read_local_settings_file()
    local_all["branch_use_pct_map"] = clean_map
    _write_local_settings_file(local_all)

    # Persist to Supabase app_settings (handle both upsert and insert/update)
    payload = {
        "setting_key": "branch_use_pct_map",
        "setting_value": json.dumps(clean_map, ensure_ascii=False)
    }
    try:
        supabase.table("app_settings").upsert(payload, on_conflict="setting_key").execute()
        return True, "supabase"
    except Exception:
        try:
            existing = supabase.table("app_settings").select("id").eq("setting_key", "branch_use_pct_map").limit(1).execute().data or []
            if existing:
                supabase.table("app_settings").update({"setting_value": payload["setting_value"]}).eq("setting_key", "branch_use_pct_map").execute()
            else:
                supabase.table("app_settings").insert(payload).execute()
            return True, "supabase"
        except Exception as e_db:
            return False, str(e_db)

def get_transfer_access_settings():
    """
    إرجاع خريطة صلاحيات أذونات الصرف لكل وحدة/فرع:
    { "<location_id>": [user_id_1, user_id_2, ...] }
    """
    loaded = {}
    db_ok = False
    try:
        res = (
            supabase.table("app_settings")
            .select("setting_key, setting_value")
            .eq("setting_key", "transfer_unit_users_map")
            .limit(1)
            .execute()
        )
        if res.data and res.data[0].get("setting_value"):
            parsed = json.loads(res.data[0]["setting_value"])
            if isinstance(parsed, dict):
                for k, v in parsed.items():
                    if isinstance(v, list):
                        loaded[str(k)] = [int(x) for x in v if str(x).isdigit() or isinstance(x, int)]
                db_ok = True
    except Exception:
        db_ok = False

    if not db_ok:
        local_all = _read_local_settings_file()
        raw_local = local_all.get("transfer_unit_users_map")
        if isinstance(raw_local, dict):
            for k, v in raw_local.items():
                if isinstance(v, list):
                    loaded[str(k)] = [int(x) for x in v if str(x).isdigit() or isinstance(x, int)]

    if not loaded and "transfer_unit_users_map" in st.session_state and isinstance(st.session_state["transfer_unit_users_map"], dict):
        loaded = {
            str(k): [int(x) for x in v]
            for k, v in st.session_state["transfer_unit_users_map"].items()
            if isinstance(v, list)
        }

    st.session_state["transfer_unit_users_map"] = loaded
    return loaded

def save_transfer_access_settings(access_map: dict):
    clean_map = {}
    for k, v in (access_map or {}).items():
        if isinstance(v, list):
            clean_map[str(k)] = sorted(list({int(x) for x in v if x is not None}))
    st.session_state["transfer_unit_users_map"] = clean_map

    local_all = _read_local_settings_file()
    local_all["transfer_unit_users_map"] = clean_map
    _write_local_settings_file(local_all)

    payload = {
        "setting_key": "transfer_unit_users_map",
        "setting_value": json.dumps(clean_map, ensure_ascii=False)
    }
    try:
        supabase.table("app_settings").upsert(payload, on_conflict="setting_key").execute()
        return True, "supabase"
    except Exception:
        try:
            existing = supabase.table("app_settings").select("id").eq("setting_key", "transfer_unit_users_map").limit(1).execute().data or []
            if existing:
                supabase.table("app_settings").update({"setting_value": payload["setting_value"]}).eq("setting_key", "transfer_unit_users_map").execute()
            else:
                supabase.table("app_settings").insert(payload).execute()
            return True, "supabase"
        except Exception as e_db:
            return False, str(e_db)

def get_allowed_transfer_location_ids(u_obj: dict) -> set | None:
    """
    إرجاع مجموعة location_id المسموح للمستخدم إنشاء أذونات صرف لها،
    أو None إذا كان له صلاحية كاملة على كل الوحدات.
    """
    if not u_obj:
        return set()
    if not is_branch_scoped_user(u_obj):
        return None

    allowed_ids = set()
    try:
        if u_obj.get("location_id") is not None:
            allowed_ids.add(int(u_obj["location_id"]))
    except Exception:
        pass

    uid = u_obj.get("id")
    if uid is not None:
        try:
            uid_int = int(uid)
            access_map = get_transfer_access_settings()
            for loc_id_str, u_ids in access_map.items():
                if uid_int in [int(x) for x in (u_ids or [])]:
                    allowed_ids.add(int(loc_id_str))
        except Exception:
            pass

    return allowed_ids

def get_main_issue_access_settings():
    """
    إرجاع خريطة صلاحيات الصرف من المخزن الرئيسي لكل وحدة/فرع:
    { "<location_id>": [user_id_1, user_id_2, ...] }
    """
    loaded = {}
    db_ok = False
    try:
        res = (
            supabase.table("app_settings")
            .select("setting_key, setting_value")
            .eq("setting_key", "main_issue_unit_users_map")
            .limit(1)
            .execute()
        )
        if res.data and res.data[0].get("setting_value"):
            parsed = json.loads(res.data[0]["setting_value"])
            if isinstance(parsed, dict):
                for k, v in parsed.items():
                    if isinstance(v, list):
                        loaded[str(k)] = [int(x) for x in v if str(x).isdigit() or isinstance(x, int)]
                db_ok = True
    except Exception:
        db_ok = False

    if not db_ok:
        local_all = _read_local_settings_file()
        raw_local = local_all.get("main_issue_unit_users_map")
        if isinstance(raw_local, dict):
            for k, v in raw_local.items():
                if isinstance(v, list):
                    loaded[str(k)] = [int(x) for x in v if str(x).isdigit() or isinstance(x, int)]

    if not loaded and "main_issue_unit_users_map" in st.session_state and isinstance(st.session_state["main_issue_unit_users_map"], dict):
        loaded = {
            str(k): [int(x) for x in v]
            for k, v in st.session_state["main_issue_unit_users_map"].items()
            if isinstance(v, list)
        }

    st.session_state["main_issue_unit_users_map"] = loaded
    return loaded

def save_main_issue_access_settings(access_map: dict):
    clean_map = {}
    for k, v in (access_map or {}).items():
        if isinstance(v, list):
            clean_map[str(k)] = sorted(list({int(x) for x in v if x is not None}))
    st.session_state["main_issue_unit_users_map"] = clean_map

    local_all = _read_local_settings_file()
    local_all["main_issue_unit_users_map"] = clean_map
    _write_local_settings_file(local_all)

    payload = {
        "setting_key": "main_issue_unit_users_map",
        "setting_value": json.dumps(clean_map, ensure_ascii=False)
    }
    try:
        supabase.table("app_settings").upsert(payload, on_conflict="setting_key").execute()
        return True, "supabase"
    except Exception:
        try:
            existing = supabase.table("app_settings").select("id").eq("setting_key", "main_issue_unit_users_map").limit(1).execute().data or []
            if existing:
                supabase.table("app_settings").update({"setting_value": payload["setting_value"]}).eq("setting_key", "main_issue_unit_users_map").execute()
            else:
                supabase.table("app_settings").insert(payload).execute()
            return True, "supabase"
        except Exception as e_db:
            return False, str(e_db)

def get_allowed_main_issue_location_ids(u_obj: dict) -> set | None:
    """
    إرجاع مجموعة location_id المسموح للمستخدم رؤية صرفها من المخزن الرئيسي،
    أو None إذا كان له صلاحية كاملة على كل الوحدات.
    """
    if not u_obj:
        return set()
    if not is_branch_scoped_user(u_obj):
        return None

    allowed_ids = set()
    try:
        if u_obj.get("location_id") is not None:
            allowed_ids.add(int(u_obj["location_id"]))
    except Exception:
        pass

    uid = u_obj.get("id")
    if uid is not None:
        try:
            uid_int = int(uid)
            access_map = get_main_issue_access_settings()
            for loc_id_str, u_ids in access_map.items():
                if uid_int in [int(x) for x in (u_ids or [])]:
                    allowed_ids.add(int(loc_id_str))
        except Exception:
            pass

    return allowed_ids

def is_branch_scoped_user(u_obj: dict) -> bool:
    """
    تحديد ما إذا كان المستخدم مقيداً بفرعه/وحدته فقط وليس له صلاحية رؤية كل الفروع.
    الأدوار الإدارية وأمين المخزن الرئيسي (أو location_id == 1) ترى الكل؛
    أي دور فرعي/تشغيلي مثل branch_manager, unit_supervisor, employee (عندما location_id != 1) يُقيد بموقعه.
    """
    if not u_obj:
        return False
    r_val = str(u_obj.get("role") or "").strip().lower()
    loc_raw = u_obj.get("location_id")
    try:
        loc_val = int(loc_raw) if loc_raw is not None else None
    except Exception:
        loc_val = None

    if r_val in ("chairman", "general_manager", "main_storekeeper"):
        return False
    if loc_val == 1:
        return False
    return loc_val is not None

def get_df(table_name, select_query="*"):
    try:
        res = supabase.table(table_name).select(select_query).order("id").execute()
        return pd.DataFrame(res.data) if res.data else pd.DataFrame()
    except Exception:
        return pd.DataFrame()

def format_coverage_duration(tests_qty: float, monthly_rate: float) -> str:
    if monthly_rate <= 0:
        return "غير محدد"
    months = tests_qty / monthly_rate
    days = round(months * 30)
    if months >= 1:
        return f"{months:.1f} شهر ({days} يوم)"
    return f"{days} يوم"

def format_coverage_months_only(tests_qty: float, monthly_rate: float) -> str:
    if monthly_rate <= 0:
        return "غير محدد"
    months = tests_qty / monthly_rate
    return f"{months:.1f} شهر"


def _safe_num_ms(val):
    f_val = float(val or 0.0)
    return int(round(f_val)) if abs(f_val - round(f_val)) < 1e-9 else f_val

def _record_destruction_action(inv_row, destroy_kits, reason_txt, actor):
    b = inv_row["batches"]
    it = b["items"]
    sup = b["suppliers"]
    tpk = float(b.get("tests_per_kit") or 1.0)
    cur_k = float(inv_row.get("kits_available") or 0.0)
    cur_t = float(inv_row.get("tests_available") or 0.0)
    d_kits = min(float(destroy_kits), cur_k)
    d_tests = int(round(d_kits * tpk))
    if d_kits >= cur_k - 1e-6:
        new_k = 0.0
        new_t = 0.0
    else:
        new_k = max(0.0, cur_k - d_kits)
        new_t = max(0.0, cur_t - d_tests)
    unit_price = float(b.get("unit_price_per_test") or 0.0)
    total_val = round(d_tests * unit_price, 2)
    sub_u = "اختبار" if it.get("sub_unit_name") == "تست" else (it.get("sub_unit_name") or "اختبار")

    supabase.table("inventory").update({
        "kits_available": _safe_num_ms(new_k),
        "tests_available": _safe_num_ms(new_t)
    }).eq("id", int(inv_row["id"])).execute()

    payload_dest = {
        "item_id": int(it["id"]),
        "batch_id": int(b["id"]),
        "supplier_id": int(sup["id"]) if sup and sup.get("id") is not None else None,
        "item_name": str(it["name"]),
        "lot_number": str(b.get("lot_number") or "-"),
        "unit_name": str(it.get("unit_name") or "علبة"),
        "sub_unit_name": str(sub_u),
        "kits_destroyed": _safe_num_ms(d_kits),
        "tests_destroyed": _safe_num_ms(d_tests),
        "unit_price": unit_price,
        "total_value": total_val,
        "reason": str(reason_txt).strip(),
        "destroyed_by": int(actor["id"])
    }
    try:
        supabase.table("destruction_logs").insert(payload_dest).execute()
    except Exception:
        pass

    log_user_action(
        actor,
        "إعدام صنف",
        "المخزن الرئيسي",
        f"إعدام {fmt_num_exact(d_kits)} {it['unit_name']} ({fmt_num_exact(d_tests)} {sub_u}) من صنف ({it['name']}) تشغيلة ({b.get('lot_number') or '-'}) | القيمة: {total_val:,.2f} ج.م | السبب: {str(reason_txt).strip()}",
        "المخزن الرئيسي"
    )
    return d_kits, d_tests, total_val, sub_u

if hasattr(st, "dialog"):
    @st.dialog("🔥 إعدام تشغيلة من المخزن الرئيسي")
    def open_destroy_dialog(inv_row, actor):
        b = inv_row["batches"]
        it = b["items"]
        cur_k = float(inv_row.get("kits_available") or 0.0)
        tpk = float(b.get("tests_per_kit") or 1.0)
        unit_price = float(b.get("unit_price_per_test") or 0.0)
        sub_u = "اختبار" if it.get("sub_unit_name") == "تست" else (it.get("sub_unit_name") or "اختبار")

        st.markdown(f"**الصنف:** {it['name']} &nbsp;|&nbsp; **التشغيلة:** `{b.get('lot_number') or '-'}` &nbsp;|&nbsp; **المتاح:** {fmt_num_exact(cur_k)} {it['unit_name']}")
        if cur_k >= 1:
            d_kits = st.number_input(
                f"الكمية المراد إعدامها ({it['unit_name']})",
                min_value=1.0,
                max_value=float(cur_k),
                value=float(int(cur_k)) if cur_k >= 1 else float(cur_k),
                step=1.0,
                key=f"dlg_dest_k_{inv_row['id']}"
            )
        else:
            d_kits = st.number_input(
                f"الكمية المراد إعدامها ({it['unit_name']})",
                min_value=0.0001,
                max_value=max(0.0001, float(cur_k)),
                value=float(cur_k),
                step=0.0001,
                format="%.4f",
                key=f"dlg_dest_kf_{inv_row['id']}"
            )
        est_tests = round(float(d_kits) * tpk, 2)
        est_val = round(est_tests * unit_price, 2)
        st.caption(f"إجمالي الوحدة الصغرى: **{fmt_num_exact(est_tests)}** {sub_u} | إجمالي القيمة التقديرية: **{est_val:,.2f} ج.م**")
        reason = st.text_area("سبب الإعدام (إلزامي)", placeholder="مثال: منتهي الصلاحية، تالف، سوء تخزين...", key=f"dlg_dest_rsn_{inv_row['id']}")
        c_ok, c_no = st.columns(2)
        with c_ok:
            if st.button("🔥 تأكيد الإعدام", type="primary", use_container_width=True, key=f"dlg_dest_ok_{inv_row['id']}"):
                if not reason.strip():
                    st.error("❌ برجاء كتابة سبب الإعدام أولاً.")
                else:
                    dk, dt, tv, su = _record_destruction_action(inv_row, d_kits, reason, actor)
                    st.success(f"🔥 تم إعدام {fmt_num_exact(dk)} {it['unit_name']} ({fmt_num_exact(dt)} {su}) بقيمة {tv:,.2f} ج.م وترحيلها لشاشة الإعدامات!")
                    st.rerun()
        with c_no:
            if st.button("إلغاء", use_container_width=True, key=f"dlg_dest_no_{inv_row['id']}"):
                st.rerun()

    @st.dialog("✏️ تحديث بيانات التشغيلة")
    def open_update_batch_dialog(inv_row, sups_df, actor):
        b = inv_row["batches"]
        it = b["items"]
        sup = b["suppliers"]
        b_id = int(b["id"])
        inv_id = int(inv_row["id"])
        cur_tpk = max(1, int(round(float(b.get("tests_per_kit") or 1.0))))
        cur_k = float(inv_row.get("kits_available") or 0.0)
        cur_unit_price = float(b.get("unit_price_per_test") or 0.0)
        sub_u = "اختبار" if it.get("sub_unit_name") == "تست" else (it.get("sub_unit_name") or "اختبار")

        st.markdown(f"**الصنف:** {it['name']} &nbsp;|&nbsp; **الوحدة الكبرى:** {it['unit_name']} &nbsp;|&nbsp; **الوحدة الصغرى:** {sub_u}")

        c1, c2 = st.columns(2)
        sup_names = sups_df["name"].tolist() if not sups_df.empty else [sup["name"]]
        sup_idx = sup_names.index(sup["name"]) if sup["name"] in sup_names else 0
        new_sup_name = c1.selectbox("الشركة الموردة", sup_names, index=sup_idx, key=f"dlg_u_sup_{b_id}")
        new_manuf = c2.text_input("الشركة المصنعة", value=str(b.get("manufacturer_name") or ""), key=f"dlg_u_man_{b_id}")

        c3, c4 = st.columns(2)
        new_lot = c3.text_input("رقم التشغيلة (Lot Number)", value=str(b.get("lot_number") or ""), key=f"dlg_u_lot_{b_id}")
        try:
            cur_exp = datetime.strptime(str(b.get("expiry_date")), "%Y-%m-%d").date()
        except Exception:
            cur_exp = date.today()
        new_exp = c4.date_input("تاريخ الصلاحية", value=cur_exp, key=f"dlg_u_exp_{b_id}")

        c5, c6 = st.columns(2)
        new_kits = c5.number_input(f"العلب المتاحة ({it['unit_name']})", min_value=0.0, value=float(cur_k), step=0.25, format="%.2f", key=f"dlg_u_k_{inv_id}")
        new_tpk = int(c6.number_input(f"عدد الـ ({sub_u}) في كل {it['unit_name']}", min_value=1, value=cur_tpk, step=1, key=f"dlg_u_tpk_{b_id}"))

        calc_tests = int(round(float(new_kits) * float(new_tpk)))
        c7, c8 = st.columns(2)
        c7.text_input(f"الكمية المتاحة ({sub_u}) — محسوبة تلقائياً", value=fmt_num_exact(calc_tests), disabled=True, key=f"dlg_u_ct_{inv_id}")
        new_unit_price = c8.number_input(f"سعر الوحدة ({sub_u}) بالجنيه", min_value=0.0, value=float(cur_unit_price), step=0.1, format="%.2f", key=f"dlg_u_up_{b_id}")

        calc_total_val = round(calc_tests * float(new_unit_price), 2)
        calc_kit_price = round(float(new_unit_price) * float(new_tpk), 2)
        st.caption(f"إجمالي القيمة (محسوب تلقائياً): **{calc_total_val:,.2f} ج.م** &nbsp;|&nbsp; سعر الـ ({it['unit_name']}) المحسوب: **{calc_kit_price:,.2f} ج.م**")

        b_save, b_cancel = st.columns(2)
        with b_save:
            if st.button("💾 حفظ التحديث", type="primary", use_container_width=True, key=f"dlg_u_ok_{b_id}"):
                if not new_lot.strip():
                    st.error("❌ برجاء إدخال رقم التشغيلة.")
                else:
                    new_sup_id = int(sups_df[sups_df["name"] == new_sup_name].iloc[0]["id"]) if not sups_df.empty else int(sup["id"])
                    new_kit_price = round(float(new_unit_price) * float(new_tpk), 2)
                    b_upd = {
                        "supplier_id": new_sup_id,
                        "lot_number": new_lot.strip(),
                        "expiry_date": str(new_exp),
                        "tests_per_kit": int(new_tpk),
                        "unit_price_per_test": float(new_unit_price),
                        "kit_price": new_kit_price,
                        "manufacturer_name": new_manuf.strip()
                    }
                    try:
                        supabase.table("batches").update(b_upd).eq("id", b_id).execute()
                    except Exception:
                        supabase.table("batches").update({
                            "supplier_id": new_sup_id,
                            "lot_number": new_lot.strip(),
                            "expiry_date": str(new_exp),
                            "tests_per_kit": int(new_tpk),
                            "unit_price_per_test": float(new_unit_price),
                            "kit_price": new_kit_price
                        }).eq("id", b_id).execute()

                    supabase.table("inventory").update({
                        "kits_available": _safe_num_ms(new_kits),
                        "tests_available": _safe_num_ms(calc_tests)
                    }).eq("id", inv_id).execute()

                    log_user_action(
                        actor,
                        "تحديث بيانات تشغيلة",
                        "المخزن الرئيسي",
                        f"تحديث تشغيلة #{b_id} لصنف ({it['name']}) | المورد: ({new_sup_name}) | المصنّع: ({new_manuf.strip() or '-'}) | اللوت: ({new_lot.strip()}) | الصلاحية: ({new_exp}) | العلب: ({fmt_num_exact(new_kits)}) | داخل العلبة: ({new_tpk} {sub_u}) | سعر الوحدة: ({new_unit_price:,.2f})",
                        "المخزن الرئيسي"
                    )
                    st.success("✅ تم تحديث بيانات التشغيلة بنجاح!")
                    st.rerun()
        with b_cancel:
            if st.button("إلغاء", use_container_width=True, key=f"dlg_u_no_{b_id}"):
                st.rerun()

# =========================================================================
# 1A. الصفحة الرئيسية (عرض مدمج متقارب يظهر في نطاق شاشة واحدة قدر الإمكان)
# =========================================================================
if selected_page == "🏠 الصفحة الرئيسية":
    allowed_norm_set = {normalize_page_key(m) for m in menu_options}

    grouped_sections = [
        (
            "المتابعة اليومية والمخازن",
            5,
            [
                ("📊 الداش بورد", "dash", "📊", "الداش بورد", "linear-gradient(135deg, #ffffff 0%, #f1f5f9 100%)", "linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%)"),
                ("🏢 المخزن الرئيسي", "main_inv", "🏢", "المخزن الرئيسي", "linear-gradient(135deg, #ffffff 0%, #f0f9ff 100%)", "linear-gradient(135deg, #e0f2fe 0%, #bae6fd 100%)"),
                ("🧪 المخازن الفرعية", "sub_inv", "🧪", "المخازن الفرعية", "linear-gradient(135deg, #ffffff 0%, #ecfdf5 100%)", "linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%)"),
                ("🔄 أذونات الصرف", "transfers", "🔄", "أذونات الصرف", "linear-gradient(135deg, #ffffff 0%, #eff6ff 100%)", "linear-gradient(135deg, #dbeafe 0%, #93c5fd 100%)"),
                ("⚡ إذن الصرف أوتوميشن", "auto_tr", "⚡", "إذن الصرف أوتوميشن", "linear-gradient(135deg, #ffffff 0%, #fef9c3 100%)", "linear-gradient(135deg, #fef08a 0%, #fde047 100%)"),
                ("📦 صرف من المخزن الرئيسي", "main_issue", "📦", f"صرف من المخزن الرئيسي{approved_badge}", "linear-gradient(135deg, #ffffff 0%, #ecfdf5 100%)", "linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%)"),
            ]
        ),
        (
            "المشتريات وحسابات الشركات",
            3,
            [
                ("↳ 📥 إضافة فاتورة", "add_inv", "📥", "إضافة فاتورة", "linear-gradient(135deg, #ffffff 0%, #fff1f2 100%)", "linear-gradient(135deg, #ffe4e6 0%, #fecdd3 100%)"),
                ("💳 فواتير الشركات", "sup_inv", "💳", "فواتير الشركات", "linear-gradient(135deg, #ffffff 0%, #f0f9ff 100%)", "linear-gradient(135deg, #e0f2fe 0%, #bae6fd 100%)"),
                ("↳ 🛒 الطلبيات", "orders", "🛒", "الطلبيات", "linear-gradient(135deg, #ffffff 0%, #faf5ff 100%)", "linear-gradient(135deg, #f3e8ff 0%, #e9d5ff 100%)"),
                ("↳ 📤 طلب من الشركات", "sup_po", "📤", "طلب من الشركات", "linear-gradient(135deg, #ffffff 0%, #ecfdf5 100%)", "linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%)"),
            ]
        ),
        (
            "التنبيهات والتنبؤ والهدر",
            3,
            [
                ("↳ ⏳ تنبيهات تاريخ الصلاحية", "expiry", "⏳", "تنبيهات تاريخ الصلاحية", "linear-gradient(135deg, #ffffff 0%, #fffbeb 100%)", "linear-gradient(135deg, #fef3c7 0%, #fde68a 100%)"),
                ("↳ 🔮 التنبؤ بكفاية المخزون الرئيسي", "forecast", "🔮", "التنبؤ بكفاية المخزون", "linear-gradient(135deg, #ffffff 0%, #faf5ff 100%)", "linear-gradient(135deg, #f3e8ff 0%, #d8b4fe 100%)"),
                ("📉 حساب الهدر", "wastage", "📉", "حساب الهدر", "linear-gradient(135deg, #ffffff 0%, #fff1f2 100%)", "linear-gradient(135deg, #ffe4e6 0%, #fda4af 100%)"),
            ]
        ),
        (
            "الإعدادات والإدارة",
            4,
            [
                ("⚙️ التكويد", "coding", "⚙️", "التكويد", "linear-gradient(135deg, #ffffff 0%, #f8fafc 100%)", "linear-gradient(135deg, #e2e8f0 0%, #cbd5e1 100%)"),
                ("✍️ الموافقات", "approvals", "✍️", f"الموافقات{pending_gm_badge}", "linear-gradient(135deg, #ffffff 0%, #f0fdf4 100%)", "linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%)"),
                ("📈 التقارير", "reports", "📈", "التقارير", "linear-gradient(135deg, #ffffff 0%, #eff6ff 100%)", "linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%)"),
                ("👥 الإعدادات والصلاحيات", "users", "⚙️", "الإعدادات والصلاحيات", "linear-gradient(135deg, #ffffff 0%, #f5f3ff 100%)", "linear-gradient(135deg, #ede9fe 0%, #ddd6fe 100%)"),
                ("👤 بيانات المستخدم", "profile", "👤", "بيانات المستخدم", "linear-gradient(135deg, #ffffff 0%, #f0f9ff 100%)", "linear-gradient(135deg, #e0f2fe 0%, #bae6fd 100%)"),
            ]
        ),
    ]

    dynamic_card_styles = ["<style>"]
    for _, _, grp_items in grouped_sections:
        for p_key, slug, p_icon, _, c_bg, b_bg in grp_items:
            if p_key in allowed_norm_set:
                dynamic_card_styles.append(f"""
                div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-{slug}) div.stButton > button,
                .st-key-home_card_{slug} button {{
                    background: {c_bg} !important;
                }}
                div[data-testid="stVerticalBlock"]:has(> div.element-container .uhc-{slug}) div.stButton > button::before,
                .st-key-home_card_{slug} button::before {{
                    content: "{p_icon}" !important;
                    background: {b_bg} !important;
                }}
                """)
    dynamic_card_styles.append("</style>")
    st.markdown("".join(dynamic_card_styles), unsafe_allow_html=True)

    for grp_title, num_cols, grp_items in grouped_sections:
        visible_cards = [item for item in grp_items if item[0] in allowed_norm_set]
        if visible_cards:
            is_settings_grp = (len(visible_cards) == 5)
            st.markdown(f'<div class="group-section-title">{grp_title}</div>', unsafe_allow_html=True)
            cols_count = 5 if is_settings_grp else 4
            if is_settings_grp:
                st.markdown('<div class="settings-five-row">', unsafe_allow_html=True)
            card_cols = st.columns(cols_count, gap="small")
            for idx_c, (p_key, slug, p_icon, p_title, c_bg, b_bg) in enumerate(visible_cards):
                with card_cols[idx_c % cols_count]:
                    with st.container():
                        st.markdown(f'<span class="uhc-marker uhc-{slug}"></span>', unsafe_allow_html=True)
                        if st.button(p_title, key=f"home_card_{slug}", use_container_width=True):
                            set_active_page(p_key)
                            st.rerun()
            if is_settings_grp:
                st.markdown('</div>', unsafe_allow_html=True)

# =========================================================================
# 1B. الداش بورد (المؤشرات والرسوم البيانية)
# =========================================================================
elif selected_page == "📊 الداش بورد":
    render_page_header("📊 الداش بورد")

    inv_res = supabase.table("inventory").select("*, batches(*, items(name, variant, category, monthly_consumption_rate), suppliers(name)), locations(name, location_type)").execute()
    cons_res = supabase.table("consumption_logs").select("*, items(name, variant), suppliers(name), locations(name)").execute()
    
    inv_data = inv_res.data or []
    cons_data = cons_res.data or []
    
    f_col1, f_col2 = st.columns(2)
    with f_col1:
        all_locs = ["جميع المخازن والوحدات"] + sorted(list({r["locations"]["name"] for r in inv_data if r.get("locations")}))
        sel_dash_loc = st.selectbox("🔍 تصفية حسب المخزن / الوحدة:", all_locs)
    with f_col2:
        period_days = st.selectbox("📅 فترة تحليل الاستهلاك:", [30, 60, 90, 180], format_func=lambda x: f"آخر {x} يوم")

    filtered_inv = [r for r in inv_data if sel_dash_loc == "جميع المخازن والوحدات" or (r.get("locations") and r["locations"]["name"] == sel_dash_loc)]
    
    total_stock_value = sum(r["tests_available"] * r["batches"]["unit_price_per_test"] for r in filtered_inv if r.get("batches"))
    
    cutoff_date = (datetime.now() - timedelta(days=period_days)).isoformat()
    recent_cons = [
        c for c in cons_data 
        if c["consumed_at"] >= cutoff_date and (sel_dash_loc == "جميع المخازن والوحدات" or (c.get("locations") and c["locations"]["name"] == sel_dash_loc))
    ]
    monthly_cost = sum(c["cost_incurred"] for c in recent_cons)
    monthly_tests = sum(c["tests_consumed"] for c in recent_cons)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="kpi-card" style="border-top: 5px solid #0e4d92;"><div class="kpi-title">💰 إجمالي قيمة المخزون الحالي</div><div class="kpi-value" style="color: #0e4d92;">{total_stock_value:,.2f} ج.م</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="kpi-card" style="border-top: 5px solid #0284c7;"><div class="kpi-title">📉 تكلفة استهلاك آخر {period_days} يوم</div><div class="kpi-value" style="color: #0284c7;">{monthly_cost:,.2f} ج.م</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="kpi-card" style="border-top: 5px solid #0d9488;"><div class="kpi-title">🧪 إجمالي السحب ({period_days} يوم)</div><div class="kpi-value" style="color: #0d9488;">{monthly_tests:,.0f} اختبار/قطعة</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="kpi-card" style="border-top: 5px solid #6366f1;"><div class="kpi-title">📦 عدد الأصناف النشطة</div><div class="kpi-value" style="color: #6366f1;">{len({r["batches"]["items"]["name"] for r in filtered_inv if r.get("batches") and r["batches"].get("items")})} صنف</div></div>', unsafe_allow_html=True)

    st.divider()
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.markdown("<h3 class='section-center-title'>🔥 أكثر الأصناف سحباً (حسب التكلفة المالية)</h3>", unsafe_allow_html=True)
        if recent_cons:
            df_c = pd.DataFrame([{
                "الصنف": c['items']['name'],
                "التكلفة": c["cost_incurred"],
                "الكمية": c["tests_consumed"]
            } for c in recent_cons])
            top_cost = df_c.groupby("الصنف")["التكلفة"].sum().reset_index().sort_values("التكلفة", ascending=False).head(10)
            fig1 = px.bar(top_cost, x="الصنف", y="التكلفة", color="التكلفة", color_continuous_scale="Blues", text_auto='.0f')
            fig1.update_layout(font_family="Cairo", title_x=0.5, paper_bgcolor="white", plot_bgcolor="#f8fafc")
            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.info("لا توجد حركات سحب مسجلة خلال هذه الفترة لعرض الرسم البياني.")

    with col_b:
        st.markdown("<h3 class='section-center-title'>🏭 توزيع قيمة المخزون حسب الشركات الموردة</h3>", unsafe_allow_html=True)
        if filtered_inv:
            df_s = pd.DataFrame([{
                "الشركة": r["batches"]["suppliers"]["name"],
                "القيمة": r["tests_available"] * r["batches"]["unit_price_per_test"]
            } for r in filtered_inv if r["tests_available"] > 0 and r.get("batches")])
            if not df_s.empty:
                sup_val = df_s.groupby("الشركة")["القيمة"].sum().reset_index()
                fig2 = px.pie(sup_val, names="الشركة", values="القيمة", hole=0.45, color_discrete_sequence=["#0e4d92", "#0284c7", "#0d9488", "#38bdf8", "#6366f1"])
                fig2.update_layout(font_family="Cairo", title_x=0.5, paper_bgcolor="white")
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.info("المخزون الحالي فارغ.")
        else:
            st.info("لا توجد أرصدة مسجلة بعد.")

# =========================================================================
# 1C. صفحة: بيانات المستخدم (اسم المستخدم + الدرجة + تغيير كلمة المرور)
# =========================================================================
elif selected_page == "👤 بيانات المستخدم":
    render_page_header("👤 بيانات المستخدم")

    with st.container(border=True):
        st.markdown("### 🪪 معلومات الحساب الحالي")
        u_i1, u_i2, u_i3 = st.columns(3)
        u_i1.text_input("الاسم الكامل", value=str(user.get("full_name") or "-"), disabled=True, key="prof_fn_val")
        u_i2.text_input("اسم المستخدم (Username)", value=str(user.get("username") or "-"), disabled=True, key="prof_un_val")
        u_i3.text_input("الدرجة / الصلاحية", value=str(ROLE_LABELS.get(role, role)), disabled=True, key="prof_rl_val")

    with st.container(border=True):
        st.markdown("### 🔑 تغيير كلمة المرور")
        cur_p = st.text_input("كلمة المرور الحالية", type="password", key="prof_ch_cur_p")
        new_p1 = st.text_input("كلمة المرور الجديدة", type="password", key="prof_ch_new_p1")
        new_p2 = st.text_input("تأكيد كلمة المرور الجديدة", type="password", key="prof_ch_new_p2")
        if st.button("💾 حفظ كلمة المرور الجديدة", type="primary", key="prof_save_pass_btn"):
            if hash_password(cur_p) != user.get("password_hash"):
                st.error("❌ كلمة المرور الحالية غير صحيحة.")
            elif len(new_p1) < 4:
                st.error("❌ كلمة المرور الجديدة يجب أن تكون 4 أحرف/أرقام على الأقل.")
            elif new_p1 != new_p2:
                st.error("❌ كلمة المرور الجديدة وتأكيدها غير متطابقين.")
            else:
                new_h = hash_password(new_p1)
                supabase.table("users").update({"password_hash": new_h}).eq("id", int(user["id"])).execute()
                st.session_state.user["password_hash"] = new_h
                log_user_action(user, "تغيير كلمة المرور", "بيانات المستخدم", "قام المستخدم بتغيير كلمة المرور الخاصة به", user_loc_name)
                st.success("✅ تم تغيير كلمة المرور بنجاح!")
                st.rerun()

# =========================================================================
# 2. شاشة: تنبيهات تاريخ الصلاحية
# =========================================================================
elif selected_page == "↳ ⏳ تنبيهات تاريخ الصلاحية":
    render_page_header("⏳ تنبيهات تاريخ الصلاحية")

    inv_res = supabase.table("inventory").select(
        "*, batches(*, items(id, name, category, unit_name, sub_unit_name), suppliers(name)), locations(id, name, location_type)"
    ).gt("tests_available", 0).execute()
    all_inv_rows = inv_res.data or []

    if is_branch_scoped_user(user):
        scoped_rows = [r for r in all_inv_rows if int(r["location_id"]) == int(user_loc_id)]
        st.markdown(f"<h3 class='section-center-title'>🏥 صلاحيات مخزن: {user_loc_name}</h3>", unsafe_allow_html=True)
        ef2, ef3 = st.columns(2)
        sel_exp_loc = user_loc_name
    else:
        scoped_rows = all_inv_rows
        ef1, ef2, ef3 = st.columns(3)
        with ef1:
            exp_locs_list = ["الكل"] + sorted(list({r["locations"]["name"] for r in scoped_rows if r.get("locations")}))
            sel_exp_loc = st.selectbox("🏥 الوحدة / الفرع:", exp_locs_list, key="exp_filter_loc")

    with ef2:
        exp_items_list = ["الكل"] + sorted(list({r["batches"]["items"]["name"] for r in scoped_rows if r.get("batches") and r["batches"].get("items")}))
        sel_exp_item = st.selectbox("🧪 الصنف:", exp_items_list, key="exp_filter_item")

    with ef3:
        sel_exp_cat = st.selectbox("📂 التصنيف (محاليل / مستهلكات):", ["الكل", "محاليل وكواشف", "مستهلكات"], key="exp_filter_cat")

    st.markdown("""
    <div style="background:#ffffff; border:1.5px solid #cbd5e1; border-radius:12px; padding:10px 16px; margin-bottom:16px; font-weight:700; font-size:15px;">
        🎨 <b>دليل ألوان الصلاحية:</b> &nbsp;
        <span style="background:#fee2e2; color:#991b1b; padding:3px 10px; border-radius:6px; border:1px solid #fca5a5;">🟥 أقل من شهر (≤ 30 يوم)</span> &nbsp;
        <span style="background:#fef9c3; color:#854d0e; padding:3px 10px; border-radius:6px; border:1px solid #fde047;">🟨 أقل من شهرين (31 - 60 يوم)</span> &nbsp;
        <span style="background:#dcfce7; color:#166534; padding:3px 10px; border-radius:6px; border:1px solid #86efac;">🟩 أقل من 3 شهور (61 - 90 يوم)</span>
    </div>
    """, unsafe_allow_html=True)

    today = date.today()
    exp_table_rows = []
    exp_row_colors = []

    for r in scoped_rows:
        if not r.get("batches") or not r["batches"].get("items"):
            continue
        b = r["batches"]
        it = b["items"]
        loc_n = r["locations"]["name"] if r.get("locations") else "غير محدد"
        cat_ar = "محاليل وكواشف" if it["category"] == "reagent" else "مستهلكات"

        if sel_exp_loc != "الكل" and loc_n != sel_exp_loc:
            continue
        if sel_exp_item != "الكل" and it["name"] != sel_exp_item:
            continue
        if sel_exp_cat != "الكل" and cat_ar != sel_exp_cat:
            continue

        exp_d = datetime.strptime(b["expiry_date"], "%Y-%m-%d").date()
        days_left = (exp_d - today).days

        if days_left <= 90:
            if days_left <= 30:
                row_bg = "#fee2e2"
                status_lbl = "أقل من شهر"
            elif days_left <= 60:
                row_bg = "#fef9c3"
                status_lbl = "أقل من شهرين"
            else:
                row_bg = "#dcfce7"
                status_lbl = "أقل من 3 شهور"

            sub_u = "اختبار" if it["sub_unit_name"] == "تست" else it["sub_unit_name"]
            exp_table_rows.append([
                (it["name"], "font-weight:800;"),
                cat_ar,
                b["suppliers"]["name"] if b.get("suppliers") else "-",
                loc_n,
                b["lot_number"],
                b["expiry_date"],
                (f"{days_left} يوم ({status_lbl})", "font-weight:800;"),
                f"{float(r['tests_available']):,.0f} {sub_u}"
            ])
            exp_row_colors.append(row_bg)

    if exp_table_rows:
        exp_headers = [
            "الصنف",
            "التصنيف",
            "الشركة",
            "الوحدة / الفرع",
            "رقم التشغيلة",
            "تاريخ الصلاحية",
            "الأيام المتبقية",
            "الرصيد"
        ]
        render_styled_table(exp_headers, exp_table_rows, row_bg_colors=exp_row_colors)
    else:
        st.success("✅ لا توجد تشغيلات صلاحيتها أقل من 3 شهور مطابقة للفلاتر المختارة.")

# =========================================================================
# 3. شاشة: التنبؤ بكفاية المخزون الرئيسي / المخزن الفرعي
# =========================================================================
elif selected_page == "↳ 🔮 التنبؤ بكفاية المخزون الرئيسي":
    is_sub_only = is_branch_scoped_user(user)
    header_title = f"🔮 التنبؤ بكفاية مخزن ({user_loc_name})" if is_sub_only else "🔮 التنبؤ بكفاية المخزون الرئيسي"
    render_page_header(header_title)

    items_df = get_df("items")
    locs_df = get_df("locations")
    rates_df = get_df("location_consumption_rates")
    sub_locs_df = locs_df[locs_df["location_type"] != "main"] if not locs_df.empty else pd.DataFrame()

    if is_sub_only:
        tf2, tf3 = st.columns(2)
        sel_fc_loc = user_loc_name
    else:
        tf1, tf2, tf3 = st.columns(3)
        with tf1:
            fc_loc_opts = ["الكل"] + (sub_locs_df["name"].tolist() if not sub_locs_df.empty else [])
            sel_fc_loc = st.selectbox("🏥 الوحدة / الفرع:", fc_loc_opts, key="fc_filter_loc")

    with tf2:
        fc_item_opts = ["الكل"] + (sorted(items_df["name"].unique().tolist()) if not items_df.empty else [])
        sel_fc_item = st.selectbox("🧪 الصنف:", fc_item_opts, key="fc_filter_item")

    with tf3:
        sel_fc_cat = st.selectbox("📂 التصنيف (محاليل / مستهلكات):", ["الكل", "محاليل وكواشف", "مستهلكات"], key="fc_filter_cat")

    st.markdown("""
    <div style="background:#ffffff; border:1.5px solid #cbd5e1; border-radius:12px; padding:10px 16px; margin-bottom:16px; font-weight:700; font-size:15px;">
        🎨 <b>دليل ألوان مدة الكفاية:</b> &nbsp;
        <span style="background:#fee2e2; color:#991b1b; padding:3px 10px; border-radius:6px; border:1px solid #fca5a5;">🟥 تحت الشهر (&lt; 1 شهر - حرج)</span> &nbsp;
        <span style="background:#fef9c3; color:#854d0e; padding:3px 10px; border-radius:6px; border:1px solid #fde047;">🟨 تحت 3 شهور (1 إلى &lt; 3 شهور - تنبيه)</span> &nbsp;
        <span style="background:#dcfce7; color:#166534; padding:3px 10px; border-radius:6px; border:1px solid #86efac;">🟩 تحت 6 شهور (3 إلى &lt; 6 شهور)</span> &nbsp;
        <span style="background:#ffffff; color:#0f172a; padding:3px 10px; border-radius:6px; border:1px solid #94a3b8;">⬜ فوق 6 شهور (≥ 6 شهور)</span>
    </div>
    """, unsafe_allow_html=True)

    target_inv_loc_id = int(user_loc_id) if is_sub_only else 1
    inv_res = supabase.table("inventory").select("tests_available, batches(item_id)").eq("location_id", target_inv_loc_id).gt("tests_available", 0).execute()

    stock_by_item = {}
    for r in (inv_res.data or []):
        if r.get("batches"):
            iid = int(r["batches"]["item_id"])
            stock_by_item[iid] = stock_by_item.get(iid, 0.0) + float(r["tests_available"] or 0)

    fc_rows = []
    fc_colors = []

    for _, it in items_df.iterrows():
        iid = int(it["id"])
        cat_ar = "محاليل وكواشف" if it["category"] == "reagent" else "مستهلكات"

        if sel_fc_item != "الكل" and it["name"] != sel_fc_item:
            continue
        if sel_fc_cat != "الكل" and cat_ar != sel_fc_cat:
            continue

        if is_sub_only:
            if not rates_df.empty:
                m_sub = rates_df[(rates_df["location_id"] == int(user_loc_id)) & (rates_df["item_id"] == iid)]
                if m_sub.empty:
                    continue
                rate = float(m_sub.iloc[0]["monthly_tests_rate"] or 0)
            else:
                continue
        else:
            if sel_fc_loc != "الكل":
                chosen_sub_id = int(sub_locs_df[sub_locs_df["name"] == sel_fc_loc].iloc[0]["id"])
                if rates_df.empty:
                    continue
                m_loc = rates_df[(rates_df["location_id"] == chosen_sub_id) & (rates_df["item_id"] == iid)]
                if m_loc.empty:
                    continue
                rate = float(m_loc.iloc[0]["monthly_tests_rate"] or 0)
            else:
                rate = float(it["monthly_consumption_rate"] or 0)

        tot_stock = stock_by_item.get(iid, 0.0)
        if tot_stock <= 0 and rate <= 0:
            continue

        if rate > 0:
            months_left = tot_stock / rate
            months_disp = round(months_left, 1)
            if months_left < 1:
                row_bg = "#fee2e2"
                status_txt = "🔴 حرج (اطلب فوراً)"
            elif months_left < 3:
                row_bg = "#fef9c3"
                status_txt = "🟡 تنبيه (أقل من 3 شهور)"
            elif months_left < 6:
                row_bg = "#dcfce7"
                status_txt = "🟢 متوسط (أقل من 6 شهور)"
            else:
                row_bg = "#ffffff"
                status_txt = "⚪ آمن (فوق 6 شهور)"
        else:
            months_disp = "-"
            row_bg = "#ffffff"
            status_txt = "غير محدد"

        sub_u = "اختبار" if it["sub_unit_name"] == "تست" else it["sub_unit_name"]
        fc_rows.append([
            (it["name"], "font-weight:800;"),
            cat_ar,
            f"{tot_stock:,.0f} {sub_u}",
            f"{rate:,.0f} {sub_u}",
            (str(months_disp), "font-weight:800;"),
            (status_txt, "font-weight:800;")
        ])
        fc_colors.append(row_bg)

    if fc_rows:
        fc_headers = [
            "الصنف",
            "التصنيف",
            "الرصيد الحالي",
            "الاستهلاك الشهري",
            "يكفي لمدة (شهر)",
            "الحالة"
        ]
        render_styled_table(fc_headers, fc_rows, row_bg_colors=fc_colors)
    else:
        st.info("لا توجد بيانات مطابقة للفلاتر المختارة حالياً.")

# =========================================================================
# 4. شاشة: حساب الهدر
# =========================================================================
elif selected_page == "📉 حساب الهدر":
    render_page_header("📉 حساب الهدر")

    items_df = get_df("items")
    locs_df = get_df("locations")
    sub_locs_df = locs_df[locs_df["location_type"] != "main"] if not locs_df.empty else pd.DataFrame()

    if items_df.empty:
        st.warning("⚠️ برجاء إضافة الأصناف أولاً من صفحة '⚙️ التكويد'.")
    else:
        with st.container(border=True):
            w1, w2 = st.columns(2)
            with w1:
                w_item_name = st.selectbox("🧪 اختر الصنف (مثال: ALT):", items_df["name"].tolist(), key="w_item_sel")
                sel_w_item = items_df[items_df["name"] == w_item_name].iloc[0]
                w_item_id = int(sel_w_item["id"])
                w_sub_u = "اختبار" if sel_w_item["sub_unit_name"] == "تست" else sel_w_item["sub_unit_name"]

                if is_branch_scoped_user(user):
                    w_loc_label = user_loc_name
                    w_loc_id = int(user_loc_id)
                    st.text_input("🏥 الوحدة / الفرع:", value=w_loc_label, disabled=True)
                else:
                    loc_opts = ["الكل (إجمالي المعمل)"] + (sub_locs_df["name"].tolist() if not sub_locs_df.empty else [])
                    w_loc_label = st.selectbox("🏥 الوحدة / الفرع:", loc_opts, key="w_loc_sel")
                    w_loc_id = None if w_loc_label == "الكل (إجمالي المعمل)" else int(sub_locs_df[sub_locs_df["name"] == w_loc_label].iloc[0]["id"])

                actual_tests = st.number_input(
                    f"🩺 عدد التيستات الفعلية التي خرجت للمرضى من سيستم التحاليل ({w_sub_u}):",
                    min_value=0.0,
                    step=10.0,
                    key="w_actual_tests"
                )

            with w2:
                p_col1, p_col2 = st.columns(2)
                w_from = p_col1.date_input("📅 من تاريخ:", value=date.today().replace(month=1, day=1), key="w_from_date")
                w_to = p_col2.date_input("📅 إلى تاريخ:", value=date.today(), key="w_to_date")

                allowed_pct = st.number_input(
                    "📏 الهدر المسموح به (%):",
                    min_value=0.0,
                    max_value=100.0,
                    value=0.0,
                    step=1.0,
                    key="w_allowed_pct"
                )

            w_notes = st.text_input("📝 ملاحظات / سبب الهدر (معايرة، كنترول، إعادة تحليل، إلخ - اختياري):", key="w_notes_input")

            cons_query = supabase.table("consumption_logs").select("tests_consumed, cost_incurred").eq("item_id", w_item_id).gte("consumed_at", str(w_from)).lte("consumed_at", str(w_to) + "T23:59:59")
            if w_loc_id is not None:
                cons_query = cons_query.eq("location_id", w_loc_id)
            cons_rows = cons_query.execute().data or []
            issued_qty = sum(float(c.get("tests_consumed") or 0) for c in cons_rows)

            allowed_qty = issued_qty * (float(allowed_pct) / 100.0)
            net_expected_qty = issued_qty - allowed_qty
            wastage_qty = net_expected_qty - float(actual_tests)
            wastage_pct = (wastage_qty / issued_qty * 100.0) if issued_qty > 0 else 0.0

            batches_rows = supabase.table("batches").select("unit_price_per_test").eq("item_id", w_item_id).execute().data or []
            avg_unit_price = (sum(float(b.get("unit_price_per_test") or 0) for b in batches_rows) / len(batches_rows)) if batches_rows else 0.0
            wastage_cost = max(0.0, wastage_qty) * avg_unit_price

            st.markdown("---")
            m1, m2, m3, m4 = st.columns(4)
            with m1:
                st.metric(f"📦 المسحوب/المصروف ({w_sub_u})", f"{issued_qty:,.0f}")
            with m2:
                st.metric(f"✂️ بعد خصم المسموح ({allowed_pct:.0f}%)", f"{net_expected_qty:,.0f}")
            with m3:
                st.metric(f"📉 كمية الهدر ({w_sub_u})", f"{wastage_qty:,.0f}")
            with m4:
                st.metric("📊 نسبة الهدر %", f"{wastage_pct:.1f}%")

            if wastage_cost > 0:
                st.info(f"💰 التكلفة المالية التقديرية للهدر: **{wastage_cost:,.2f} ج.م** (بناءً على متوسط سعر الوحدة **{avg_unit_price:,.2f} ج.م**)")

            if st.button("💾 حفظ سجل الهدر وترحيله للتقارير", type="primary", key="save_wastage_btn"):
                if w_from > w_to:
                    st.error("❌ تاريخ البداية يجب أن يكون قبل أو مساوياً لتاريخ النهاية.")
                else:
                    dup_q = supabase.table("wastage_logs").select("id").eq("item_id", w_item_id).eq("period_from", str(w_from)).eq("period_to", str(w_to)).eq("issued_qty", float(issued_qty))
                    if w_loc_id is None:
                        dup_q = dup_q.is_("location_id", "null")
                    else:
                        dup_q = dup_q.eq("location_id", w_loc_id)
                    existing_dup = dup_q.limit(1).execute().data or []

                    if existing_dup:
                        st.error("❌ هذا الصنف مسجل قبل كده بنفس البيانات (الصنف، الوحدة/الفرع، الفترة الزمنية، والكمية المسحوبة).")
                    else:
                        payload_w = {
                            "item_id": w_item_id,
                            "location_id": w_loc_id,
                            "period_from": str(w_from),
                            "period_to": str(w_to),
                            "issued_qty": float(issued_qty),
                            "actual_patient_tests": float(actual_tests),
                            "wastage_qty": float(wastage_qty),
                            "wastage_pct": float(round(wastage_pct, 2)),
                            "wastage_cost": float(round(wastage_cost, 2)),
                            "notes": w_notes.strip(),
                            "created_by": int(user["id"])
                        }
                        try:
                            supabase.table("wastage_logs").insert({**payload_w, "allowed_wastage_pct": float(allowed_pct)}).execute()
                        except Exception:
                            supabase.table("wastage_logs").insert(payload_w).execute()
                        log_user_action(
                            user,
                            "حساب هدر",
                            "حساب الهدر",
                            f"حساب هدر ({w_item_name}) للفترة {w_from} إلى {w_to} | المسحوب: {issued_qty:,.0f} | الفعلي: {actual_tests:,.0f} | الهدر: {wastage_qty:,.0f} ({wastage_pct:.1f}%)",
                            w_loc_label
                        )
                        st.success("✅ تم حفظ سجل الهدر بنجاح! يمكنك مراجعته في شاشة **📈 التقارير**.")
                        st.rerun()



# =========================================================================
# 5. المخزن الرئيسي
# =========================================================================
elif selected_page == "🏢 المخزن الرئيسي":
    inv_res = supabase.table("inventory").select("*, batches(*, items(id, name, variant, category, unit_name, sub_unit_name, monthly_consumption_rate), suppliers(name))").eq("location_id", 1).gt("tests_available", 0).execute()
    rows = inv_res.data or []
    
    if not rows:
        st.warning("المخزن الرئيسي فارغ حالياً. اذهب إلى '↳ 📥 إضافة فاتورة' لإضافة الأرصدة.")
    else:
        locs_df_m = get_df("locations")
        rates_df_m = get_df("location_consumption_rates")
        sub_locs_m = locs_df_m[locs_df_m["location_type"] != "main"] if not locs_df_m.empty else pd.DataFrame()
        loc_id_to_name_m = {int(lr["id"]): str(lr["name"]) for _, lr in sub_locs_m.iterrows()} if not sub_locs_m.empty else {}
        item_to_locs_m = {}
        if not rates_df_m.empty:
            for _, rr in rates_df_m.iterrows():
                iid_m = int(rr["item_id"])
                lid_m = int(rr["location_id"])
                if lid_m in loc_id_to_name_m:
                    item_to_locs_m.setdefault(iid_m, set()).add(loc_id_to_name_m[lid_m])

        all_items_m = sorted(list({r["batches"]["items"]["name"] for r in rows if r.get("batches") and r["batches"].get("items")}), key=_alpha_key)
        all_cats_m = ["الكل", "محاليل وكواشف", "مستهلكات"]
        all_units_m = ["الكل"] + sorted(list({ln for s in item_to_locs_m.values() for ln in s}), key=_alpha_key)

        tab1, tab2, tab5_dest = st.tabs([
            "📊 الرصيد المجمع",
            "📦 الرصيد التفصيلي",
            "🔥 أرشيف الهالك"
        ])
        
        with tab1:
            st.markdown("<h3 class='section-center-title'>إجمالي الرصيد الكلي لكل تحليل/صنف ومدة كفايته</h3>", unsafe_allow_html=True)
            f1_a, f2_a, f3_a = st.columns(3, gap="small")
            with f1_a:
                flt_item_agg = st.selectbox("🧪 الصنف", ["الكل"] + all_items_m, key="agg_flt_item")
            with f2_a:
                flt_cat_agg = st.selectbox("📂 التصنيف", all_cats_m, key="agg_flt_cat")
            with f3_a:
                flt_unit_agg = st.selectbox("🏥 الوحدة", all_units_m, key="agg_flt_unit")

            agg = {}
            for r in rows:
                it = r["batches"]["items"]
                iid_m = int(it["id"])
                cat_ar_m = "محاليل وكواشف" if it["category"] == "reagent" else "مستهلكات"
                if flt_item_agg != "الكل" and it["name"] != flt_item_agg:
                    continue
                if flt_cat_agg != "الكل" and cat_ar_m != flt_cat_agg:
                    continue
                if flt_unit_agg != "الكل" and flt_unit_agg not in item_to_locs_m.get(iid_m, set()):
                    continue

                sub_u = "اختبار" if it["sub_unit_name"] == "تست" else it["sub_unit_name"]
                key = (it["id"], it["name"], it["category"], sub_u, float(it["monthly_consumption_rate"] or 0))
                if key not in agg:
                    agg[key] = {"kits": 0.0, "tests": 0.0, "value": 0.0, "companies": set()}
                agg[key]["kits"] += float(r["kits_available"])
                agg[key]["tests"] += float(r["tests_available"])
                agg[key]["value"] += float(r["tests_available"]) * float(r["batches"]["unit_price_per_test"])
                agg[key]["companies"].add(r["batches"]["suppliers"]["name"])
            
            agg_list = []
            for k, v in sorted(agg.items(), key=lambda kv: _alpha_key(kv[0][1])):
                rate = k[4]
                months_cov = round(v["tests"] / rate, 2) if rate > 0 else 0
                agg_list.append([
                    (k[1], "color:#0e4d92; font-weight:800;"),
                    "محاليل وكواشف" if k[2] == "reagent" else "مستهلكات",
                    " + ".join(v["companies"]),
                    fmt_num_exact(v['kits']),
                    (fmt_num_exact(v['tests']), "color:#0284c7; font-weight:800;"),
                    (k[3], "color:#0d9488; font-weight:800;"),
                    f"{rate:,.2f}",
                    f"{months_cov} شهر" if rate > 0 else "غير محدد",
                    f"{v['value']:,.2f} ج.م"
                ])
            agg_headers = [
                "الصنف",
                "التصنيف",
                "الشركات الموردة",
                "إجمالي العلب/الباكيت",
                "إجمالي الرصيد",
                "الوحدة",
                "الاستهلاك الشهري",
                "يكفي لمدة",
                "القيمة المالية"
            ]
            if agg_list:
                render_styled_table(agg_headers, agg_list)
                df_agg_pdf = pd.DataFrame([
                    {
                        "الصنف": r[0][0] if isinstance(r[0], tuple) else r[0],
                        "التصنيف": r[1],
                        "الشركات الموردة": r[2],
                        "إجمالي العلب/الباكيت": r[3],
                        "إجمالي الرصيد": r[4][0] if isinstance(r[4], tuple) else r[4],
                        "الوحدة": r[5][0] if isinstance(r[5], tuple) else r[5],
                        "الاستهلاك الشهري": r[6],
                        "يكفي لمدة": r[7],
                    }
                    for r in agg_list
                ])
                st.markdown("<br>", unsafe_allow_html=True)
                st.download_button(
                    "📄 تحميل الرصيد المجمع (PDF)",
                    data=generate_pdf_report(
                        df_agg_pdf,
                        "المخزن الرئيسي - الرصيد المجمع",
                        f"الصنف: {flt_item_agg} | التصنيف: {flt_cat_agg} | الوحدة: {flt_unit_agg} | تاريخ الطباعة: {date.today()}"
                    ),
                    file_name=f"main_inventory_aggregated_{date.today()}.pdf",
                    mime="application/pdf",
                    type="secondary",
                    key="main_agg_pdf_btn"
                )
            else:
                st.info("لا توجد أصناف مطابقة للفلاتر المختارة.")

        with tab2:
            st.markdown("<h3 class='section-center-title'>تفاصيل الأرصدة حسب الشركة الموردة ورقم التشغيلة</h3>", unsafe_allow_html=True)
            f1_d, f2_d, f3_d = st.columns(3, gap="small")
            with f1_d:
                filter_item = st.selectbox("🧪 الصنف", ["الكل"] + all_items_m, key="det_flt_item")
            with f2_d:
                flt_cat_det = st.selectbox("📂 التصنيف", all_cats_m, key="det_flt_cat")
            with f3_d:
                flt_unit_det = st.selectbox("🏥 الوحدة", all_units_m, key="det_flt_unit")

            sorted_rows = sorted(rows, key=lambda x: (_alpha_key(x["batches"]["items"]["name"]), str(x["batches"]["expiry_date"])))
            sups_df_det = get_df("suppliers")

            det_widths = [1.25, 1.1, 1.05, 0.85, 0.85, 0.65, 0.75, 0.75, 0.65, 0.7, 0.9, 1.3]
            det_headers = [
                "الصنف",
                "المورد",
                "الشركة المصنعة (الجهاز)",
                "رقم التشغيلة",
                "تاريخ الصلاحية",
                "العلب المتاحة",
                "سعة العلبة",
                "الكمية المتاحة",
                "الوحدة",
                "سعر الوحدة",
                "إجمالي القيمة",
                "الإجراء"
            ]
            d_hdr_cols = st.columns(det_widths)
            for idx_h, h_t in enumerate(det_headers):
                with d_hdr_cols[idx_h]:
                    st.markdown(f"<div class='tbl-hdr-cell'>{h_t}</div>", unsafe_allow_html=True)
            det_pdf_rows = []

            for r in sorted_rows:
                b = r["batches"]
                it = b["items"]
                iid_m = int(it["id"])
                cat_ar_m = "محاليل وكواشف" if it["category"] == "reagent" else "مستهلكات"
                if filter_item != "الكل" and it["name"] != filter_item:
                    continue
                if flt_cat_det != "الكل" and cat_ar_m != flt_cat_det:
                    continue
                if flt_unit_det != "الكل" and flt_unit_det not in item_to_locs_m.get(iid_m, set()):
                    continue

                sub_u = "اختبار" if it["sub_unit_name"] == "تست" else it["sub_unit_name"]
                tot_val = float(r["tests_available"]) * float(b["unit_price_per_test"])
                m_info = b.get("manufacturer_name") or "-"
                d_info = b.get("device_code") or "-"
                md_disp = f"{m_info} ({d_info})" if (m_info != "-" or d_info != "-") else "-"
                tpk_val = int(round(float(b.get("tests_per_kit") or 0)))
                tpk_disp = f"{tpk_val:,} {sub_u}" if tpk_val > 0 else "-"

                rc = st.columns(det_widths)
                with rc[0]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0e4d92; font-weight:800;'>{it['name']}</div>", unsafe_allow_html=True)
                with rc[1]:
                    st.markdown(f"<div class='tbl-row-cell'>{b['suppliers']['name']}</div>", unsafe_allow_html=True)
                with rc[2]:
                    st.markdown(f"<div class='tbl-row-cell'>{md_disp}</div>", unsafe_allow_html=True)
                with rc[3]:
                    st.markdown(f"<div class='tbl-row-cell' dir='ltr'>{b['lot_number']}</div>", unsafe_allow_html=True)
                with rc[4]:
                    st.markdown(f"<div class='tbl-row-cell' dir='ltr'>{b['expiry_date']}</div>", unsafe_allow_html=True)
                with rc[5]:
                    st.markdown(f"<div class='tbl-row-cell'>{fmt_num_exact(float(r['kits_available']))}</div>", unsafe_allow_html=True)
                with rc[6]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#475569; font-weight:800;'>{tpk_disp}</div>", unsafe_allow_html=True)
                with rc[7]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0284c7; font-weight:800;'>{fmt_num_exact(float(r['tests_available']))}</div>", unsafe_allow_html=True)
                with rc[8]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0d9488; font-weight:800;'>{sub_u}</div>", unsafe_allow_html=True)
                with rc[9]:
                    st.markdown(f"<div class='tbl-row-cell'>{float(b['unit_price_per_test']):,.2f}</div>", unsafe_allow_html=True)
                with rc[10]:
                    st.markdown(f"<div class='tbl-row-cell'>{tot_val:,.2f} ج.م</div>", unsafe_allow_html=True)
                det_pdf_rows.append({
                    "الصنف": it['name'],
                    "المورد": b['suppliers']['name'],
                    "الشركة المصنعة (الجهاز)": md_disp,
                    "رقم التشغيلة": b['lot_number'],
                    "تاريخ الصلاحية": b['expiry_date'],
                    "العلب المتاحة": fmt_num_exact(float(r['kits_available'])),
                    "سعة العلبة": tpk_disp,
                    "الكمية المتاحة": fmt_num_exact(float(r['tests_available'])),
                    "الوحدة": sub_u,
                })
                with rc[11]:
                    b_c1, b_c2 = st.columns(2, gap="small")
                    with b_c1:
                        if st.button("إعدام", key=f"det_dest_{r['id']}", use_container_width=True):
                            st.session_state["ms_active_action"] = ("destroy", int(r["id"]))
                            if hasattr(st, "dialog"):
                                open_destroy_dialog(r, user)
                    with b_c2:
                        if st.button("تحديث", key=f"det_upd_{r['id']}", type="primary", use_container_width=True):
                            st.session_state["ms_active_action"] = ("update", int(r["id"]))
                            if hasattr(st, "dialog"):
                                open_update_batch_dialog(r, sups_df_det, user)

            if det_pdf_rows:
                df_det_pdf = pd.DataFrame(det_pdf_rows)
                st.markdown("<br>", unsafe_allow_html=True)
                st.download_button(
                    "📄 تحميل الرصيد التفصيلي (PDF)",
                    data=generate_pdf_report(
                        df_det_pdf,
                        "المخزن الرئيسي - الرصيد التفصيلي",
                        f"الصنف: {filter_item} | التصنيف: {flt_cat_det} | الوحدة: {flt_unit_det} | تاريخ الطباعة: {date.today()}"
                    ),
                    file_name=f"main_inventory_detailed_{date.today()}.pdf",
                    mime="application/pdf",
                    type="secondary",
                    key="main_det_pdf_btn"
                )

        with tab5_dest:
            st.markdown("<h3 class='section-center-title'>🔥 أرشيف الهالك (الأصناف المُعدمة وأسبابها وإجمالي قيمتها)</h3>", unsafe_allow_html=True)
            dest_rows_db = []
            try:
                dest_rows_db = supabase.table("destruction_logs").select("*").order("id", desc=True).execute().data or []
            except Exception:
                dest_rows_db = []

            if not dest_rows_db:
                # fallback from audit_logs if destruction_logs table wasn't created yet
                try:
                    aud_dest = supabase.table("audit_logs").select("*").eq("action_type", "إعدام صنف").order("id", desc=True).limit(200).execute().data or []
                    if aud_dest:
                        st.caption("ℹ️ يتم عرض سجل الإعدامات من سجل الحركات (`audit_logs`) — أضف جدول `destruction_logs` في Supabase لتفعيل التجميع المالي الكامل.")
                        fb_rows = []
                        for ad in aud_dest:
                            dt_s = str(ad.get("created_at") or "")[:19].replace("T", " ")
                            fb_rows.append([
                                (str(ad.get("full_name") or "-"), "color:#0e4d92; font-weight:800;"),
                                str(ad.get("details") or "-"),
                                dt_s
                            ])
                        render_styled_table(["المستخدم", "تفاصيل الإعدام والسبب والقيمة", "التاريخ"], fb_rows)
                    else:
                        st.info("✅ لا توجد إعدامات مسجلة حتى الآن.")
                except Exception:
                    st.info("✅ لا توجد إعدامات مسجلة حتى الآن.")
            else:
                d_tbl_rows = []
                tot_dest_val = 0.0
                for dr in dest_rows_db:
                    tv = float(dr.get("total_value") or 0.0)
                    tot_dest_val += tv
                    qty_disp = f"{fmt_num_exact(float(dr.get('kits_destroyed') or 0))} {dr.get('unit_name') or 'علبة'} ({fmt_num_exact(float(dr.get('tests_destroyed') or 0))} {dr.get('sub_unit_name') or 'اختبار'})"
                    dt_s = str(dr.get("created_at") or "")[:19].replace("T", " ")
                    d_tbl_rows.append([
                        (str(dr.get("item_name") or "-"), "color:#0e4d92; font-weight:800;"),
                        str(dr.get("lot_number") or "-"),
                        (qty_disp, "color:#0284c7; font-weight:800;"),
                        (f"{tv:,.2f} ج.م", "color:#dc2626; font-weight:800;"),
                        str(dr.get("reason") or "-"),
                        dt_s
                    ])
                render_styled_table(
                    ["الصنف", "رقم التشغيلة", "الكمية المُعدمة", "إجمالي القيمة", "سبب الإعدام", "التاريخ"],
                    d_tbl_rows
                )
                st.metric("🔥 إجمالي قيمة الإعدامات", f"{tot_dest_val:,.2f} ج.م")


# =========================================================================
# 6. شاشة: الطلبيات (بدون بانر العنوان + فلاتر بنفس خط وتوسيط وبولد التكويد)
# =========================================================================
elif selected_page == "↳ 🛒 الطلبيات":


        items_df = get_df("items")
        locs_df = get_df("locations")
        rates_df = get_df("location_consumption_rates")
        sups_df = get_df("suppliers")
        alloc_df = get_df("item_manufacturer_allocations")

        if "ord_main_overrides" not in st.session_state:
            st.session_state["ord_main_overrides"] = {}

        st.markdown("""
        <style>
        div[data-testid="stVerticalBlock"]:has(> div.element-container .ord-flt-marker) > div.element-container:has(.ord-flt-marker) {
            display: none !important;
            height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
        }
        div[data-testid="stVerticalBlock"]:has(> div.element-container .ord-flt-marker) [data-testid="stWidgetLabel"] {
            display: flex !important;
            justify-content: center !important;
            align-items: center !important;
            width: 100% !important;
            text-align: center !important;
        }
        div[data-testid="stVerticalBlock"]:has(> div.element-container .ord-flt-marker) [data-testid="stWidgetLabel"] p,
        div[data-testid="stVerticalBlock"]:has(> div.element-container .ord-flt-marker) [data-testid="stWidgetLabel"] label,
        div[data-testid="stVerticalBlock"]:has(> div.element-container .ord-flt-marker) [data-testid="stWidgetLabel"] span {
            text-align: center !important;
            width: 100% !important;
            font-family: 'Cairo', sans-serif !important;
            font-size: 12.5px !important;
            font-weight: 900 !important;
            color: #000000 !important;
            margin-bottom: 5px !important;
            white-space: nowrap !important;
        }
        div[data-testid="stVerticalBlock"]:has(> div.element-container .ord-flt-marker) [data-baseweb="select"] > div {
            min-height: 38px !important;
            padding-top: 2px !important;
            padding-bottom: 2px !important;
        }
        div[data-testid="stVerticalBlock"]:has(> div.element-container .ord-flt-marker) [data-baseweb="select"] span,
        div[data-testid="stVerticalBlock"]:has(> div.element-container .ord-flt-marker) [data-baseweb="select"] div {
            font-size: 12px !important;
            font-weight: 800 !important;
            color: #000000 !important;
            text-align: center !important;
            justify-content: center !important;
        }
        </style>
        """, unsafe_allow_html=True)

        # تجهيز خيارات الفلاتر الستة لصف واحد متناسق
        sup_filter_opts = ["الكل"] + (sorted(sups_df["name"].dropna().astype(str).unique().tolist(), key=_alpha_key) if not sups_df.empty else [])
        manuf_filter_opts = ["الكل"] + (sorted(list({
            str(x).strip() for x in alloc_df["manufacturer_name"].dropna().tolist() if str(x).strip()
        }), key=_alpha_key) if (not alloc_df.empty and "manufacturer_name" in alloc_df.columns) else [])
        dev_filter_opts = ["الكل"] + (sorted(list({
            str(x).strip() for x in alloc_df["device_code"].dropna().tolist() if str(x).strip()
        }), key=_alpha_key) if (not alloc_df.empty and "device_code" in alloc_df.columns) else [])


        st.markdown("""
        <style>
        .ord-3d-bar .stButton > button,
        .ord-3d-bar [data-testid="stDownloadButton"] > button {
            height: 36px !important;
            min-height: 36px !important;
            max-height: 36px !important;
            padding: 4px 12px !important;
            font-size: 12.5px !important;
            font-weight: 900 !important;
            border-radius: 10px !important;
            border-bottom: 3px solid rgba(15, 23, 42, 0.35) !important;
            box-shadow: 0 4px 8px rgba(15, 23, 42, 0.14), inset 0 1px 0 rgba(255, 255, 255, 0.45) !important;
            transition: transform 0.12s ease, box-shadow 0.12s ease !important;
            white-space: nowrap !important;
        }
        .ord-3d-bar .stButton > button:active,
        .ord-3d-bar [data-testid="stDownloadButton"] > button:active {
            transform: translateY(2px) !important;
            border-bottom-width: 1px !important;
        }
        </style>
        """, unsafe_allow_html=True)
        st.markdown("""
        <style>
        .ord-3d-bar .stButton > button,
        .ord-3d-bar [data-testid="stDownloadButton"] > button {
            height: 33px !important;
            min-height: 33px !important;
            max-height: 33px !important;
            padding: 3px 10px !important;
            font-size: 12px !important;
        }
        </style>
        """, unsafe_allow_html=True)
        st.markdown('<div class="ord-3d-bar">', unsafe_allow_html=True)
        _, b3_1, b3_2, b3_3, _ = st.columns([2.2, 0.85, 1.25, 1.25, 2.2], gap="small")
        with b3_1:
            if st.button("🔄 Reset all", key="ord_top_reset_all_btn", use_container_width=True):
                st.session_state["ord_main_overrides"] = {}
                st.session_state.pop("ord_active_edit_key", None)
                st.rerun()
        with b3_2:
            _top_xlsx = st.session_state.get("ord_last_xlsx_bytes", b"")
            st.download_button(
                "📥 طلبيات الشركات Excel",
                data=_top_xlsx,
                file_name=f"company_orders_{date.today()}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                key="ord_top_dl_csv",
                disabled=(len(_top_xlsx) == 0),
                use_container_width=True
            )
        with b3_3:
            _top_pdf = st.session_state.get("ord_last_pdf_bytes", b"")
            st.download_button(
                "📄 طلبية الشركات PDF",
                data=_top_pdf,
                file_name=f"company_orders_{date.today()}.pdf",
                mime="application/pdf",
                type="secondary",
                key="ord_top_dl_pdf",
                disabled=(len(_top_pdf) == 0),
                use_container_width=True
            )
        st.markdown('</div>', unsafe_allow_html=True)
        with st.container():
            st.markdown('<span class="ord-flt-marker"></span>', unsafe_allow_html=True)
            f1, f2, f3, f4, f5, f6 = st.columns(6, gap="small")
            with f1:
                sub_locs = locs_df[locs_df["location_type"] != "main"] if not locs_df.empty else pd.DataFrame()
                loc_options = ["الكل (إجمالي المعمل)"] + (sorted(sub_locs["name"].dropna().astype(str).tolist(), key=_alpha_key) if not sub_locs.empty else [])
                sel_order_loc = st.selectbox("🏥 الوحدة أو الفرع", loc_options, key="ord_flt_loc")
            with f2:
                cat_filter = st.selectbox("📂 التصنيف", ["الكل", "محاليل وكواشف", "مستهلكات"], key="ord_flt_cat")
            with f3:
                item_names_list = ["الكل"] + (sorted(items_df["name"].unique().tolist(), key=_alpha_key) if not items_df.empty else [])
                sel_order_item = st.selectbox("🧪 الصنف أو الاختبار", item_names_list, key="ord_flt_item")
            with f4:
                sel_order_sup = st.selectbox("🏢 المورد", sup_filter_opts, key="ord_flt_sup")
            with f5:
                sel_order_manuf = st.selectbox("🏭 الشركة المصنعة", manuf_filter_opts, key="ord_flt_manuf")
            with f6:
                sel_order_dev = st.selectbox("🖥️ كود الجهاز", dev_filter_opts, key="ord_flt_dev")

            months_cover = st.slider("📅 حدد عدد الشهور المطلوب تغطيتها في الطلبية:", min_value=1, max_value=12, value=3)

        if sel_order_loc == "الكل (إجمالي المعمل)":
            inv_res = supabase.table("inventory").select("tests_available, batches(item_id, tests_per_kit)").eq("location_id", 1).execute()
        else:
            target_loc_id = int(sub_locs[sub_locs["name"] == sel_order_loc].iloc[0]["id"])
            inv_res = supabase.table("inventory").select("tests_available, batches(item_id, tests_per_kit)").eq("location_id", target_loc_id).execute()

        stock_by_item = {}
        tpk_by_item = {}
        for r in (inv_res.data or []):
            if r.get("batches"):
                iid = r["batches"]["item_id"]
                stock_by_item[iid] = stock_by_item.get(iid, 0) + float(r["tests_available"])
                tpk_v = float(r["batches"].get("tests_per_kit") or 0)
                if tpk_v > 0 and iid not in tpk_by_item:
                    tpk_by_item[iid] = tpk_v

        sup_name_map = {}
        if not sups_df.empty:
            for _, sr in sups_df.iterrows():
                sup_name_map[int(sr["id"])] = str(sr["name"])

        overrides = st.session_state["ord_main_overrides"]
        order_rows = []
        for _, it in items_df.iterrows():
            iid = int(it["id"])
            it_cat_ar = "محاليل وكواشف" if it["category"] == "reagent" else "مستهلكات"

            if cat_filter != "الكل" and it_cat_ar != cat_filter:
                continue
            if sel_order_item != "الكل" and it["name"] != sel_order_item:
                continue

            if sel_order_loc == "الكل (إجمالي المعمل)":
                rate = float(it["monthly_consumption_rate"] or 0)
            else:
                if not rates_df.empty:
                    match_r = rates_df[(rates_df["location_id"] == target_loc_id) & (rates_df["item_id"] == iid)]
                    rate = float(match_r.iloc[0]["monthly_tests_rate"]) if not match_r.empty else 0.0
                else:
                    rate = 0.0

            if rate > 0:
                needed_total = rate * months_cover
                current_stock = stock_by_item.get(iid, 0)
                deficit = max(0, needed_total - current_stock)
                unit_label = "اختبار" if it["sub_unit_name"] == "تست" else str(it["sub_unit_name"])
                maj_u_lbl = str(it.get("unit_name") or "علبة")
                tpk_it = tpk_by_item.get(iid, 0.0)

                if deficit > 0:
                    item_allocs = alloc_df[alloc_df["item_id"] == iid] if not alloc_df.empty else pd.DataFrame()
                    if not item_allocs.empty:
                        for _, al in item_allocs.iterrows():
                            default_pct = float(al.get("order_percentage") or 0)
                            m_name = str(al.get("manufacturer_name") or "-")
                            d_code = str(al.get("device_code") or "-")
                            sup_n = sup_name_map.get(int(al["supplier_id"]), "-") if pd.notna(al.get("supplier_id")) else "-"
                            if sel_order_sup != "الكل" and sup_n != sel_order_sup:
                                continue
                            if sel_order_manuf != "الكل" and m_name.strip() != sel_order_manuf:
                                continue
                            if sel_order_dev != "الكل" and d_code.strip() != sel_order_dev:
                                continue

                            row_key = f"{iid}|{sup_n}|{m_name}|{d_code}"
                            ov = overrides.get(row_key, {})
                            is_visible = ov.get("visible", True)
                            eff_pct = float(ov.get("pct", default_pct))
                            share_qty = int(math.ceil(deficit * (eff_pct / 100.0) - 1e-9))
                            disp_mode = ov.get("disp_mode", "sub_unit" if (tpk_it <= 0) else "major_floor")

                            if disp_mode == "sub_unit":
                                final_qty_lbl = f"{share_qty:,.0f} {unit_label}"
                            elif disp_mode == "ceil_box":
                                boxes_ceil = int(math.ceil(share_qty / tpk_it - 1e-9)) if (tpk_it > 0 and share_qty > 0) else 0
                                final_qty_lbl = f"{boxes_ceil} {maj_u_lbl}" if boxes_ceil > 0 else f"{share_qty:,.0f} {unit_label}"
                            else:
                                if tpk_it > 0:
                                    boxes_whole = calc_boxes_25pct_rule(share_qty, tpk_it)
                                    final_qty_lbl = f"{boxes_whole} {maj_u_lbl}"
                                else:
                                    final_qty_lbl = f"{share_qty:,.0f} {unit_label}"

                            if ov.get("custom_qty"):
                                final_qty_lbl = str(ov["custom_qty"]).strip()

                            order_rows.append({
                                "_key": row_key,
                                "_visible": is_visible,
                                "_pct_num": eff_pct,
                                "_default_pct": default_pct,
                                "_share_qty": share_qty,
                                "_unit_label": unit_label,
                                "_maj_u_lbl": maj_u_lbl,
                                "_tpk": tpk_it,
                                "الصنف": str(it["name"]),
                                "التصنيف": str(it_cat_ar),
                                "المورد": sup_n,
                                "الشركة المصنعة": m_name,
                                "كود الجهاز": d_code,
                                "النسبة %": f"{eff_pct:g}%",
                                "الكمية المطلوبة (تفصيلي)": f"{share_qty:,.0f} {unit_label}",
                                "سعة العلبة": f"{int(round(tpk_it)):,} {unit_label}" if tpk_it > 0 else "-",
                                "الكمية المطلوبة": final_qty_lbl
                            })
                    else:
                        if sel_order_sup == "الكل" and sel_order_manuf == "الكل" and sel_order_dev == "الكل":
                            row_key = f"{iid}|-|-|-"
                            ov = overrides.get(row_key, {})
                            is_visible = ov.get("visible", True)
                            eff_pct = float(ov.get("pct", 100.0))
                            qty_def_i = int(math.ceil(deficit * (eff_pct / 100.0) - 1e-9))
                            disp_mode = ov.get("disp_mode", "sub_unit" if (tpk_it <= 0) else "major_floor")

                            if disp_mode == "sub_unit":
                                final_qty_lbl = f"{qty_def_i:,.0f} {unit_label}"
                            elif disp_mode == "ceil_box":
                                boxes_ceil = int(math.ceil(qty_def_i / tpk_it - 1e-9)) if (tpk_it > 0 and qty_def_i > 0) else 0
                                final_qty_lbl = f"{boxes_ceil} {maj_u_lbl}" if boxes_ceil > 0 else f"{qty_def_i:,.0f} {unit_label}"
                            else:
                                if tpk_it > 0:
                                    boxes_whole = calc_boxes_25pct_rule(qty_def_i, tpk_it)
                                    final_qty_lbl = f"{boxes_whole} {maj_u_lbl}"
                                else:
                                    final_qty_lbl = f"{qty_def_i:,.0f} {unit_label}"

                            if ov.get("custom_qty"):
                                final_qty_lbl = str(ov["custom_qty"]).strip()

                            order_rows.append({
                                "_key": row_key,
                                "_visible": is_visible,
                                "_pct_num": eff_pct,
                                "_default_pct": 100.0,
                                "_share_qty": qty_def_i,
                                "_unit_label": unit_label,
                                "_maj_u_lbl": maj_u_lbl,
                                "_tpk": tpk_it,
                                "الصنف": str(it["name"]),
                                "التصنيف": str(it_cat_ar),
                                "المورد": "-",
                                "الشركة المصنعة": "-",
                                "كود الجهاز": "-",
                                "النسبة %": f"{eff_pct:g}%",
                                "الكمية المطلوبة (تفصيلي)": f"{qty_def_i:,.0f} {unit_label}",
                                "سعة العلبة": f"{int(round(tpk_it)):,} {unit_label}" if tpk_it > 0 else "-",
                                "الكمية المطلوبة": final_qty_lbl
                            })

        def _ord_cat_rank(cat_val):
            s = str(cat_val or "").strip()
            if s == "محاليل وكواشف":
                return 0
            if s == "مستهلكات":
                return 1
            return 2

        order_rows = sorted(
            order_rows,
            key=lambda r: (
                _ord_cat_rank(r.get("التصنيف")),
                str(r.get("الصنف") or "").strip().casefold(),
                str(r.get("المورد") or "").strip().casefold(),
                str(r.get("الشركة المصنعة") or "").strip().casefold(),
                str(r.get("كود الجهاز") or "").strip().casefold(),
            )
        )

        visible_order_rows = [r for r in order_rows if r.get("_visible", True)]

        if not order_rows:
            st.success("✅ لا يوجد عجز مطلوب شراؤه بناءً على الفلاتر والمدة المحددة!")
        else:
            # نافذة/دياوج التحديث لبند محدد (تعديل النسبة، إظهار/إخفاء في الطلبية، تعديل الكمية النهائية المرسلة للمورد)
            def _render_ord_update_form(target_row):
                rk = target_row["_key"]
                ov_cur = st.session_state["ord_main_overrides"].get(rk, {})
                st.markdown(f"**الصنف:** {target_row['الصنف']} &nbsp;|&nbsp; **المورد:** {target_row['المورد']} &nbsp;|&nbsp; **الشركة المصنعة:** {target_row['الشركة المصنعة']}")
                new_vis = st.checkbox("إظهار هذا البند في الطلبية", value=bool(target_row["_visible"]), key=f"ord_upd_vis_{rk}")
                new_pct = st.number_input("تعديل النسبة % (لهذه الشاشة فقط)", min_value=0.0, max_value=100.0, value=float(target_row["_pct_num"]), step=5.0, key=f"ord_upd_pct_{rk}")

                dm_opts = ["sub_unit", "ceil_box"]
                dm_labels = {
                    "sub_unit": f"عرض بالوحدة الصغرى ({target_row['_unit_label']})",
                    "ceil_box": f"عرض بالوحدة الكبرى ({target_row['_maj_u_lbl']})"
                }
                cur_dm = ov_cur.get("disp_mode", "sub_unit")
                dm_idx = dm_opts.index(cur_dm) if cur_dm in dm_opts else 0
                new_disp_mode = st.radio(
                    "طريقة عرض وحساب الكمية المطلوبة للمورد:",
                    dm_opts,
                    index=dm_idx,
                    format_func=lambda x: dm_labels[x],
                    key=f"ord_upd_dm_{rk}"
                )

                new_custom_qty = st.text_input(
                    "تعديل الكمية المطلوبة النهائية يدوياً (اختياري — اتركه فارغاً للتطبيق التلقائي للاختيار أعلاه):",
                    value=str(ov_cur.get("custom_qty", "")),
                    placeholder=f"مثال: {target_row['الكمية المطلوبة']}",
                    key=f"ord_upd_cq_{rk}"
                )
                uc1, uc2 = st.columns(2)
                with uc1:
                    if st.button("💾 حفظ التحديث", type="primary", use_container_width=True, key=f"ord_upd_save_{rk}"):
                        st.session_state["ord_main_overrides"][rk] = {
                            "visible": bool(new_vis),
                            "pct": float(new_pct),
                            "disp_mode": new_disp_mode,
                            "custom_qty": new_custom_qty.strip()
                        }
                        st.session_state.pop("ord_active_edit_key", None)
                        st.rerun()
                with uc2:
                    if st.button("إلغاء", use_container_width=True, key=f"ord_upd_cancel_{rk}"):
                        st.session_state.pop("ord_active_edit_key", None)
                        st.rerun()

            if hasattr(st, "dialog"):
                @st.dialog("✏️ تحديث بند في الطلبية")
                def open_ord_update_dialog(target_row):
                    _render_ord_update_form(target_row)

            st.markdown("<br>", unsafe_allow_html=True)

                        # رأس الجدول مع عمود "تحديث" قصاد كل صف
            ord_w = [1.15, 0.85, 0.95, 0.95, 0.8, 0.6, 1.05, 0.85, 1.0, 0.7]
            ord_hdrs = [
                "الصنف",
                "التصنيف",
                "المورد",
                "الشركة المصنعة",
                "كود الجهاز",
                "النسبة %",
                "الكمية (بالوحدة)",
                "سعة العلبة",
                "الكمية المطلوبة",
                "تحديث",
            ]
            oh_c = st.columns(ord_w)
            for idx_oh, h_t in enumerate(ord_hdrs):
                with oh_c[idx_oh]:
                    st.markdown(f"<div class='tbl-hdr-cell'>{h_t}</div>", unsafe_allow_html=True)

            for idx_ord_r, r_item in enumerate(visible_order_rows, start=1):
                rc = st.columns(ord_w)
                with rc[0]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0e4d92; font-weight:800;'>{_clean_ui_text(r_item.get('الصنف'))}</div>", unsafe_allow_html=True)
                with rc[1]:
                    st.markdown(f"<div class='tbl-row-cell'>{_clean_ui_text(r_item.get('التصنيف'))}</div>", unsafe_allow_html=True)
                with rc[2]:
                    st.markdown(f"<div class='tbl-row-cell'>{_clean_ui_text(r_item.get('المورد'))}</div>", unsafe_allow_html=True)
                with rc[3]:
                    st.markdown(f"<div class='tbl-row-cell' style='font-weight:800;'>{_clean_ui_text(r_item.get('الشركة المصنعة'))}</div>", unsafe_allow_html=True)
                with rc[4]:
                    st.markdown(f"<div class='tbl-row-cell'>{_clean_ui_text(r_item.get('كود الجهاز'))}</div>", unsafe_allow_html=True)
                with rc[5]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0284c7; font-weight:800;'>{_clean_ui_text(r_item.get('النسبة %'))}</div>", unsafe_allow_html=True)
                with rc[6]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#dc2626; font-weight:800;'>{_clean_ui_text(r_item.get('الكمية المطلوبة (تفصيلي)'))}</div>", unsafe_allow_html=True)
                with rc[7]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#475569; font-weight:800;'>{_clean_ui_text(r_item.get('سعة العلبة'))}</div>", unsafe_allow_html=True)
                with rc[8]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0e4d92; font-weight:900;'>{_clean_ui_text(r_item.get('الكمية المطلوبة'))}</div>", unsafe_allow_html=True)
                with rc[9]:
                    if st.button("تحديث", key=f"ord_btn_upd_{idx_ord_r}_{r_item['_key']}", use_container_width=True):
                        st.session_state["ord_active_edit_key"] = r_item["_key"]
                        if hasattr(st, "dialog"):
                            open_ord_update_dialog(r_item)

            if not hasattr(st, "dialog") and st.session_state.get("ord_active_edit_key"):
                t_key = st.session_state["ord_active_edit_key"]
                t_row = next((x for x in order_rows if x["_key"] == t_key), None)
                if t_row:
                    with st.container(border=True):
                        _render_ord_update_form(t_row)

            hidden_count = len(order_rows) - len(visible_order_rows)
            if hidden_count > 0:
                st.caption(f"ℹ️ يوجد **{hidden_count}** بند مخفي مؤقتاً من الطلبية — اضغط **Reset all** بالأسفل لإعادة إظهار جميع البنود والنسب الافتراضية.")

            if not hasattr(st, "dialog") and st.session_state.get("ord_active_edit_key"):
                t_key = st.session_state["ord_active_edit_key"]
                t_row = next((x for x in order_rows if x["_key"] == t_key), None)
                if t_row:
                    with st.container(border=True):
                        _render_ord_update_form(t_row)

            # تجهيز ملف التصدير (Excel/CSV + PDF) مع زر Reset all بجانبهما
            if visible_order_rows:
                df_ord = pd.DataFrame([{
                    "الصنف": r["الصنف"],
                    "التصنيف": r["التصنيف"],
                    "المورد": r["المورد"],
                    "الشركة المصنعة": r["الشركة المصنعة"],
                    "كود الجهاز": r["كود الجهاز"],
                    "النسبة %": r["النسبة %"],
                    "الكمية (بالوحدة)": r["الكمية المطلوبة (تفصيلي)"],
                    "سعة العلبة": r.get("سعة العلبة", "-"),
                    "الكمية المطلوبة": r["الكمية المطلوبة"]
                } for r in visible_order_rows])
                file_tag = "all_lab" if sel_order_loc == "الكل (إجمالي المعمل)" else sel_order_loc
                xlsx_bytes = generate_orders_excel_by_supplier(df_ord)
                st.session_state["ord_last_xlsx_bytes"] = xlsx_bytes
                csv_bytes = xlsx_bytes
                pdf_bytes = generate_orders_pdf_by_supplier(df_ord)
                st.session_state["ord_last_pdf_bytes"] = pdf_bytes

                st.markdown("<br>", unsafe_allow_html=True)
                b_ex, b_pdf, b_rst = st.columns([1.2, 1.2, 0.9], gap="small")
                with b_ex:
                    st.download_button(
                        "📥 تحميل التقرير (Excel / CSV)",
                        data=csv_bytes,
                        file_name=f"order_{file_tag}_{months_cover}_months.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        type="primary",
                        key="ord_dl_csv",
                        use_container_width=True
                    )
                with b_pdf:
                    st.download_button(
                        "📄 تحميل التقرير (PDF)",
                        data=pdf_bytes,
                        file_name=f"order_{file_tag}_{months_cover}_months.pdf",
                        mime="application/pdf",
                        type="secondary",
                        key="ord_dl_pdf",
                        use_container_width=True
                    )
                with b_rst:
                    if st.button("🔄 Reset all", key="ord_reset_all_btn", use_container_width=True):
                        st.session_state["ord_main_overrides"] = {}
                        st.session_state.pop("ord_active_edit_key", None)
                        st.rerun()

elif selected_page == "↳ 📤 طلب من الشركات":
    render_page_header("📤 طلب من الشركات")

    items_df_po = get_df("items")
    locs_df_po = get_df("locations")
    rates_df_po = get_df("location_consumption_rates")
    sups_df_po = get_df("suppliers")
    alloc_df_po = get_df("item_manufacturer_allocations")

    sub_locs_po = locs_df_po[locs_df_po["location_type"] != "main"] if not locs_df_po.empty else pd.DataFrame()
    loc_opts_po = ["الكل (إجمالي المعمل)"] + (sub_locs_po["name"].tolist() if not sub_locs_po.empty else [])

    with st.container(border=True):
        p_c1, p_c2, p_c3 = st.columns(3, gap="small")
        with p_c1:
            sel_po_loc = st.selectbox("🏥 الوحدة أو الفرع:", loc_opts_po, key="spo_flt_loc")
        with p_c2:
            months_po = st.slider("📅 عدد الشهور المطلوب تغطيتها:", min_value=1, max_value=12, value=3, key="spo_months_sld")
        with p_c3:
            sup_opts_po = sups_df_po["name"].tolist() if not sups_df_po.empty else []
            sel_po_sup = st.selectbox("🏢 اختر الشركة الموردة:", sup_opts_po if sup_opts_po else ["-"], key="spo_flt_sup")

    if sel_po_loc == "الكل (إجمالي المعمل)":
        inv_res_po = supabase.table("inventory").select("tests_available, batches(item_id)").eq("location_id", 1).execute()
    else:
        target_loc_id_po = int(sub_locs_po[sub_locs_po["name"] == sel_po_loc].iloc[0]["id"])
        inv_res_po = supabase.table("inventory").select("tests_available, batches(item_id)").eq("location_id", target_loc_id_po).execute()

    stock_by_item_po = {}
    for r in (inv_res_po.data or []):
        if r.get("batches"):
            iid = r["batches"]["item_id"]
            stock_by_item_po[iid] = stock_by_item_po.get(iid, 0) + float(r["tests_available"])

    sup_name_map_po = {int(sr["id"]): str(sr["name"]) for _, sr in sups_df_po.iterrows()} if not sups_df_po.empty else {}

    po_rows_all = []
    for _, it in items_df_po.iterrows():
        iid = int(it["id"])
        if sel_po_loc == "الكل (إجمالي المعمل)":
            rate = float(it["monthly_consumption_rate"] or 0)
        else:
            if not rates_df_po.empty:
                match_r = rates_df_po[(rates_df_po["location_id"] == target_loc_id_po) & (rates_df_po["item_id"] == iid)]
                rate = float(match_r.iloc[0]["monthly_tests_rate"]) if not match_r.empty else 0.0
            else:
                rate = 0.0
        if rate > 0:
            needed_total = rate * months_po
            current_stock = stock_by_item_po.get(iid, 0)
            deficit = max(0, needed_total - current_stock)
            unit_label = "اختبار" if it["sub_unit_name"] == "تست" else it["sub_unit_name"]
            if deficit > 0:
                item_allocs = alloc_df_po[alloc_df_po["item_id"] == iid] if not alloc_df_po.empty else pd.DataFrame()
                if not item_allocs.empty:
                    for _, al in item_allocs.iterrows():
                        pct_val = float(al.get("order_percentage") or 0)
                        sup_n = sup_name_map_po.get(int(al["supplier_id"]), "-") if pd.notna(al.get("supplier_id")) else "-"
                        if sup_n != sel_po_sup:
                            continue
                        share_qty = int(math.ceil(deficit * (pct_val / 100.0) - 1e-9))
                        po_rows_all.append({
                            "الصنف": str(it["name"]),
                            "الشركة المصنعة": str(al.get("manufacturer_name") or "-"),
                            "كود الجهاز": str(al.get("device_code") or "-"),
                            "الكمية المطلوبة": float(share_qty),
                            "الوحدة": str(unit_label)
                        })

    with st.container(border=True):
        st.markdown("<h3 class='section-center-title'>🔎 معاينة البيانات التي ستظهر داخل الـ PDF قبل الإصدار</h3>", unsafe_allow_html=True)
        st.markdown("""
        <div style="background:#f8fafc; border:1.5px solid #cbd5e1; border-radius:12px; padding:12px 16px; margin-bottom:12px; line-height:1.8;">
            <b>معامل التحاليل الطبية وأبحاث الدم والغدد — أ.د/ أسامة عبدالمتعال منصور</b><br>
            تسجيل ضريبي: <b>761004653</b> &nbsp;|&nbsp; تاريخ إصدارها: <b>2024/02/01</b> &nbsp;|&nbsp; كود النشاط: <b>8690</b><br>
            العنوان: <b>78 ش طلعت حرب - إمبابة</b>
        </div>
        """, unsafe_allow_html=True)

        if not po_rows_all:
            st.info(f"ℹ️ لا توجد أصناف مطلوبة للشركة (**{sel_po_sup}**) للمدة المحددة ({months_po} شهور).")
        else:
            df_po_view = pd.DataFrame(po_rows_all)
            styled_po_rows = []
            for idx_p, r_p in enumerate(po_rows_all, start=1):
                styled_po_rows.append([
                    str(idx_p),
                    (r_p["الصنف"], "color:#0e4d92; font-weight:800;"),
                    r_p["الشركة المصنعة"],
                    r_p["كود الجهاز"],
                    (f"{r_p['الكمية المطلوبة']:,.0f}", "color:#dc2626; font-weight:800;"),
                    (r_p["الوحدة"], "color:#0d9488; font-weight:800;"),
                    ""
                ])
            render_styled_table(
                ["م", "الصنف", "الشركة المصنعة", "كود الجهاز", "الكمية المطلوبة", "الوحدة", "ملاحظات / السعر (فارغ)"],
                styled_po_rows
            )

            df_po_excel = build_supplier_po_excel_df(df_po_view, sel_po_sup, months_po)
            po_pdf_bytes = generate_supplier_po_pdf(df_po_view, sel_po_sup, months_po, sel_po_loc)
            po_csv_bytes = df_po_excel.to_csv(index=False).encode("utf-8-sig")
            safe_sup_fn = "".join(ch if ch.isalnum() or ch in ("_", "-") else "_" for ch in sel_po_sup)

            st.markdown("<br>", unsafe_allow_html=True)
            pc_dl1, pc_dl2 = st.columns(2)
            with pc_dl1:
                st.download_button(
                    f"📄 إصدار طلب شراء ({sel_po_sup}) - PDF",
                    data=po_pdf_bytes,
                    file_name=f"PO_{safe_sup_fn}_{months_po}M_{date.today()}.pdf",
                    mime="application/pdf",
                    type="secondary",
                    key=f"spo_pdf_{safe_sup_fn}",
                    use_container_width=True
                )
            with pc_dl2:
                st.download_button(
                    f"📥 إصدار طلب شراء ({sel_po_sup}) - Excel/CSV",
                    data=po_csv_bytes,
                    file_name=f"PO_{safe_sup_fn}_{months_po}M_{date.today()}.csv",
                    mime="text/csv",
                    type="primary",
                    key=f"spo_csv_{safe_sup_fn}",
                    use_container_width=True
                )

# =========================================================================
# 7. شاشة: إضافة فاتورة (خط أسود بولد أصغر بـ 2pt + نسبة الضريبة بجانب الضريبة في نفس الصف)
# =========================================================================
elif selected_page == "↳ 📥 إضافة فاتورة":
    items_df = get_df("items")
    suppliers_df = get_df("suppliers")
    alloc_df = get_df("item_manufacturer_allocations")

    if "draft_invoice_items" not in st.session_state:
        st.session_state.draft_invoice_items = []

    st.markdown("""
    <style>
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) > div.element-container:has(.inv-box-marker) {
        display: none !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) [data-testid="stWidgetLabel"] {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        width: 100% !important;
        text-align: center !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) [data-testid="stWidgetLabel"] p,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) [data-testid="stWidgetLabel"] label,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) [data-testid="stWidgetLabel"] span {
        text-align: center !important;
        width: 100% !important;
        font-family: 'Cairo', sans-serif !important;
        font-size: 14px !important;
        font-weight: 900 !important;
        color: #000000 !important;
        margin-bottom: 5px !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) .stTextInput input,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) .stNumberInput input,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) .stDateInput input,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) [data-baseweb="select"] span,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) [data-baseweb="select"] div {
        font-size: 13px !important;
        font-weight: 800 !important;
        color: #000000 !important;
        text-align: center !important;
        justify-content: center !important;
    }
    .inv-section-heading {
        color: #000000;
        font-size: 16px;
        font-weight: 900;
        margin: 0 0 10px 0;
        text-align: right !important;
    }
    .inv-center-btn-wrap .stButton {
        width: 100% !important;
        display: flex !important;
        justify-content: center !important;
    }
    .inv-center-btn-wrap .stButton > button {
        width: 100% !important;
        font-size: 15px !important;
        font-weight: 900 !important;
        min-height: 44px !important;
        border-radius: 12px !important;
    }
    </style>
    """, unsafe_allow_html=True)

    if items_df.empty or suppliers_df.empty:
        st.warning("⚠️ برجاء إضافة الأصناف والشركات أولاً من صفحة '⚙️ التكويد'.")
    else:
        with st.container(border=True):
            st.markdown('<span class="inv-box-marker"></span>', unsafe_allow_html=True)
            st.markdown('<div class="inv-section-heading">بيانات الفاتورة الرئيسية</div>', unsafe_allow_html=True)

            cur_tax_mode = st.session_state.get("inv_hdr_tax_mode", "بدون ضريبة")
            if cur_tax_mode == "إضافة ضريبة":
                hc1, hc2, hc3, hc4, hc5 = st.columns([1.25, 1.0, 1.05, 1.05, 0.85], gap="small")
            else:
                hc1, hc2, hc3, hc4 = st.columns(4, gap="small")
                hc5 = None

            sup_choice = hc1.selectbox("الشركة الموردة", suppliers_df["name"].tolist(), key="inv_hdr_sup_sel")
            selected_sup = suppliers_df[suppliers_df["name"] == sup_choice].iloc[0]

            inv_num_txt = hc2.text_input("رقم الفاتورة (اختياري)", key="inv_hdr_num")
            rec_date = hc3.date_input("تاريخ الفاتورة / التوريد", value=date.today(), key="inv_hdr_date")
            tax_mode = hc4.selectbox("الضريبة على الفاتورة بالكامل", ["بدون ضريبة", "إضافة ضريبة"], key="inv_hdr_tax_mode")

            has_tax_bool = (tax_mode == "إضافة ضريبة")
            if has_tax_bool and hc5 is not None:
                tax_rate_val = hc5.number_input(
                    "نسبة الضريبة (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=14.0,
                    step=0.5,
                    key="inv_hdr_tax_rate"
                )
            else:
                tax_rate_val = 0.0

        with st.container(border=True):
            st.markdown('<span class="inv-box-marker"></span>', unsafe_allow_html=True)
            st.markdown('<div class="inv-section-heading">إضافة صنف إلى الفاتورة</div>', unsafe_allow_html=True)

            # السطر الأول: اختر الصنف / التحليل، الكمية الواردة (عدد العلب)، الشركة المصنعة، كود الجهاز
            r1_c1, r1_c2, r1_c3, r1_c4 = st.columns(4, gap="small")
            with r1_c1:
                item_choice = st.selectbox("اختر الصنف / التحليل", items_df["name"].tolist(), key="add_inv_item_sel")
                selected_item = items_df[items_df["name"] == item_choice].iloc[0]
                sub_u = "اختبار" if selected_item["sub_unit_name"] == "تست" else selected_item["sub_unit_name"]
            with r1_c2:
                kits_qty = st.number_input(f"الكمية الواردة (عدد الـ {selected_item['unit_name']})", min_value=0.01, value=1.0, step=0.25, format="%.2f", key="add_inv_kits")
            with r1_c3:
                item_allocs = alloc_df[alloc_df["item_id"] == int(selected_item["id"])] if not alloc_df.empty else pd.DataFrame()
                m_suggestions = sorted(list({str(x) for x in item_allocs["manufacturer_name"].dropna().tolist() if str(x).strip()})) if not item_allocs.empty else []
                m_options = m_suggestions if m_suggestions else ["-"]
                manufacturer_sel = st.selectbox("الشركة المصنعة", m_options, key="add_inv_m_sel")
                manufacturer_name = "" if manufacturer_sel == "-" else manufacturer_sel
            with r1_c4:
                d_suggestions = sorted(list({str(x) for x in item_allocs["device_code"].dropna().tolist() if str(x).strip()})) if not item_allocs.empty else []
                d_options = d_suggestions if d_suggestions else ["-"]
                device_sel = st.selectbox("كود الجهاز", d_options, key="add_inv_d_sel")
                device_code = "" if device_sel == "-" else device_sel

            # السطر الثاني: عدد الاختبارات داخل كل علبة، سعر العلبة، رقم التشغيلة، تاريخ الصلاحية
            r2_c1, r2_c2, r2_c3, r2_c4 = st.columns(4, gap="small")
            with r2_c1:
                tests_per_kit = st.number_input(f"عدد الـ ({sub_u}) داخل كل {selected_item['unit_name']}", min_value=1, value=100, step=1, key="add_inv_tpk")
            with r2_c2:
                kit_price_before_tax = st.number_input(
                    f"سعر الـ ({selected_item['unit_name']}) الواحد بالجنيه (قبل الضريبة)",
                    min_value=0.0,
                    step=1.0,
                    format="%.2f",
                    key="add_inv_kp"
                )
            with r2_c3:
                lot_number = st.text_input("رقم التشغيلة (Lot Number)", key="add_inv_lot")
            with r2_c4:
                expiry_date = st.date_input("تاريخ الصلاحية", value=date.today(), key="add_inv_exp")

            total_tests_line = int(round(float(kits_qty) * float(tests_per_kit)))
            unit_price_line = (float(kit_price_before_tax) / float(tests_per_kit)) if int(tests_per_kit) > 0 else 0.0
            line_subtotal = float(kits_qty) * float(kit_price_before_tax)

            st.caption(
                f"إجمالي البنود في هذا السطر: **{fmt_num_exact(total_tests_line)}** {sub_u} | "
                f"سعر الـ ({sub_u}) التقديري: **{unit_price_line:,.2f} ج.م** | "
                f"إجمالي البند (قبل الضريبة): **{line_subtotal:,.2f} ج.م**"
            )

            # زر إضافة الصنف إلى قائمة الفاتورة في منتصف الصفحة تماماً
            _, b_mid, _ = st.columns([1.4, 1.8, 1.4], gap="small")
            with b_mid:
                st.markdown('<div class="inv-center-btn-wrap">', unsafe_allow_html=True)
                if st.button("➕ إضافة الصنف إلى قائمة الفاتورة", type="primary", key="push_inv_line_btn", use_container_width=True):
                    if not lot_number.strip():
                        st.error("برجاء إدخال رقم التشغيلة.")
                    else:
                        st.session_state.draft_invoice_items.append({
                            "item_id": int(selected_item["id"]),
                            "item_name": str(selected_item["name"]),
                            "unit_name": str(selected_item["unit_name"]),
                            "sub_unit_name": str(sub_u),
                            "manufacturer_name": manufacturer_name.strip(),
                            "device_code": device_code.strip(),
                            "lot_number": lot_number.strip(),
                            "expiry_date": str(expiry_date),
                            "kits_qty": float(kits_qty),
                            "tests_per_kit": int(tests_per_kit),
                            "total_tests": float(total_tests_line),
                            "kit_price": float(kit_price_before_tax),
                            "unit_price_per_test": float(unit_price_line),
                            "line_subtotal": float(line_subtotal)
                        })
                        st.success(f"✅ تمت إضافة ({selected_item['name']}) إلى قائمة الفاتورة الحالية.")
                        st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

            if st.session_state.draft_invoice_items:
                _, b_clr, _ = st.columns([1.6, 1.4, 1.6], gap="small")
                with b_clr:
                    if st.button("🗑️ تفريغ القائمة المؤقتة", key="clear_draft_inv_btn", use_container_width=True):
                        st.session_state.draft_invoice_items = []
                        st.rerun()

        draft_list = st.session_state.draft_invoice_items
        if draft_list:
            with st.container(border=True):
                st.markdown(f"### 📋 أصناف الفاتورة الحالية ({len(draft_list)} صنف) — المورد: **{selected_sup['name']}**")
                d_tbl_rows = []
                for idx_d, d_row in enumerate(draft_list, start=1):
                    d_tbl_rows.append([
                        str(idx_d),
                        (d_row["item_name"], "color:#0e4d92; font-weight:800;"),
                        d_row["manufacturer_name"] or "-",
                        d_row["device_code"] or "-",
                        d_row["lot_number"],
                        d_row["expiry_date"],
                        f"{fmt_num_exact(d_row['kits_qty'])} {d_row['unit_name']}",
                        f"{d_row['kit_price']:,.2f} ج.م",
                        (f"{d_row['line_subtotal']:,.2f} ج.م", "color:#0284c7; font-weight:800;")
                    ])
                render_styled_table(
                    ["#", "الصنف", "الشركة المصنعة", "كود الجهاز", "التشغيلة", "الصلاحية", "الكمية", "سعر الوحدة الكبرى", "إجمالي البند"],
                    d_tbl_rows
                )

                del_d_idx = st.selectbox(
                    "حذف بند من القائمة المؤقتة (اختياري):",
                    range(len(draft_list)),
                    format_func=lambda i: f"بند #{i+1}: {draft_list[i]['item_name']} ({fmt_num_exact(draft_list[i]['kits_qty'])} {draft_list[i]['unit_name']})",
                    key="del_draft_line_sel"
                )
                if st.button("➖ حذف البند المختار", key="del_draft_line_btn"):
                    st.session_state.draft_invoice_items.pop(del_d_idx)
                    st.rerun()

                subtotal_inv = sum(float(x["line_subtotal"]) for x in draft_list)
                tax_val_inv = (subtotal_inv * (float(tax_rate_val) / 100.0)) if has_tax_bool else 0.0
                net_total_inv = subtotal_inv + tax_val_inv

                st.markdown("---")
                s_c1, s_c2, s_c3 = st.columns(3)
                s_c1.metric("💵 الإجمالي قبل الضريبة", f"{subtotal_inv:,.2f} ج.م")
                s_c2.metric(f"🧾 قيمة الضريبة ({tax_rate_val:g}%)" if has_tax_bool else "🧾 الضريبة", f"{tax_val_inv:,.2f} ج.م")
                s_c3.metric("💳 صافي الفاتورة النهائي", f"{net_total_inv:,.2f} ج.م")

                if st.button("💾 حفظ وترحيل الفاتورة بالكامل للمخزن وحسابات الشركات", type="primary", key="commit_full_invoice_btn"):
                    inv_created_id = None
                    try:
                        inv_ins = supabase.table("supplier_invoices").insert({
                            "invoice_number": inv_num_txt.strip(),
                            "supplier_id": int(selected_sup["id"]),
                            "invoice_date": str(rec_date),
                            "has_tax": bool(has_tax_bool),
                            "tax_rate": float(tax_rate_val),
                            "subtotal_amount": float(round(subtotal_inv, 2)),
                            "tax_amount": float(round(tax_val_inv, 2)),
                            "total_amount": float(round(net_total_inv, 2)),
                            "paid_amount": 0.0,
                            "remaining_amount": float(round(net_total_inv, 2)),
                            "payment_status": "unpaid",
                            "created_by": int(user["id"])
                        }).execute()
                        if inv_ins.data:
                            inv_created_id = inv_ins.data[0]["id"]
                    except Exception:
                        st.error("⚠️ تأكد من إنشاء جدول supplier_invoices في Supabase أولاً.")
                        st.stop()

                    def _safe_db_num(val):
                        f_val = float(val)
                        return int(round(f_val)) if abs(f_val - round(f_val)) < 1e-9 else f_val

                    for d_item in draft_list:
                        kits_db_val = _safe_db_num(d_item["kits_qty"])
                        tpk_db_val = _safe_db_num(d_item["tests_per_kit"])
                        tests_db_val = _safe_db_num(d_item["total_tests"])

                        b_payload = {
                            "item_id": int(d_item["item_id"]),
                            "supplier_id": int(selected_sup["id"]),
                            "lot_number": d_item["lot_number"],
                            "expiry_date": d_item["expiry_date"],
                            "tests_per_kit": tpk_db_val,
                            "unit_price_per_test": float(d_item["unit_price_per_test"]),
                            "kit_price": float(d_item["kit_price"]),
                            "initial_kits": kits_db_val,
                            "received_date": str(rec_date),
                            "created_by": int(user["id"])
                        }
                        try:
                            b_ins = supabase.table("batches").insert({
                                **b_payload,
                                "manufacturer_name": d_item["manufacturer_name"],
                                "device_code": d_item["device_code"],
                                "invoice_id": inv_created_id
                            }).execute()
                        except Exception:
                            b_ins = supabase.table("batches").insert(b_payload).execute()

                        new_b_id = b_ins.data[0]["id"]
                        supabase.table("inventory").insert({
                            "location_id": 1,
                            "batch_id": new_b_id,
                            "kits_available": kits_db_val,
                            "tests_available": tests_db_val
                        }).execute()

                    log_user_action(
                        user,
                        "إضافة فاتورة متعددة الأصناف",
                        "إضافة فاتورة",
                        f"إضافة فاتورة #{inv_created_id or '-'} لشركة ({selected_sup['name']}) بعدد {len(draft_list)} صنف | صافي: {net_total_inv:,.2f} ج.م",
                        "المخزن الرئيسي"
                    )
                    st.session_state.draft_invoice_items = []
                    st.success(f"🎉 تم حفظ الفاتورة بالكامل ({len(draft_list)} صنف) بإجمالي **{net_total_inv:,.2f} ج.م** وترحيلها للمخزن وشاشة **💳 فواتير الشركات**!")
                    st.rerun()

# =========================================================================
# 7B. شاشة مستقلة: فواتير الشركات (الدفع + الأرشيف + نافذة دفع منبثقة)
# =========================================================================
elif selected_page == "💳 فواتير الشركات":
    st.markdown("""
    <style>
    div[data-testid="stVerticalBlock"]:has(> div.element-container .finv-box-marker) > div.element-container:has(.finv-box-marker) {
        display: none !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .finv-box-marker) [data-testid="stWidgetLabel"] {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        width: 100% !important;
        text-align: center !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .finv-box-marker) [data-testid="stWidgetLabel"] p,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .finv-box-marker) [data-testid="stWidgetLabel"] label,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .finv-box-marker) [data-testid="stWidgetLabel"] span {
        text-align: center !important;
        width: 100% !important;
        font-family: 'Cairo', sans-serif !important;
        font-size: 14px !important;
        font-weight: 900 !important;
        color: #000000 !important;
        margin-bottom: 5px !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .finv-box-marker) .stNumberInput input,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .finv-box-marker) .stDateInput input,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .finv-box-marker) [data-baseweb="select"] span,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .finv-box-marker) [data-baseweb="select"] div {
        font-size: 13px !important;
        font-weight: 800 !important;
        color: #000000 !important;
        text-align: center !important;
        justify-content: center !important;
    }
    </style>
    """, unsafe_allow_html=True)

    render_page_header("💳 فواتير الشركات")

    sups_df_f = get_df("suppliers")
    sup_map_f = {int(r["id"]): str(r["name"]) for _, r in sups_df_f.iterrows()} if not sups_df_f.empty else {}

    if "inv_payment_methods_cache" not in st.session_state:
        st.session_state.inv_payment_methods_cache = {}
    if "inv_payer_name_cache" not in st.session_state:
        st.session_state.inv_payer_name_cache = {}

    try:
        inv_list_res = supabase.table("supplier_invoices").select("*").order("id", desc=False).execute()
        inv_records = inv_list_res.data or []
    except Exception:
        inv_records = []

    if not inv_records:
        st.info("ℹ️ لا توجد فواتير مسجلة للشركات حتى الآن. يمكنك إضافة فاتورة من شاشة **↳ 📥 إضافة فاتورة**.")
    else:
        status_ar_map = {
            "unpaid": "غير مسددة",
            "partial": "تم سداد جزئي",
            "paid": "تم سداد الفاتورة"
        }

        def _render_invoice_items_view_panel(inv_row, sup_name):
            if not can_view_invoice_details(user):
                st.warning("⛔ غير مسموح بعرض تفاصيل الفاتورة إلا لرئيس مجلس الإدارة أو نائب رئيس مجلس الإدارة أو المدير العام.")
                return
            f_id = int(inv_row["id"])
            inv_code = str(inv_row.get("invoice_number") or "").strip()
            inv_code_disp = inv_code if inv_code and inv_code.lower() != "none" else f"#{f_id}"

            hdr_c1, hdr_c2 = st.columns([3.0, 1.0], gap="small")
            with hdr_c1:
                st.markdown(f"**الشركة الموردة:** {sup_name} &nbsp;|&nbsp; **رقم الفاتورة:** `{inv_code_disp}`")
            with hdr_c2:
                edit_flag_key = f"finv_edit_mode_{f_id}"
                is_edit_mode = bool(st.session_state.get(edit_flag_key, False))
                if st.button("✏️ Edit" if not is_edit_mode else "إلغاء التعديل", key=f"finv_toggle_edit_{f_id}", use_container_width=True):
                    st.session_state[edit_flag_key] = not is_edit_mode
                    st.rerun()

            b_rows = []
            try:
                b_rows = (
                    supabase.table("batches")
                    .select("id, item_id, initial_kits, kit_price, unit_price_per_test, tests_per_kit, items(name, unit_name)")
                    .eq("invoice_id", f_id)
                    .order("id")
                    .execute()
                    .data
                    or []
                )
            except Exception:
                b_rows = []

            item_price_rows = []
            calc_sub = 0.0
            parsed_batches = []
            for br in b_rows:
                it_obj = br.get("items") or {}
                it_name = _clean_ui_text(it_obj.get("name"), "-")
                u_lbl = _clean_ui_text(it_obj.get("unit_name"), "علبة")

                raw_qty = br.get("initial_kits")
                if raw_qty is not None and str(raw_qty).strip() not in ("", "None", "nan"):
                    qty_val = float(raw_qty)
                else:
                    qty_val = 1.0
                if qty_val <= 0:
                    qty_val = 1.0

                tpk = float(br.get("tests_per_kit") or 0.0)
                kp = br.get("kit_price")
                if kp is not None and str(kp).strip() not in ("", "None", "nan"):
                    unit_price_val = float(kp)
                else:
                    up = float(br.get("unit_price_per_test") or 0.0)
                    unit_price_val = up * tpk if tpk > 0 else up

                line_total_val = qty_val * unit_price_val
                calc_sub += line_total_val
                parsed_batches.append({
                    "id": int(br["id"]),
                    "name": it_name,
                    "unit_name": u_lbl,
                    "qty": qty_val,
                    "tpk": tpk,
                    "kit_price": unit_price_val,
                    "line_total": line_total_val
                })

                item_price_rows.append([
                    (it_name, "color:#0e4d92; font-weight:800;"),
                    (f"{unit_price_val:,.2f} ج.م", "color:#0f172a; font-weight:800;"),
                    (f"{fmt_num_exact(qty_val)} {u_lbl}", "color:#0284c7; font-weight:800;"),
                    (f"{line_total_val:,.2f} ج.م", "color:#0d9488; font-weight:900;")
                ])

            subtotal_v = float(inv_row.get("subtotal_amount") or 0.0)
            has_tax = bool(inv_row.get("has_tax"))
            tax_rate = float(inv_row.get("tax_rate") or 0.0)
            tax_amt = float(inv_row.get("tax_amount") or 0.0)
            total_v = float(inv_row.get("total_amount") or 0.0)

            if item_price_rows:
                eff_sub = subtotal_v if subtotal_v > 0 else calc_sub
                if has_tax or tax_amt > 0 or tax_rate > 0:
                    eff_tax_amt = tax_amt if tax_amt > 0 else (eff_sub * (tax_rate / 100.0) if tax_rate > 0 else 0.0)
                    eff_total = total_v if total_v > 0 else (eff_sub + eff_tax_amt)
                    tax_lbl = f"القيمة الضريبية ({tax_rate:g}%)" if tax_rate > 0 else "القيمة الضريبية"
                    item_price_rows.append([
                        ("الإجمالي (قبل الضريبة)", "background:#f1f5f9; color:#0f172a; font-weight:900;"),
                        ("", "background:#f1f5f9;"),
                        ("", "background:#f1f5f9;"),
                        (f"{eff_sub:,.2f} ج.م", "background:#f1f5f9; color:#0e4d92; font-weight:900;")
                    ])
                    item_price_rows.append([
                        (tax_lbl, "background:#fef9c3; color:#854d0e; font-weight:900;"),
                        ("", "background:#fef9c3;"),
                        ("", "background:#fef9c3;"),
                        (f"{eff_tax_amt:,.2f} ج.م", "background:#fef9c3; color:#854d0e; font-weight:900;")
                    ])
                    item_price_rows.append([
                        ("الإجمالي النهائي (شامل الضريبة)", "background:#dcfce7; color:#166534; font-weight:900;"),
                        ("", "background:#dcfce7;"),
                        ("", "background:#dcfce7;"),
                        (f"{eff_total:,.2f} ج.م", "background:#dcfce7; color:#166534; font-weight:900;")
                    ])
                else:
                    eff_total = total_v if total_v > 0 else eff_sub
                    item_price_rows.append([
                        ("الإجمالي", "background:#f1f5f9; color:#0f172a; font-weight:900;"),
                        ("", "background:#f1f5f9;"),
                        ("", "background:#f1f5f9;"),
                        (f"{eff_total:,.2f} ج.م", "background:#f1f5f9; color:#0e4d92; font-weight:900;")
                    ])
                render_styled_table(["الصنف", "سعر الوحدة", "العدد", "إجمالي الصنف"], item_price_rows)
            else:
                st.info("ℹ️ لا توجد أصناف مرتبطة بهذه الفاتورة في جدول التشغيلات حالياً.")

            if has_tax or tax_amt > 0 or tax_rate > 0:
                if tax_rate > 0:
                    st.success(f"🧾 يوجد ضريبة على الفاتورة ({tax_rate:g}%)")
                else:
                    st.success("🧾 يوجد ضريبة على الفاتورة")
            else:
                st.caption("بدون ضريبة")

            if st.session_state.get(edit_flag_key, False) and parsed_batches:
                st.markdown("---")
                st.markdown("##### ✏️ تعديل سعر الوحدة والضريبة (العدد ثابت ولا يتم تعديله)")

                cur_has_tax = bool(has_tax or tax_amt > 0 or tax_rate > 0)
                tax_choice_opts = ["بدون ضريبة", "يوجد ضريبة"]
                tax_choice_idx = 1 if cur_has_tax else 0

                tx_c1, tx_c2 = st.columns([1.4, 1.0], gap="small")
                with tx_c1:
                    edit_tax_choice = st.selectbox(
                        "حالة الضريبة على الفاتورة",
                        tax_choice_opts,
                        index=tax_choice_idx,
                        key=f"finv_edit_tax_mode_{f_id}"
                    )
                edit_has_tax = (edit_tax_choice == "يوجد ضريبة")
                with tx_c2:
                    default_rate = float(tax_rate) if float(tax_rate) > 0 else 14.0
                    edit_tax_rate = st.number_input(
                        "نسبة الضريبة (%)",
                        min_value=0.0,
                        max_value=100.0,
                        value=default_rate,
                        step=0.5,
                        disabled=(not edit_has_tax),
                        key=f"finv_edit_tax_rate_{f_id}"
                    )
                eff_edit_rate = float(edit_tax_rate) if edit_has_tax else 0.0

                updated_prices = {}
                new_sub_calc = 0.0
                for pb in parsed_batches:
                    ec1, ec2, ec3, ec4 = st.columns([1.6, 1.3, 1.0, 1.2], gap="small")
                    with ec1:
                        st.markdown(f"<div class='tbl-row-cell' style='color:#0e4d92; font-weight:800;'>{pb['name']}</div>", unsafe_allow_html=True)
                    with ec2:
                        new_up = st.number_input(
                            "سعر الوحدة",
                            min_value=0.0,
                            value=float(pb["kit_price"]),
                            step=1.0,
                            format="%.2f",
                            label_visibility="collapsed",
                            key=f"finv_edit_up_{f_id}_{pb['id']}"
                        )
                        updated_prices[pb["id"]] = float(new_up)
                    with ec3:
                        st.markdown(f"<div class='tbl-row-cell' style='color:#0284c7; font-weight:800;'>{fmt_num_exact(pb['qty'])} {pb['unit_name']}</div>", unsafe_allow_html=True)
                    line_new = float(new_up) * float(pb["qty"])
                    new_sub_calc += line_new
                    with ec4:
                        st.markdown(f"<div class='tbl-row-cell' style='color:#0d9488; font-weight:900;'>{line_new:,.2f} ج.م</div>", unsafe_allow_html=True)

                new_tax_calc = (new_sub_calc * (eff_edit_rate / 100.0)) if edit_has_tax else 0.0
                new_tot_calc = new_sub_calc + new_tax_calc
                paid_cur = float(inv_row.get("paid_amount") or 0.0)
                new_rem_calc = max(0.0, round(new_tot_calc - paid_cur, 2))
                new_pay_status = "paid" if new_rem_calc <= 0 else ("partial" if paid_cur > 0 else "unpaid")

                st.caption(
                    f"الإجمالي الجديد (قبل الضريبة): **{new_sub_calc:,.2f} ج.م** | "
                    f"الضريبة ({eff_edit_rate:g}%): **{new_tax_calc:,.2f} ج.م** | "
                    f"الإجمالي النهائي الجديد: **{new_tot_calc:,.2f} ج.م**"
                )

                if st.button("💾 حفظ تعديل الأسعار والضريبة وتحديث الفاتورة والمخزن", type="primary", key=f"finv_save_edit_{f_id}", use_container_width=True):
                    for pb in parsed_batches:
                        np_val = float(updated_prices[pb["id"]])
                        tpk_v = float(pb["tpk"])
                        up_test_val = (np_val / tpk_v) if tpk_v > 0 else np_val
                        supabase.table("batches").update({
                            "kit_price": round(np_val, 2),
                            "unit_price_per_test": round(up_test_val, 4)
                        }).eq("id", int(pb["id"])).execute()

                    supabase.table("supplier_invoices").update({
                        "has_tax": bool(edit_has_tax),
                        "tax_rate": float(eff_edit_rate),
                        "subtotal_amount": round(new_sub_calc, 2),
                        "tax_amount": round(new_tax_calc, 2),
                        "total_amount": round(new_tot_calc, 2),
                        "remaining_amount": round(new_rem_calc, 2),
                        "payment_status": new_pay_status
                    }).eq("id", f_id).execute()

                    log_user_action(
                        user,
                        "تعديل أسعار وضريبة فاتورة شركة",
                        "فواتير الشركات",
                        f"تعديل فاتورة #{f_id} لشركة ({sup_name}) | ضريبة: ({edit_tax_choice} {eff_edit_rate:g}%) | الإجمالي الجديد: {new_tot_calc:,.2f} ج.م",
                        sup_name
                    )
                    st.session_state[edit_flag_key] = False
                    st.success("✅ تم حفظ تعديل سعر الوحدة وحالة الضريبة وتحديث الفاتورة وأسعار التشغيلات في المخزن!")
                    st.rerun()

            if st.button("إغلاق", key=f"finv_view_close_{f_id}", use_container_width=True):
                st.session_state.pop("finv_active_view_id", None)
                st.session_state.pop(f"finv_edit_mode_{f_id}", None)
                st.rerun()

        def _render_pay_invoice_panel(inv_row, sup_name, actor, key_suffix=""):
            f_id = int(inv_row["id"])
            tot_f = float(inv_row.get("total_amount") or 0.0)
            paid_f = float(inv_row.get("paid_amount") or 0.0)
            rem_f = max(0.0, round(float(inv_row.get("remaining_amount") if inv_row.get("remaining_amount") is not None else (tot_f - paid_f)), 2))
            inv_code = inv_row.get("invoice_number") or f"#{f_id}"

            st.markdown(f"**الشركة الموردة:** {sup_name} &nbsp;|&nbsp; **رقم الفاتورة:** `{inv_code}` &nbsp;|&nbsp; **المتبقي:** **{rem_f:,.2f} ج.م**")
            pc1, pc2, pc3 = st.columns(3, gap="small")
            with pc1:
                pay_amt = st.number_input(
                    "المبلغ المراد سداده (ج.م)",
                    min_value=0.0,
                    max_value=rem_f if rem_f > 0 else 0.0,
                    value=rem_f if rem_f > 0 else 0.0,
                    step=100.0,
                    format="%.2f",
                    disabled=(rem_f <= 0),
                    key=f"finv_pay_amt_{f_id}_{key_suffix}"
                )
            with pc2:
                pay_dt = st.date_input("تاريخ السداد", value=date.today(), key=f"finv_pay_dt_{f_id}_{key_suffix}")
            with pc3:
                pay_m = st.selectbox("طريقة السداد", ["كاش", "أونلاين"], key=f"finv_pay_m_{f_id}_{key_suffix}")

            b1, b2 = st.columns(2, gap="small")
            with b1:
                if st.button("💳 تأكيد الدفع", type="primary", use_container_width=True, key=f"finv_pay_ok_{f_id}_{key_suffix}"):
                    if rem_f <= 0:
                        st.info("✅ هذه الفاتورة مسددة بالكامل.")
                    elif pay_amt <= 0:
                        st.error("❌ برجاء إدخال مبلغ سداد أكبر من صفر.")
                    else:
                        new_paid = round(paid_f + float(pay_amt), 2)
                        new_rem = round(max(0.0, tot_f - new_paid), 2)
                        new_st = "paid" if new_rem <= 0 else "partial"
                        status_msg = "تم سداد الفاتورة" if new_st == "paid" else "تم سداد جزئي"

                        upd_payload = {
                            "paid_amount": new_paid,
                            "remaining_amount": new_rem,
                            "payment_status": new_st,
                            "last_payment_date": str(pay_dt)
                        }
                        payer_full_name = str(actor.get("full_name") or actor.get("username") or "-")
                        try:
                            supabase.table("supplier_invoices").update({**upd_payload, "payment_method": pay_m, "paid_by_name": payer_full_name}).eq("id", f_id).execute()
                        except Exception:
                            try:
                                supabase.table("supplier_invoices").update({**upd_payload, "payment_method": pay_m}).eq("id", f_id).execute()
                            except Exception:
                                supabase.table("supplier_invoices").update(upd_payload).eq("id", f_id).execute()
                        st.session_state.inv_payment_methods_cache[str(f_id)] = pay_m
                        st.session_state.inv_payer_name_cache[str(f_id)] = payer_full_name
                        st.session_state.pop("finv_active_pay_id", None)

                        log_user_action(
                            actor,
                            "تسجيل سداد فاتورة شركة",
                            "فواتير الشركات",
                            f"سداد {float(pay_amt):,.2f} ج.م ({pay_m}) على فاتورة #{f_id} لشركة ({sup_name}) | المتبقي: {new_rem:,.2f} ج.م ({status_msg})",
                            sup_name
                        )
                        st.success(f"✅ تم تسجيل السداد ({status_msg}) بنجاح!")
                        st.rerun()
            with b2:
                if st.button("إلغاء", use_container_width=True, key=f"finv_pay_no_{f_id}_{key_suffix}"):
                    st.session_state.pop("finv_active_pay_id", None)
                    st.rerun()

        if hasattr(st, "dialog"):
            @st.dialog("💳 دفع فاتورة شركة")
            def open_finv_pay_dialog(inv_row, sup_name, actor):
                _render_pay_invoice_panel(inv_row, sup_name, actor, key_suffix="dlg")

        if hasattr(st, "dialog"):
            @st.dialog("👁️ أصناف الفاتورة وأسعارها")
            def open_finv_view_dialog(inv_row, sup_name):
                _render_invoice_items_view_panel(inv_row, sup_name)

        # ترتيب تنازلي من الأحدث للأقدم (حسب تاريخ الفاتورة ثم الكود)
        def _inv_sort_key(rec):
            dt_s = str(rec.get("invoice_date") or "")
            return (dt_s, int(rec.get("id") or 0))

        sorted_records = sorted(inv_records, key=_inv_sort_key, reverse=True)

        audit_method_map = {}
        audit_payer_map = {}
        try:
            aud_rows = supabase.table("audit_logs").select("full_name, username, details, created_at").eq("action_type", "تسجيل سداد فاتورة شركة").order("id", desc=True).limit(300).execute().data or []
            for ar in aud_rows:
                det = str(ar.get("details") or "")
                m_id = re.search(r"فاتورة\s*#(\d+)", det)
                m_tp = re.search(r"\((كاش|أونلاين)\)", det)
                if m_id:
                    fid_s = m_id.group(1)
                    if m_tp and fid_s not in audit_method_map:
                        audit_method_map[fid_s] = m_tp.group(1)
                    p_name = str(ar.get("full_name") or ar.get("username") or "").strip()
                    if p_name and fid_s not in audit_payer_map:
                        audit_payer_map[fid_s] = p_name
        except Exception:
            pass

        tab_pay, tab_arch = st.tabs(["💳 الدفع", "🗄️ الأرشيف"])

        # =============================================================
        # شاشة 1: الدفع (الفواتير غير المسددة أو المسددة جزئياً + فلتر الشركة + حالة السداد)
        # =============================================================
        with tab_pay:
            unpaid_records = [
                r for r in sorted_records
                if str(r.get("payment_status") or "unpaid") != "paid"
                and float(r.get("remaining_amount") if r.get("remaining_amount") is not None else (float(r.get("total_amount") or 0) - float(r.get("paid_amount") or 0))) > 0
            ]

            if not unpaid_records:
                st.success("✅ لا توجد فواتير مستحقة للدفع حالياً؛ جميع الفواتير تم ترحيلها إلى الأرشيف.")
            else:
                with st.container(border=True):
                    st.markdown('<span class="finv-box-marker"></span>', unsafe_allow_html=True)
                    pf1, pf2 = st.columns(2, gap="small")
                    with pf1:
                        p_sup_opts = ["الكل"] + sorted(list({sup_map_f.get(int(r["supplier_id"]), "-") for r in unpaid_records}))
                        sel_p_sup = st.selectbox("الشركة الموردة", p_sup_opts, key="finv_pay_sup_flt")
                    with pf2:
                        p_st_opts = ["الكل", "غير مسددة", "تم سداد جزئي"]
                        sel_p_st = st.selectbox("حالة السداد", p_st_opts, key="finv_pay_st_flt")

                filtered_pay_invs = []
                for r in unpaid_records:
                    s_name = sup_map_f.get(int(r["supplier_id"]), "-")
                    st_key = str(r.get("payment_status") or "unpaid")
                    st_lbl = status_ar_map.get(st_key, "غير مسددة")
                    if sel_p_sup != "الكل" and s_name != sel_p_sup:
                        continue
                    if sel_p_st != "الكل" and st_lbl != sel_p_st:
                        continue
                    filtered_pay_invs.append({**r, "_sup_name": s_name, "_st_lbl": st_lbl})

                if not filtered_pay_invs:
                    st.warning("لا توجد فواتير مطابقة للفلاتر المختارة.")
                else:
                    can_view_inv = can_view_invoice_details(user)
                    pay_widths = [0.45, 1.2, 0.85, 0.9, 0.88, 0.85, 0.9, 0.9, 0.78, 0.9, 0.72, 1.25] if can_view_inv else [0.45, 1.25, 0.9, 0.95, 0.92, 0.9, 0.95, 0.95, 0.82, 0.95, 1.3]
                    pay_headers = [
                        "م", "الشركة الموردة", "رقم الفاتورة", "تاريخ الفاتورة",
                        "إجمالي الفاتورة", "المسدد", "المبلغ المتبقي",
                        "حالة السداد", "طريقة السداد", "تاريخ السداد", "عرض", "دفع"
                    ] if can_view_inv else [
                        "م", "الشركة الموردة", "رقم الفاتورة", "تاريخ الفاتورة",
                        "إجمالي الفاتورة", "المسدد", "المبلغ المتبقي",
                        "حالة السداد", "طريقة السداد", "تاريخ السداد", "دفع"
                    ]
                    ph_cols = st.columns(pay_widths)
                    for idx_h, h_t in enumerate(pay_headers):
                        with ph_cols[idx_h]:
                            st.markdown(f"<div class='tbl-hdr-cell'>{h_t}</div>", unsafe_allow_html=True)

                    pay_by_id = {}
                    for serial_idx, fr in enumerate(filtered_pay_invs, start=1):
                        fid = int(fr["id"])
                        pay_by_id[fid] = fr
                        st_lbl = fr["_st_lbl"]
                        rem_v = max(0.0, float(fr.get("remaining_amount") if fr.get("remaining_amount") is not None else (float(fr.get("total_amount") or 0) - float(fr.get("paid_amount") or 0))))
                        bg_c = "#fef9c3" if st_lbl == "تم سداد جزئي" else "#fee2e2"
                        inv_num_raw = str(fr.get("invoice_number") or "").strip()
                        inv_code = inv_num_raw if inv_num_raw and inv_num_raw != "None" else "-"
                        raw_pm = fr.get("payment_method")
                        pm_disp = (
                            str(raw_pm).strip()
                            if (raw_pm is not None and str(raw_pm).strip() and str(raw_pm).strip() != "None")
                            else (st.session_state.inv_payment_methods_cache.get(str(fid)) or audit_method_map.get(str(fid)) or "-")
                        )
                        pay_dt_disp = str(fr.get("last_payment_date") or "-")

                        rc = st.columns(pay_widths)
                        with rc[0]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_c}; font-weight:800;'>{serial_idx}</div>", unsafe_allow_html=True)
                        with rc[1]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_c}; color:#0e4d92; font-weight:800;'>{fr['_sup_name']}</div>", unsafe_allow_html=True)
                        with rc[2]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_c};'>{inv_code}</div>", unsafe_allow_html=True)
                        with rc[3]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_c};' dir='ltr'>{fr.get('invoice_date') or '-'}</div>", unsafe_allow_html=True)
                        with rc[4]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_c};'>{float(fr.get('total_amount') or 0):,.2f} ج.م</div>", unsafe_allow_html=True)
                        with rc[5]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_c}; color:#0d9488; font-weight:800;'>{float(fr.get('paid_amount') or 0):,.2f} ج.م</div>", unsafe_allow_html=True)
                        with rc[6]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_c}; color:#dc2626; font-weight:800;'>{rem_v:,.2f} ج.م</div>", unsafe_allow_html=True)
                        with rc[7]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_c}; font-weight:800;'>{st_lbl}</div>", unsafe_allow_html=True)
                        with rc[8]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_c};'>{pm_disp}</div>", unsafe_allow_html=True)
                        with rc[9]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_c};' dir='ltr'>{pay_dt_disp}</div>", unsafe_allow_html=True)
                        if can_view_inv:
                            with rc[10]:
                                if st.button("👁️ عرض", key=f"finv_open_view_{fid}", use_container_width=True):
                                    st.session_state["finv_active_view_id"] = fid
                                    if hasattr(st, "dialog"):
                                        open_finv_view_dialog(fr, fr["_sup_name"])
                            pay_btn_col = rc[11]
                        else:
                            pay_btn_col = rc[10]
                        with pay_btn_col:
                            if st.button("دفع", key=f"finv_open_pay_{fid}", type="primary", use_container_width=True):
                                st.session_state["finv_active_pay_id"] = fid
                                if hasattr(st, "dialog"):
                                    open_finv_pay_dialog(fr, fr["_sup_name"], user)

                    act_vid = st.session_state.get("finv_active_view_id")
                    if can_view_inv and act_vid and int(act_vid) in pay_by_id and not hasattr(st, "dialog"):
                        target_vr = pay_by_id[int(act_vid)]
                        with st.container(border=True):
                            st.markdown("#### 👁️ أصناف الفاتورة وأسعارها")
                            _render_invoice_items_view_panel(target_vr, target_vr["_sup_name"])

                    act_fid = st.session_state.get("finv_active_pay_id")
                    if act_fid and int(act_fid) in pay_by_id:
                        target_r = pay_by_id[int(act_fid)]
                        with st.container(border=True):
                            st.markdown("#### 💳 نافذة دفع الفاتورة")
                            _render_pay_invoice_panel(target_r, target_r["_sup_name"], user, key_suffix="pnl")

                st.markdown("<br>", unsafe_allow_html=True)
                m_c1, m_c2, m_c3 = st.columns(3)
                m_c1.metric("🧾 إجمالي الفواتير المستحقة", f"{sum(float(x.get('total_amount') or 0) for x in filtered_pay_invs):,.2f} ج.م")
                m_c2.metric("✅ إجمالي المسدد", f"{sum(float(x.get('paid_amount') or 0) for x in filtered_pay_invs):,.2f} ج.م")
                m_c3.metric("⏳ إجمالي المتبقي", f"{sum(max(0.0, float(x.get('remaining_amount') if x.get('remaining_amount') is not None else (float(x.get('total_amount') or 0) - float(x.get('paid_amount') or 0)))) for x in filtered_pay_invs):,.2f} ج.م")

        # =============================================================
        # شاشة 2: الأرشيف (الفواتير المسددة بالكامل + فلتر الشركة الموردة فقط)
        # =============================================================
        with tab_arch:
            archived_records = [
                r for r in sorted_records
                if str(r.get("payment_status") or "unpaid") == "paid"
                or float(r.get("remaining_amount") if r.get("remaining_amount") is not None else (float(r.get("total_amount") or 0) - float(r.get("paid_amount") or 0))) <= 0
            ]

            if not archived_records:
                st.info("ℹ️ لا توجد فواتير مؤرشفة (مسددة بالكامل) حتى الآن.")
            else:
                with st.container(border=True):
                    st.markdown('<span class="finv-box-marker"></span>', unsafe_allow_html=True)
                    a_sup_opts = ["الكل"] + sorted(list({sup_map_f.get(int(r["supplier_id"]), "-") for r in archived_records}))
                    sel_a_sup = st.selectbox("الشركة الموردة", a_sup_opts, key="finv_arch_sup_flt")

                filtered_arch_invs = []
                for r in archived_records:
                    s_name = sup_map_f.get(int(r["supplier_id"]), "-")
                    if sel_a_sup != "الكل" and s_name != sel_a_sup:
                        continue
                    filtered_arch_invs.append({**r, "_sup_name": s_name})

                if not filtered_arch_invs:
                    st.warning("لا توجد فواتير مؤرشفة مطابقة للشركة الموردة المختارة.")
                else:
                    # ترتيب الأرشيف من الأحدث للأقدم حسب تاريخ السداد ثم تاريخ الفاتورة ثم الكود
                    filtered_arch_invs = sorted(
                        filtered_arch_invs,
                        key=lambda x: (str(x.get("last_payment_date") or ""), str(x.get("invoice_date") or ""), int(x.get("id") or 0)),
                        reverse=True
                    )
                    arch_rows = []
                    arch_colors = []
                    for serial_idx, fr in enumerate(filtered_arch_invs, start=1):
                        fid = int(fr["id"])
                        inv_num_raw = str(fr.get("invoice_number") or "").strip()
                        inv_code = inv_num_raw if inv_num_raw and inv_num_raw != "None" else "-"
                        raw_pm = fr.get("payment_method")
                        pm_disp = (
                            str(raw_pm).strip()
                            if (raw_pm is not None and str(raw_pm).strip() and str(raw_pm).strip() != "None")
                            else (st.session_state.inv_payment_methods_cache.get(str(fid)) or audit_method_map.get(str(fid)) or "-")
                        )
                        raw_payer = fr.get("paid_by_name")
                        payer_disp = (
                            str(raw_payer).strip()
                            if (raw_payer is not None and str(raw_payer).strip() and str(raw_payer).strip() != "None")
                            else (st.session_state.inv_payer_name_cache.get(str(fid)) or audit_payer_map.get(str(fid)) or "-")
                        )
                        pay_dt_disp = str(fr.get("last_payment_date") or "-")
                        arch_rows.append([
                            (str(serial_idx), "font-weight:800;"),
                            (fr["_sup_name"], "color:#0e4d92; font-weight:800;"),
                            inv_code,
                            str(fr.get("invoice_date") or "-"),
                            f"{float(fr.get('total_amount') or 0):,.2f} ج.م",
                            (f"{float(fr.get('paid_amount') or 0):,.2f} ج.م", "color:#0d9488; font-weight:800;"),
                            pm_disp,
                            pay_dt_disp,
                            (payer_disp, "color:#0e4d92; font-weight:800;")
                        ])
                        arch_colors.append("#dcfce7")

                    can_view_inv_arch = can_view_invoice_details(user)
                    arch_widths = [0.45, 1.25, 0.85, 0.9, 0.95, 0.9, 0.82, 0.9, 1.05, 0.78] if can_view_inv_arch else [0.45, 1.35, 0.9, 0.95, 1.0, 0.95, 0.88, 0.95, 1.15]
                    arch_headers = ["م", "الشركة الموردة", "رقم الفاتورة", "تاريخ الفاتورة", "إجمالي الفاتورة", "المسدد", "طريقة السداد", "تاريخ السداد", "اسم المسدد", "عرض"] if can_view_inv_arch else ["م", "الشركة الموردة", "رقم الفاتورة", "تاريخ الفاتورة", "إجمالي الفاتورة", "المسدد", "طريقة السداد", "تاريخ السداد", "اسم المسدد"]
                    ah_cols = st.columns(arch_widths)
                    for idx_ah, h_t in enumerate(arch_headers):
                        with ah_cols[idx_ah]:
                            st.markdown(f"<div class='tbl-hdr-cell'>{h_t}</div>", unsafe_allow_html=True)

                    arch_by_id = {}
                    for serial_idx, fr in enumerate(filtered_arch_invs, start=1):
                        fid = int(fr["id"])
                        arch_by_id[fid] = fr
                        inv_num_raw = str(fr.get("invoice_number") or "").strip()
                        inv_code = inv_num_raw if inv_num_raw and inv_num_raw.lower() != "none" else "-"
                        raw_pm = fr.get("payment_method")
                        pm_disp = (
                            str(raw_pm).strip()
                            if (raw_pm is not None and str(raw_pm).strip() and str(raw_pm).strip().lower() != "none")
                            else (st.session_state.inv_payment_methods_cache.get(str(fid)) or audit_method_map.get(str(fid)) or "-")
                        )
                        raw_payer = fr.get("paid_by_name")
                        payer_disp = (
                            str(raw_payer).strip()
                            if (raw_payer is not None and str(raw_payer).strip() and str(raw_payer).strip().lower() != "none")
                            else (st.session_state.inv_payer_name_cache.get(str(fid)) or audit_payer_map.get(str(fid)) or "-")
                        )
                        pay_dt_disp = str(fr.get("last_payment_date") or "-")
                        bg_a = "#dcfce7"
                        arc = st.columns(arch_widths)
                        with arc[0]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_a}; font-weight:800;'>{serial_idx}</div>", unsafe_allow_html=True)
                        with arc[1]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_a}; color:#0e4d92; font-weight:800;'>{fr['_sup_name']}</div>", unsafe_allow_html=True)
                        with arc[2]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_a};'>{inv_code}</div>", unsafe_allow_html=True)
                        with arc[3]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_a};' dir='ltr'>{fr.get('invoice_date') or '-'}</div>", unsafe_allow_html=True)
                        with arc[4]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_a};'>{float(fr.get('total_amount') or 0):,.2f} ج.م</div>", unsafe_allow_html=True)
                        with arc[5]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_a}; color:#0d9488; font-weight:800;'>{float(fr.get('paid_amount') or 0):,.2f} ج.م</div>", unsafe_allow_html=True)
                        with arc[6]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_a};'>{pm_disp}</div>", unsafe_allow_html=True)
                        with arc[7]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_a};' dir='ltr'>{pay_dt_disp}</div>", unsafe_allow_html=True)
                        with arc[8]:
                            st.markdown(f"<div class='tbl-row-cell' style='background:{bg_a}; color:#0e4d92; font-weight:800;'>{payer_disp}</div>", unsafe_allow_html=True)
                        if can_view_inv_arch:
                            with arc[9]:
                                if st.button("👁️ عرض", key=f"finv_arch_view_{fid}", use_container_width=True):
                                    st.session_state["finv_active_view_id"] = fid
                                    if hasattr(st, "dialog"):
                                        open_finv_view_dialog(fr, fr["_sup_name"])

                    act_avid = st.session_state.get("finv_active_view_id")
                    if can_view_inv_arch and act_avid and int(act_avid) in arch_by_id and not hasattr(st, "dialog"):
                        target_avr = arch_by_id[int(act_avid)]
                        with st.container(border=True):
                            st.markdown("#### 👁️ أصناف الفاتورة وأسعارها")
                            _render_invoice_items_view_panel(target_avr, target_avr["_sup_name"])
                    st.metric("✅ إجمالي الفواتير المؤرشفة", f"{sum(float(x.get('total_amount') or 0) for x in filtered_arch_invs):,.2f} ج.م")


# =========================================================================
# 8. المخازن الفرعية (الـ 6 فلاتر في سطر واحد مضغوط + أعمدة الجدول)
# =========================================================================
elif selected_page == "🧪 المخازن الفرعية":
    locs_df = get_df("locations")
    sub_locs = locs_df[locs_df["location_type"] != "main"]

    st.markdown("""
    <style>
    div[data-testid="stVerticalBlock"]:has(> div.element-container .subinv-flt-marker) > div.element-container:has(.subinv-flt-marker) {
        display: none !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .subinv-flt-marker) [data-testid="stWidgetLabel"] {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        width: 100% !important;
        text-align: center !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .subinv-flt-marker) [data-testid="stWidgetLabel"] p,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .subinv-flt-marker) [data-testid="stWidgetLabel"] label,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .subinv-flt-marker) [data-testid="stWidgetLabel"] span {
        text-align: center !important;
        width: 100% !important;
        font-family: 'Cairo', sans-serif !important;
        font-size: 12.5px !important;
        font-weight: 900 !important;
        color: #000000 !important;
        margin-bottom: 4px !important;
        white-space: nowrap !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .subinv-flt-marker) [data-baseweb="select"] > div {
        min-height: 38px !important;
        padding-top: 2px !important;
        padding-bottom: 2px !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .subinv-flt-marker) [data-baseweb="select"] span,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .subinv-flt-marker) [data-baseweb="select"] div {
        font-size: 12px !important;
        font-weight: 800 !important;
        color: #000000 !important;
        text-align: center !important;
        justify-content: center !important;
    }
    </style>
    """, unsafe_allow_html=True)

    with st.container():
        st.markdown('<span class="subinv-flt-marker"></span>', unsafe_allow_html=True)
        is_mgr_sub = not is_branch_scoped_user(user)
        if is_mgr_sub:
            fc1, fc2, fc3, fc4, fc5, fc6 = st.columns(6, gap="small")
            with fc1:
                sub_loc_opts_sorted = sorted(sub_locs["name"].dropna().astype(str).tolist(), key=_alpha_key)
                loc_name = st.selectbox("الوحدة / الفرع", sub_loc_opts_sorted, key="sub_loc_gm")
                sel_loc_id = int(sub_locs[sub_locs["name"] == loc_name].iloc[0]["id"])
        else:
            sel_loc_id = user_loc_id
            loc_name = user_loc_name
            st.markdown(f"<h3 class='section-center-title'>🏥 مخزن: {user_loc_name}</h3>", unsafe_allow_html=True)
            fc2, fc3, fc4, fc5, fc6 = st.columns(5, gap="small")

        with fc2:
            sub_cat_filter = st.selectbox("التصنيف", ["الكل", "محاليل وكواشف", "مستهلكات"], key="sub_cat_gm" if is_mgr_sub else "sub_cat_sup")

        sub_inv = supabase.table("inventory").select(
            "*, batches(*, items(id, name, category, unit_name, sub_unit_name), suppliers(id, name))"
        ).eq("location_id", sel_loc_id).gt("kits_available", 0).execute()
        raw_rows = sub_inv.data or []

        cat_filtered_rows = []
        for r in raw_rows:
            it_cat = "محاليل وكواشف" if r["batches"]["items"]["category"] == "reagent" else "مستهلكات"
            if sub_cat_filter == "الكل" or it_cat == sub_cat_filter:
                cat_filtered_rows.append(r)

        available_item_names = sorted(list({r["batches"]["items"]["name"] for r in cat_filtered_rows}), key=_alpha_key)
        with fc3:
            item_label_title = "اسم المحلول" if sub_cat_filter == "محاليل وكواشف" else ("اسم المستهلك" if sub_cat_filter == "مستهلكات" else "الصنف")
            sel_sub_item = st.selectbox(item_label_title, ["الكل"] + available_item_names, key="sub_item_filter")

        item_filtered_rows = [
            r for r in cat_filtered_rows
            if sel_sub_item == "الكل" or r["batches"]["items"]["name"] == sel_sub_item
        ]

        available_sup_names = sorted(list({r["batches"]["suppliers"]["name"] for r in item_filtered_rows if r.get("batches") and r["batches"].get("suppliers")}), key=_alpha_key)
        with fc4:
            sel_sub_sup = st.selectbox("الشركة الموردة", ["الكل"] + available_sup_names, key="sub_sup_filter")

        sup_filtered_rows = [
            r for r in item_filtered_rows
            if sel_sub_sup == "الكل" or (r.get("batches") and r["batches"].get("suppliers") and r["batches"]["suppliers"]["name"] == sel_sub_sup)
        ]

        available_manuf_names = sorted(list({
            str(r["batches"].get("manufacturer_name") or "").strip()
            for r in sup_filtered_rows
            if r.get("batches") and str(r["batches"].get("manufacturer_name") or "").strip()
        }), key=_alpha_key)
        with fc5:
            sel_sub_manuf = st.selectbox("الشركة المصنعة", ["الكل"] + available_manuf_names, key="sub_manuf_filter")

        manuf_filtered_rows = [
            r for r in sup_filtered_rows
            if sel_sub_manuf == "الكل" or str((r.get("batches") or {}).get("manufacturer_name") or "").strip() == sel_sub_manuf
        ]

        available_dev_codes = sorted(list({
            str(r["batches"].get("device_code") or "").strip()
            for r in manuf_filtered_rows
            if r.get("batches") and str(r["batches"].get("device_code") or "").strip()
        }), key=_alpha_key)
        with fc6:
            sel_sub_dev = st.selectbox("كود الجهاز", ["الكل"] + available_dev_codes, key="sub_dev_filter")

    final_sub_rows = sorted([
        r for r in manuf_filtered_rows
        if sel_sub_dev == "الكل" or str((r.get("batches") or {}).get("device_code") or "").strip() == sel_sub_dev
    ], key=lambda x: (_alpha_key(x["batches"]["items"]["name"]), str(x["batches"]["expiry_date"])))

    if not final_sub_rows:
        st.info("لا توجد أرصدة مطابقة للفلاتر المختارة في هذه الوحدة حالياً.")
    else:
        st.markdown("<br>", unsafe_allow_html=True)

        sub_col_widths = [1.15, 0.85, 1.0, 0.9, 0.8, 0.85, 0.95, 0.9, 0.9, 1.35, 1.0]
        sub_headers = [
            "الصنف",
            "التصنيف",
            "الشركة الموردة",
            "الشركة المصنعة",
            "كود الجهاز",
            "الوحدة الكبرى",
            "الوحدة الصغرى",
            "رقم التشغيلة",
            "الصلاحية",
            "الكمية / نوع السحب",
            "الإجراء"
        ]
        s_hdr_cols = st.columns(sub_col_widths)
        for idx, h_title in enumerate(sub_headers):
            with s_hdr_cols[idx]:
                st.markdown(f"<div class='tbl-hdr-cell'>{h_title}</div>", unsafe_allow_html=True)

        for row in final_sub_rows:
            b = row["batches"]
            it = b["items"]
            sup = b["suppliers"]
            m_name_row = str(b.get("manufacturer_name") or "").strip() or "-"
            d_code_row = str(b.get("device_code") or "").strip() or "-"
            sub_u = "اختبار" if it["sub_unit_name"] == "تست" else it["sub_unit_name"]
            cat_badge = "محاليل وكواشف" if it["category"] == "reagent" else "مستهلكات"
            maj_sub, min_sub, k_int_sub, t_flt_sub = fmt_major_minor_units(row.get('kits_available'), row.get('tests_available'), it['unit_name'], sub_u, b.get('tests_per_kit'))
            tpk_row = float(b.get("tests_per_kit") or 1.0)

            s_row_cols = st.columns(sub_col_widths)
            with s_row_cols[0]:
                st.markdown(f"<div class='tbl-row-cell' style='color:#0e4d92;'>{it['name']}</div>", unsafe_allow_html=True)
            with s_row_cols[1]:
                st.markdown(f"<div class='tbl-row-cell'>{cat_badge}</div>", unsafe_allow_html=True)
            with s_row_cols[2]:
                st.markdown(f"<div class='tbl-row-cell'>{sup['name']}</div>", unsafe_allow_html=True)
            with s_row_cols[3]:
                st.markdown(f"<div class='tbl-row-cell'>{m_name_row}</div>", unsafe_allow_html=True)
            with s_row_cols[4]:
                st.markdown(f"<div class='tbl-row-cell'>{d_code_row}</div>", unsafe_allow_html=True)
            with s_row_cols[5]:
                st.markdown(f"<div class='tbl-row-cell' style='color:#0e4d92; font-weight:800;'>{maj_sub}</div>", unsafe_allow_html=True)
            with s_row_cols[6]:
                st.markdown(f"<div class='tbl-row-cell' style='color:#0d9488; font-weight:800;'>{min_sub}</div>", unsafe_allow_html=True)
            with s_row_cols[7]:
                st.markdown(f"<div class='tbl-row-cell' dir='ltr'>{b['lot_number']}</div>", unsafe_allow_html=True)
            with s_row_cols[8]:
                st.markdown(f"<div class='tbl-row-cell' dir='ltr'>{b['expiry_date']}</div>", unsafe_allow_html=True)

            with s_row_cols[9]:
                if k_int_sub >= 1:
                    pm_c1, pm_c2 = st.columns([1.0, 1.0], gap="small")
                    with pm_c1:
                        pull_mode = st.selectbox(
                            "وحدة السحب",
                            [it['unit_name'], sub_u],
                            label_visibility="collapsed",
                            key=f"pull_mode_{row['id']}"
                        )
                    with pm_c2:
                        if pull_mode == it['unit_name']:
                            pull_qty = st.number_input(
                                f"كمية ({it['unit_name']})",
                                min_value=1,
                                max_value=k_int_sub,
                                value=1,
                                step=1,
                                label_visibility="collapsed",
                                key=f"pull_qty_maj_{row['id']}"
                            )
                        else:
                            safe_t_max = max(1, int(round(t_flt_sub)))
                            pull_qty = st.number_input(
                                f"كمية ({sub_u})",
                                min_value=1,
                                max_value=safe_t_max,
                                value=1,
                                step=1,
                                label_visibility="collapsed",
                                key=f"pull_qty_min_{row['id']}"
                            )
                else:
                    pull_mode = sub_u
                    safe_t_max = max(1, int(round(t_flt_sub)))
                    pull_qty = st.number_input(
                        f"كمية ({sub_u})",
                        min_value=1,
                        max_value=safe_t_max,
                        value=safe_t_max,
                        step=1,
                        label_visibility="collapsed",
                        key=f"pull_qty_min_only_{row['id']}"
                    )

            with s_row_cols[10]:
                if st.button("🧪 سحب للجهاز", key=f"pull_btn_{row['id']}", type="primary"):
                    if pull_mode == it['unit_name']:
                        kits_pulled = float(pull_qty)
                        tests_pulled = kits_pulled * tpk_row
                    else:
                        tests_pulled = float(pull_qty)
                        kits_pulled = (tests_pulled / tpk_row) if tpk_row > 0 else 0.0

                    cost_pulled = tests_pulled * float(b["unit_price_per_test"])
                    new_k_avail = max(0.0, float(row.get("kits_available") or 0.0) - kits_pulled)
                    new_t_avail = max(0.0, float(row.get("tests_available") or 0.0) - tests_pulled)
                    if new_t_avail <= 1e-6:
                        new_k_avail = 0.0
                        new_t_avail = 0.0

                    supabase.table("inventory").update({
                        "kits_available": new_k_avail,
                        "tests_available": new_t_avail
                    }).eq("id", row["id"]).execute()

                    supabase.table("consumption_logs").insert({
                        "location_id": sel_loc_id,
                        "batch_id": b["id"],
                        "item_id": it["id"],
                        "supplier_id": sup["id"],
                        "kits_consumed": float(kits_pulled),
                        "tests_consumed": float(tests_pulled),
                        "cost_incurred": float(cost_pulled),
                        "logged_by": user["id"]
                    }).execute()

                    log_user_action(
                        user,
                        "سحب للجهاز",
                        "المخازن الفرعية",
                        f"سحب {fmt_num_exact(tests_pulled)} {sub_u} ({fmt_num_exact(kits_pulled)} {it['unit_name']}) من صنف ({it['name']}) شركة ({sup['name']}) مصنّع ({m_name_row}) جهاز ({d_code_row}) تشغيلة ({b['lot_number']})",
                        loc_name
                    )
                    st.success(f"تم سحب {fmt_num_exact(tests_pulled)} {sub_u} وخصمها من رصيد الوحدة.")
                    st.rerun()

# =========================================================================
# 9. صرف من المخزن الرئيسي (مستقلة في الشاشة الرئيسية بكامل شكلها وطباعة PDF والصرف)
# =========================================================================
elif selected_page == "📦 صرف من المخزن الرئيسي":
    st.markdown("""
    <style>
    div[data-testid="stVerticalBlock"]:has(> div.element-container .mi-box-marker) > div.element-container:has(.mi-box-marker) {
        display: none !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .mi-box-marker) [data-testid="stWidgetLabel"] {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        width: 100% !important;
        text-align: center !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .mi-box-marker) [data-testid="stWidgetLabel"] p,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .mi-box-marker) [data-testid="stWidgetLabel"] label,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .mi-box-marker) [data-testid="stWidgetLabel"] span {
        text-align: center !important;
        width: 100% !important;
        font-family: 'Cairo', sans-serif !important;
        font-size: 14px !important;
        font-weight: 900 !important;
        color: #000000 !important;
        margin-bottom: 5px !important;
    }
    .mi-main-badge-right {
        display: flex;
        justify-content: flex-start;
        align-items: center;
        width: 100%;
        direction: rtl;
        margin: 0 0 12px 0;
    }
    .mi-main-badge-right span {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: linear-gradient(90deg, #eff6ff 0%, #dbeafe 100%);
        color: #0e4d92;
        border: 1.5px solid #93c5fd;
        border-right: 6px solid #0e4d92;
        border-radius: 12px;
        padding: 7px 18px;
        font-family: 'Cairo', sans-serif !important;
        font-size: 16px !important;
        font-weight: 900 !important;
        box-shadow: 0 3px 8px rgba(14, 77, 146, 0.08);
    }
    </style>
    """, unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<span class="mi-box-marker"></span>', unsafe_allow_html=True)
        render_approved_requests_storekeeper_view(key_prefix="sk_main_app")

# =========================================================================
# 10. أذونات الصرف (تنسيقات محسّنة: عناوين في المنتصف، أزرار متناسقة، محاذاة الحذف)
# =========================================================================
elif selected_page == "🔄 أذونات الصرف":
    if "draft_transfer_items" not in st.session_state:
        st.session_state.draft_transfer_items = []

    st.markdown("""
    <style>
    div[data-testid="stVerticalBlock"]:has(> div.element-container .tr-box-marker) > div.element-container:has(.tr-box-marker) {
        display: none !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .tr-box-marker) [data-testid="stWidgetLabel"] {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        width: 100% !important;
        text-align: center !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .tr-box-marker) [data-testid="stWidgetLabel"] p,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .tr-box-marker) [data-testid="stWidgetLabel"] label,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .tr-box-marker) [data-testid="stWidgetLabel"] span {
        text-align: center !important;
        width: 100% !important;
        font-family: 'Cairo', sans-serif !important;
        font-size: 14px !important;
        font-weight: 900 !important;
        color: #000000 !important;
        margin-bottom: 5px !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .tr-box-marker) .stNumberInput input,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .tr-box-marker) .stTextInput input,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .tr-box-marker) [data-baseweb="select"] span,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .tr-box-marker) [data-baseweb="select"] div {
        font-size: 13px !important;
        font-weight: 800 !important;
        color: #000000 !important;
        text-align: center !important;
        justify-content: center !important;
    }
    .tr-center-badge {
        display: flex;
        justify-content: center;
        align-items: center;
        width: 100%;
        direction: rtl;
        margin: 0 0 14px 0;
    }
    .tr-center-badge span {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: linear-gradient(90deg, #eff6ff 0%, #dbeafe 100%);
        color: #0e4d92;
        border: 1.5px solid #93c5fd;
        border-radius: 12px;
        padding: 7px 24px;
        font-family: 'Cairo', sans-serif !important;
        font-size: 17px !important;
        font-weight: 900 !important;
        box-shadow: 0 3px 8px rgba(14, 77, 146, 0.08);
    }
    .tr-need-pill {
        background: linear-gradient(90deg, #f0f9ff 0%, #e0f2fe 100%);
        border: 1.5px solid #7dd3fc;
        border-radius: 12px;
        padding: 10px 18px;
        text-align: center !important;
        font-family: 'Cairo', sans-serif !important;
        font-size: 16px !important;
        font-weight: 900 !important;
        color: #0e4d92 !important;
        margin: 8px 0 12px 0;
    }
    .tr-alert-box {
        border-radius: 12px;
        padding: 12px 18px;
        text-align: center !important;
        font-family: 'Cairo', sans-serif !important;
        font-size: 16.5px !important;
        font-weight: 900 !important;
        margin: 10px 0 12px 0;
    }
    .tr-alert-warn {
        background: #fef9c3;
        border: 1.5px solid #facc15;
        color: #854d0e;
    }
    .tr-alert-ok {
        background: #dcfce7;
        border: 1.5px solid #4ade80;
        color: #166534;
    }
    </style>
    """, unsafe_allow_html=True)

    locs_df = get_df("locations")
    sub_locs = locs_df[locs_df["location_type"] != "main"]
    items_df = get_df("items")
    suppliers_df = get_df("suppliers")
    rates_df = get_df("location_consumption_rates")
    alloc_df = get_df("item_manufacturer_allocations")

    if sub_locs.empty or items_df.empty:
        st.warning("تأكد من وجود وحدات/فروع وأصناف مسجلة.")
    else:
        with st.container(border=True):
            st.markdown('<span class="tr-box-marker"></span>', unsafe_allow_html=True)
            st.markdown('<div class="tr-center-badge"><span>📝 إذن الصرف</span></div>', unsafe_allow_html=True)

            # السطر الأول: اختر الوحدة أو الفرع الطالب + اختر الصنف المطلوب + المدة المطلوب تغطيتها (بالشهور)
            r1_a, r1_b, r1_c = st.columns(3, gap="small")
            with r1_a:
                allowed_tr_loc_ids = get_allowed_transfer_location_ids(user)
                if allowed_tr_loc_ids is not None:
                    allowed_sub_locs = sub_locs[sub_locs["id"].isin(list(allowed_tr_loc_ids))]
                    tr_loc_opts_sorted = sorted(allowed_sub_locs["name"].dropna().astype(str).tolist(), key=_alpha_key)
                    if not tr_loc_opts_sorted:
                        st.warning(f"⚠️ لا توجد وحدات أو فروع متاحة لصلاحياتك ({user_loc_name}) في أذونات الصرف.")
                        st.stop()
                    if len(tr_loc_opts_sorted) == 1:
                        target_loc_name = tr_loc_opts_sorted[0]
                        target_loc_id = int(sub_locs[sub_locs["name"] == target_loc_name].iloc[0]["id"])
                        st.text_input("اختر الوحدة أو الفرع الطالب", value=target_loc_name, disabled=True)
                    else:
                        loc_choice = st.selectbox("اختر الوحدة أو الفرع الطالب", tr_loc_opts_sorted, key="tr_loc_sel")
                        target_loc_name = loc_choice
                        target_loc_id = int(sub_locs[sub_locs["name"] == loc_choice].iloc[0]["id"])
                else:
                    tr_loc_opts_sorted = sorted(sub_locs["name"].dropna().astype(str).tolist(), key=_alpha_key)
                    loc_choice = st.selectbox("اختر الوحدة أو الفرع الطالب", tr_loc_opts_sorted, key="tr_loc_sel")
                    target_loc_name = loc_choice
                    target_loc_id = int(sub_locs[sub_locs["name"] == loc_choice].iloc[0]["id"])

            with r1_b:
                if not rates_df.empty and "location_id" in rates_df.columns:
                    linked_item_ids = rates_df[rates_df["location_id"] == target_loc_id]["item_id"].tolist()
                    filtered_items_df = items_df[items_df["id"].isin(linked_item_ids)] if linked_item_ids else items_df
                else:
                    filtered_items_df = items_df

                tr_item_opts_sorted = sorted(filtered_items_df["name"].dropna().astype(str).tolist(), key=_alpha_key)
                item_choice = st.selectbox("اختر الصنف المطلوب", tr_item_opts_sorted, key="req_item")
                sel_item = filtered_items_df[filtered_items_df["name"] == item_choice].iloc[0]
                sub_u = "اختبار" if sel_item["sub_unit_name"] == "تست" else sel_item["sub_unit_name"]

            with r1_c:
                months_needed = st.number_input("المدة المطلوب تغطيتها (بالشهور)", min_value=0.5, max_value=12.0, value=1.0, step=0.5, key="tr_months_inp")

            # السطر الثاني: اختر الشركة الموردة + اختر الشركة المصنعة + كود الجهاز (مفلترة حسب ربط الصنف)
            item_allocs = alloc_df[alloc_df["item_id"] == int(sel_item["id"])] if not alloc_df.empty else pd.DataFrame()

            linked_sup_ids = []
            if not item_allocs.empty and "supplier_id" in item_allocs.columns:
                linked_sup_ids = [
                    int(x) for x in item_allocs["supplier_id"].dropna().tolist()
                    if str(x).strip() != ""
                ]

            if linked_sup_ids:
                linked_sups_df = suppliers_df[suppliers_df["id"].isin(linked_sup_ids)]
                sup_options = sorted((linked_sups_df["name"].tolist() if not linked_sups_df.empty else suppliers_df["name"].tolist()), key=_alpha_key)
            else:
                # fallback: لو لم توجد روابط في جدول التخصيص، نعرض الشركات التي لها تشغيلات لنفس الصنف في المخزن الرئيسي فقط
                try:
                    b_sup_res = supabase.table("batches").select("supplier_id").eq("item_id", int(sel_item["id"])).execute().data or []
                    b_sup_ids = sorted(list({int(r["supplier_id"]) for r in b_sup_res if r.get("supplier_id") is not None}))
                    b_sups_df = suppliers_df[suppliers_df["id"].isin(b_sup_ids)] if b_sup_ids else pd.DataFrame()
                    sup_options = sorted((b_sups_df["name"].tolist() if not b_sups_df.empty else suppliers_df["name"].tolist()), key=_alpha_key)
                except Exception:
                    sup_options = sorted(suppliers_df["name"].tolist(), key=_alpha_key)

            r2_a, r2_b, r2_c = st.columns(3, gap="small")
            with r2_a:
                sup_choice = st.selectbox("اختر الشركة الموردة", sup_options, key=f"req_sup_{int(sel_item['id'])}")
                sel_sup = suppliers_df[suppliers_df["name"] == sup_choice].iloc[0]

            sup_allocs = item_allocs
            if not item_allocs.empty and "supplier_id" in item_allocs.columns:
                by_s = item_allocs[item_allocs["supplier_id"] == int(sel_sup["id"])]
                if not by_s.empty:
                    sup_allocs = by_s

            m_suggestions = sorted(list({str(x) for x in sup_allocs["manufacturer_name"].dropna().tolist() if str(x).strip()}), key=_alpha_key) if not sup_allocs.empty else []
            m_options = m_suggestions if m_suggestions else ["-"]

            with r2_b:
                manuf_choice = st.selectbox("اختر الشركة المصنعة", m_options, key=f"req_manuf_sel_{int(sel_item['id'])}_{int(sel_sup['id'])}")
                sel_manuf_clean = "" if manuf_choice == "-" else manuf_choice

            d_sub_allocs = sup_allocs[sup_allocs["manufacturer_name"] == manuf_choice] if (sel_manuf_clean and not sup_allocs.empty) else sup_allocs
            d_suggestions = sorted(list({str(x) for x in d_sub_allocs["device_code"].dropna().tolist() if str(x).strip()}), key=_alpha_key) if not d_sub_allocs.empty else []
            d_options = d_suggestions if d_suggestions else ["-"]

            with r2_c:
                dev_choice = st.selectbox("كود الجهاز", d_options, key=f"req_dev_sel_{int(sel_item['id'])}_{int(sel_sup['id'])}")
                sel_dev_clean = "" if dev_choice == "-" else dev_choice

            rate_res = supabase.table("location_consumption_rates").select("monthly_tests_rate").eq("location_id", target_loc_id).eq("item_id", int(sel_item["id"])).execute()
            unit_monthly_rate = float(rate_res.data[0]["monthly_tests_rate"]) if rate_res.data else 0.0

            avail_batches = supabase.table("inventory").select("*, batches!inner(*)").eq("location_id", 1).eq("batches.item_id", int(sel_item["id"])).eq("batches.supplier_id", int(sel_sup["id"])).gt("tests_available", 0).execute()
            matching_batches = avail_batches.data or []

            if sel_manuf_clean:
                by_m = [x for x in matching_batches if str(x.get("batches", {}).get("manufacturer_name") or "").strip() == sel_manuf_clean]
                if by_m:
                    matching_batches = by_m
            if sel_dev_clean:
                by_d = [x for x in matching_batches if str(x.get("batches", {}).get("device_code") or "").strip() == sel_dev_clean]
                if by_d:
                    matching_batches = by_d

            if matching_batches:
                sorted_batches = sorted(matching_batches, key=lambda x: x["batches"]["expiry_date"])

                # البحث عن نسبة التوزيع (order_percentage) للشركة المصنعة / كود الجهاز / المورد (حسب إعداد الفرع في الإعدادات والصلاحيات)
                branch_pct_map = get_branch_pct_settings()
                branch_uses_pct = branch_pct_map.get(str(target_loc_id), True)
                alloc_pct = 100.0
                alloc_matched = False
                if branch_uses_pct and not item_allocs.empty:
                    cand_allocs = item_allocs.copy()
                    if sel_manuf_clean:
                        by_m_al = cand_allocs[cand_allocs["manufacturer_name"].fillna("").astype(str).str.strip() == sel_manuf_clean]
                        if not by_m_al.empty:
                            cand_allocs = by_m_al
                    if sel_dev_clean:
                        by_d_al = cand_allocs[cand_allocs["device_code"].fillna("").astype(str).str.strip() == sel_dev_clean]
                        if not by_d_al.empty:
                            cand_allocs = by_d_al
                    if "supplier_id" in cand_allocs.columns:
                        by_s_al = cand_allocs[cand_allocs["supplier_id"] == int(sel_sup["id"])]
                        if not by_s_al.empty:
                            cand_allocs = by_s_al
                    if not cand_allocs.empty and "order_percentage" in cand_allocs.columns:
                        p_raw = cand_allocs.iloc[0].get("order_percentage")
                        if p_raw is not None and str(p_raw) != "nan" and float(p_raw) > 0:
                            alloc_pct = float(p_raw)
                            alloc_matched = True

                if unit_monthly_rate > 0:
                    total_monthly_need = int(math.ceil(unit_monthly_rate * float(months_needed) - 1e-9))
                    needed_tests_exact = max(1, int(math.ceil(total_monthly_need * (alloc_pct / 100.0) - 1e-9)))
                else:
                    total_monthly_need = 0
                    needed_tests_exact = 1

                reserved_tests_by_batch = {}
                for d_tr in st.session_state.draft_transfer_items:
                    bid_key = int(d_tr["batch_id"])
                    reserved_tests_by_batch[bid_key] = reserved_tests_by_batch.get(bid_key, 0.0) + float(d_tr["tests_requested"])

                # تطبيق قاعدة طريقة الصرف (قابل للتقسيم / وحدة كاملة فقط) في المقترح فقط دون المساس برصيد المخزن الرئيسي
                raw_tr_dm = sel_item.get("dispensing_mode")
                item_disp_mode = str(raw_tr_dm).strip() if (raw_tr_dm is not None and str(raw_tr_dm).strip() in ["whole_unit", "splittable"]) else "whole_unit"
                is_whole_unit_only = (item_disp_mode == "whole_unit")
                ref_tpk = float(sorted_batches[0]["batches"].get("tests_per_kit") or 1.0)
                needed_kits_raw = (needed_tests_exact / ref_tpk) if ref_tpk > 0 else 0.0
                pct_badge_txt = f" — بنسبة {alloc_pct:g}% من إجمالي {fmt_num_exact(total_monthly_need)} {sub_u}" if (alloc_matched and unit_monthly_rate > 0 and alloc_pct < 100.0) else ""

                if is_whole_unit_only and ref_tpk > 0:
                    suggested_kits_whole = max(1, int(math.ceil(needed_kits_raw - 1e-9)))
                    suggested_tests_whole = int(round(suggested_kits_whole * ref_tpk))
                    eff_rate_share = (unit_monthly_rate * (alloc_pct / 100.0)) if (unit_monthly_rate > 0 and alloc_pct > 0) else unit_monthly_rate
                    cov_months_txt = f"{(suggested_tests_whole / eff_rate_share):.1f} شهر" if eff_rate_share > 0 else "غير محدد"
                    st.markdown(
                        f'<div class="tr-need-pill">📦 المطلوب نظرياً لتغطية {months_needed:g} شهر{pct_badge_txt}: {fmt_num_exact(needed_tests_exact)} {sub_u} ({fmt_num_exact(round(needed_kits_raw, 4))} {sel_item["unit_name"]})</div>',
                        unsafe_allow_html=True
                    )
                    st.markdown(
                        f'<div class="tr-alert-box tr-alert-warn">🔒 هذا الصنف (وحدة كاملة فقط): المقترح للصرف <b>{suggested_kits_whole} {sel_item["unit_name"]}</b> ({fmt_num_exact(suggested_tests_whole)} {sub_u}) — يكفي لمدة تغطية فعلية تقريباً: <b>{cov_months_txt}</b></div>',
                        unsafe_allow_html=True
                    )
                    needed_tests_exact = suggested_tests_whole
                else:
                    st.markdown(
                        f'<div class="tr-need-pill">📦 المطلوب لتغطية {months_needed:g} شهر{pct_badge_txt}: {fmt_num_exact(needed_tests_exact)} {sub_u} ({fmt_num_exact(round(needed_kits_raw, 4))} {sel_item["unit_name"]})</div>',
                        unsafe_allow_html=True
                    )

                remaining_tests_to_fill = needed_tests_exact
                batch_alloc_rows = []
                fefo_tbl_rows = []
                total_auto_tests = 0.0
                total_auto_kits = 0.0

                for b_row in sorted_batches:
                    if remaining_tests_to_fill <= 0:
                        break
                    b_obj = b_row["batches"]
                    bid = int(b_obj["id"])
                    lot_n = str(b_obj["lot_number"])
                    exp_d = str(b_obj["expiry_date"])
                    tpk_b = float(b_obj.get("tests_per_kit") or 1.0)
                    avail_t = max(0.0, float(b_row.get("tests_available") or 0.0) - reserved_tests_by_batch.get(bid, 0.0))
                    if avail_t <= 0:
                        continue

                    take_t = int(round(min(avail_t, remaining_tests_to_fill)))
                    take_k = round(take_t / tpk_b, 4) if tpk_b > 0 else 0.0
                    remaining_tests_to_fill = max(0.0, remaining_tests_to_fill - take_t)
                    total_auto_tests += float(take_t)
                    total_auto_kits += float(take_k)

                    batch_alloc_rows.append({
                        "to_location_id": int(target_loc_id),
                        "to_location_name": str(target_loc_name),
                        "item_id": int(sel_item["id"]),
                        "item_name": str(sel_item["name"]),
                        "unit_name": str(sel_item["unit_name"]),
                        "sub_unit_name": str(sub_u),
                        "supplier_id": int(sel_sup["id"]),
                        "supplier_name": str(sel_sup["name"]),
                        "manufacturer_name": sel_manuf_clean,
                        "device_code": sel_dev_clean,
                        "batch_id": bid,
                        "tests_per_kit": tpk_b,
                        "lot_number": lot_n,
                        "expiry_date": exp_d,
                        "months_requested": float(months_needed),
                        "kits_requested": float(take_k),
                        "tests_requested": float(take_t)
                    })
                    maj_t, min_t, _, _ = fmt_major_minor_units(take_k, take_t, sel_item['unit_name'], sub_u, tpk_b)
                    fefo_tbl_rows.append([
                        (lot_n, "font-weight:800; direction:ltr;"),
                        (exp_d, "font-weight:800; direction:ltr;"),
                        (maj_t, "color:#0e4d92; font-weight:900;"),
                        (min_t, "color:#0284c7; font-weight:900;")
                    ])

                if fefo_tbl_rows:
                    render_styled_table(
                        ["رقم التشغيلة (Lot Number)", "الصلاحية", f"الوحدة الكبرى ({sel_item['unit_name']})", f"الوحدة الصغرى ({sub_u})"],
                        fefo_tbl_rows
                    )

                shortage_tests = max(0.0, round(needed_tests_exact - total_auto_tests, 2))
                if shortage_tests > 0:
                    st.markdown(
                        f'<div class="tr-alert-box tr-alert-warn">⚠️ لم يكتمل المطلوب بعد: المتوفر لتغطية المدة {fmt_num_exact(total_auto_tests)} {sub_u} ({fmt_num_exact(total_auto_kits)} {sel_item["unit_name"]}) ومتبقي {fmt_num_exact(shortage_tests)} {sub_u}.</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        f'<div class="tr-alert-box tr-alert-ok">✅ تم استيفاء كامل المطلوب ({fmt_num_exact(total_auto_tests)} {sub_u} = {fmt_num_exact(total_auto_kits)} {sel_item["unit_name"]}) لتغطية {months_needed:g} شهر.</div>',
                        unsafe_allow_html=True
                    )

                _, add_tr_mid, _ = st.columns([1.8, 1.2, 1.8], gap="small")
                with add_tr_mid:
                    if st.button("➕ إضافة صنف إلى الطلبية", type="primary", key="push_tr_line_btn", use_container_width=True):
                        if total_auto_tests <= 0 or not batch_alloc_rows:
                            st.error("❌ لا توجد كميات متاحة لإضافتها إلى الطلبية.")
                        elif total_auto_tests > needed_tests_exact + 1e-6:
                            st.error(f"❌ لا يمكن إضافة زيادة عن الحاجة ({fmt_num_exact(needed_tests_exact)} {sub_u}).")
                        else:
                            st.session_state.draft_transfer_items.extend(batch_alloc_rows)
                            st.rerun()
            else:
                st.error(f"❌ لا يوجد رصيد متاح في المخزن الرئيسي من ({sel_item['name']}) لشركة ({sel_sup['name']}).")

    # جدول الأصناف المضافة في الطلبية الحالية
    draft_tr_list = st.session_state.draft_transfer_items
    if draft_tr_list:
        with st.container(border=True):
            st.markdown('<span class="tr-box-marker"></span>', unsafe_allow_html=True)
            st.markdown(f'<div class="tr-center-badge"><span>📋 الأصناف المطلوبة — عدد الأصناف: {len(draft_tr_list)}</span></div>', unsafe_allow_html=True)

            tr_tbl_rows = []
            for idx_t, t_row in enumerate(draft_tr_list, start=1):
                maj_t, min_t, _, _ = fmt_major_minor_units(t_row['kits_requested'], t_row['tests_requested'], t_row['unit_name'], t_row['sub_unit_name'], t_row.get('tests_per_kit'))
                tr_tbl_rows.append([
                    str(idx_t),
                    (t_row["to_location_name"], "color:#0e4d92; font-weight:800;"),
                    (t_row["item_name"], "font-weight:800;"),
                    t_row["supplier_name"],
                    t_row["manufacturer_name"] or "-",
                    t_row["device_code"] or "-",
                    (maj_t, "color:#0e4d92; font-weight:800;"),
                    (min_t, "color:#0284c7; font-weight:800;"),
                    t_row["lot_number"],
                    t_row["expiry_date"]
                ])

            render_styled_table(
                ["#", "الوحدة / الفرع", "الصنف", "المورد", "الشركة المصنعة", "كود الجهاز", "الوحدة الكبرى", "الوحدة الصغرى", "التشغيلة", "الصلاحية"],
                tr_tbl_rows
            )

            # محاذاة قائمة الصنف وزر حذف الصنف في نفس الصف تماماً
            rm_c1, rm_c2 = st.columns([4.2, 1.0], gap="small")
            with rm_c1:
                del_t_idx = st.selectbox(
                    "اختر صنفاً لحذفه من الطلبية قبل الإرسال (اختياري):",
                    range(len(draft_tr_list)),
                    format_func=lambda i: f"#{i+1}: {draft_tr_list[i]['item_name']} ({fmt_num_exact(draft_tr_list[i]['kits_requested'])} {draft_tr_list[i]['unit_name']} / {fmt_num_exact(draft_tr_list[i]['tests_requested'])} {draft_tr_list[i]['sub_unit_name']}) — {draft_tr_list[i]['to_location_name']}",
                    label_visibility="collapsed",
                    key="del_draft_tr_sel"
                )
            with rm_c2:
                if st.button("➖ حذف الصنف", key="del_draft_tr_btn", use_container_width=True):
                    st.session_state.draft_transfer_items.pop(del_t_idx)
                    st.rerun()

            st.markdown("<br>", unsafe_allow_html=True)
            _, acc_mid, clr_mid, _ = st.columns([1.6, 1.3, 1.3, 1.6], gap="small")
            with acc_mid:
                if st.button("اعتماد الطلبية", type="primary", key="commit_full_transfer_btn", use_container_width=True):
                    batch_ref_code = datetime.now().strftime("ORD-%Y%m%d-%H%M%S")
                    for t_item in draft_tr_list:
                        def _safe_tr_num(val):
                            fv = float(val)
                            return int(round(fv)) if abs(fv - round(fv)) < 1e-9 else fv

                        supabase.table("transfer_requests").insert({
                            "from_location_id": 1,
                            "to_location_id": int(t_item["to_location_id"]),
                            "item_id": int(t_item["item_id"]),
                            "supplier_id": int(t_item["supplier_id"]),
                            "batch_id": int(t_item["batch_id"]),
                            "months_requested": float(t_item["months_requested"]),
                            "kits_requested": _safe_tr_num(t_item["kits_requested"]),
                            "tests_requested": _safe_tr_num(t_item["tests_requested"]),
                            "status": "pending_gm",
                            "requested_by": user["id"]
                        }).execute()
                        log_user_action(
                            user,
                            "إرسال طلب صرف",
                            "أذونات الصرف",
                            f"[{batch_ref_code}] طلب صرف {t_item['kits_requested']} {t_item['unit_name']} ({t_item['tests_requested']} {t_item['sub_unit_name']}) من صنف ({t_item['item_name']}) مورد ({t_item['supplier_name']}) مصنّع ({t_item['manufacturer_name'] or '-'}) جهاز ({t_item['device_code'] or '-'}) تشغيلة ({t_item['lot_number']})",
                            t_item["to_location_name"]
                        )
                    sent_count = len(draft_tr_list)
                    st.session_state.draft_transfer_items = []
                    st.success(f"🎉 تم اعتماد وإرسال الطلبية بالكامل ({sent_count} بند) إلى شاشة **✍️ الموافقات**!")
                    st.rerun()
            with clr_mid:
                if st.button("تفريغ الكل", key="clear_draft_tr_btn", use_container_width=True):
                    st.session_state.draft_transfer_items = []
                    st.rerun()

# =========================================================================
# 10B. إذن الصرف أوتوميشن (تخطيط تلقائي معتمد على المخزن الرئيسي والفرعي + FEFO + جرد مؤقت + PDF)
# =========================================================================
elif selected_page == "⚡ إذن الصرف أوتوميشن":
    render_page_header("⚡ إذن الصرف أوتوميشن")

    AR_MONTH_NAMES = {
        1: "يناير", 2: "فبراير", 3: "مارس", 4: "أبريل",
        5: "مايو", 6: "يونيو", 7: "يوليو", 8: "أغسطس",
        9: "سبتمبر", 10: "أكتوبر", 11: "نوفمبر", 12: "ديسمبر"
    }
    today_d = date.today()
    next_m = 1 if today_d.month == 12 else (today_d.month + 1)
    next_m_label = AR_MONTH_NAMES.get(next_m, str(next_m))

    locs_df_a = get_df("locations")
    sub_locs_a = locs_df_a[locs_df_a["location_type"] != "main"] if not locs_df_a.empty else pd.DataFrame()
    items_df_a = get_df("items")
    rates_df_a = get_df("location_consumption_rates")
    alloc_df_a = get_df("item_manufacturer_allocations")

    if sub_locs_a.empty or items_df_a.empty:
        st.warning("⚠️ تأكد من وجود وحدات/فروع وأصناف مسجلة.")
        st.stop()

    allowed_tr_ids_a = get_allowed_transfer_location_ids(user)
    if allowed_tr_ids_a is not None:
        avail_sub_locs_a = sub_locs_a[sub_locs_a["id"].isin(list(allowed_tr_ids_a))]
    else:
        avail_sub_locs_a = sub_locs_a

    loc_opts_a = sorted(avail_sub_locs_a["name"].dropna().astype(str).tolist(), key=_alpha_key)
    if not loc_opts_a:
        st.warning(f"⚠️ لا توجد وحدات أو فروع متاحة لصلاحياتك ({user_loc_name}).")
        st.stop()

    st.markdown("""
    <style>
    .auto-3d-loc-row .stButton > button {
        height: 46px !important;
        min-height: 46px !important;
        border-radius: 13px !important;
        border-bottom: 4px solid #0e4d92 !important;
        box-shadow: 0 6px 14px rgba(14, 77, 146, 0.16), inset 0 1px 0 rgba(255,255,255,0.6) !important;
        font-weight: 900 !important;
        font-size: 14px !important;
    }
    </style>
    """, unsafe_allow_html=True)

    sel_loc_key_a = "auto_tr_selected_loc"
    if sel_loc_key_a not in st.session_state or st.session_state[sel_loc_key_a] not in loc_opts_a:
        st.session_state[sel_loc_key_a] = loc_opts_a[0]
    sel_loc_name_a = st.session_state[sel_loc_key_a]
    sel_loc_id_a = int(sub_locs_a[sub_locs_a["name"] == sel_loc_name_a].iloc[0]["id"])

    st.markdown('<div class="auto-3d-loc-row">', unsafe_allow_html=True)
    for chunk_i in range(0, len(loc_opts_a), 5):
        chunk_l = loc_opts_a[chunk_i:chunk_i + 5]
        b_cols = st.columns(len(chunk_l), gap="small")
        for c_obj, l_n in zip(b_cols, chunk_l):
            with c_obj:
                is_act = (l_n == sel_loc_name_a)
                if st.button(
                    f"🏥 {l_n}",
                    key=f"auto_loc_btn_{l_n}",
                    type="primary" if is_act else "secondary",
                    use_container_width=True
                ):
                    st.session_state[sel_loc_key_a] = l_n
                    st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    months_auto = st.slider("📅 اختر عدد شهور الطلبية:", min_value=1, max_value=6, value=1, key="auto_tr_months_slider")

    if "auto_tr_overrides" not in st.session_state:
        st.session_state["auto_tr_overrides"] = {}
    loc_ov_key = str(sel_loc_id_a)
    loc_overrides = st.session_state["auto_tr_overrides"].setdefault(loc_ov_key, {})

    branch_pct_map_a = get_branch_pct_settings()
    branch_uses_pct_a = branch_pct_map_a.get(str(sel_loc_id_a), True)

    # Current sub-location stock grouped by item_id AND per parameter (item_id, manufacturer_name, device_code)
    sub_inv_a = supabase.table("inventory").select("tests_available, batches(item_id, manufacturer_name, device_code)").eq("location_id", sel_loc_id_a).gt("tests_available", 0).execute().data or []
    sub_stock_by_item = {}
    sub_stock_by_param = {}
    for r_s in sub_inv_a:
        b_s = r_s.get("batches") or {}
        if b_s.get("item_id") is not None:
            iid_s = int(b_s["item_id"])
            t_av = float(r_s.get("tests_available") or 0.0)
            m_s = str(b_s.get("manufacturer_name") or "").strip()
            d_s = str(b_s.get("device_code") or "").strip()
            sub_stock_by_item[iid_s] = sub_stock_by_item.get(iid_s, 0.0) + t_av
            pk = (iid_s, m_s, d_s)
            sub_stock_by_param[pk] = sub_stock_by_param.get(pk, 0.0) + t_av

    # Main warehouse stock (location_id = 1) grouped by item_id, sorted FEFO
    main_inv_a = (
        supabase.table("inventory")
        .select("*, batches!inner(*, suppliers(id, name))")
        .eq("location_id", 1)
        .gt("tests_available", 0)
        .execute()
        .data
        or []
    )
    main_batches_by_item = {}
    main_stock_total_by_item = {}
    for r_m in main_inv_a:
        b_m = r_m.get("batches") or {}
        if b_m.get("item_id") is not None:
            iid_m = int(b_m["item_id"])
            main_batches_by_item.setdefault(iid_m, []).append(r_m)
            main_stock_total_by_item[iid_m] = main_stock_total_by_item.get(iid_m, 0.0) + float(r_m.get("tests_available") or 0.0)
    for iid_k in main_batches_by_item:
        main_batches_by_item[iid_k].sort(key=lambda x: str((x.get("batches") or {}).get("expiry_date") or "9999-12-31"))

    # Linked items for this branch
    loc_rates_a = rates_df_a[rates_df_a["location_id"] == sel_loc_id_a] if not rates_df_a.empty else pd.DataFrame()
    rate_by_item_a = {}
    if not loc_rates_a.empty:
        for _, rr in loc_rates_a.iterrows():
            rate_by_item_a[int(rr["item_id"])] = float(rr.get("monthly_tests_rate") or 0.0)

    def _render_auto_update_form(line_item):
        lk = line_item["_line_key"]
        ov_cur = loc_overrides.get(lk, {})
        st.markdown(
            f"**الصنف:** {line_item['item_name']} &nbsp;|&nbsp; **الجهاز/الماركة:** {line_item['device_brand']} &nbsp;|&nbsp; **التشغيلة:** `{line_item['lot_number']}`"
        )
        new_vis = st.checkbox("إظهار في الطلبية", value=bool(ov_cur.get("visible", True)), key=f"auto_ov_vis_{lk}")
        default_pct_val = float(ov_cur.get("pct", line_item.get("_pct_num", 100.0)))
        new_pct = st.number_input(
            "تعديل النسبة % (لهذه الطلبية فقط)",
            min_value=0.0,
            max_value=100.0,
            value=default_pct_val,
            step=5.0,
            key=f"auto_ov_pct_{lk}"
        )
        gc1, gc2 = st.columns(2, gap="small")
        with gc1:
            cnt_major = st.number_input(
                f"جرد المخزن الفرعي — وحدة كبرى ({line_item['unit_name']})",
                min_value=0.0,
                value=float(ov_cur.get("count_major", 0.0)),
                step=0.25,
                format="%.2f",
                key=f"auto_ov_maj_{lk}"
            )
        with gc2:
            cnt_minor = st.number_input(
                f"جرد المخزن الفرعي — وحدة صغرى ({line_item['sub_unit_name']})",
                min_value=0.0,
                value=float(ov_cur.get("count_minor", 0.0)),
                step=1.0,
                format="%.0f",
                key=f"auto_ov_min_{lk}"
            )
        uc1, uc2 = st.columns(2, gap="small")
        with uc1:
            if st.button("💾 حفظ التحديث المؤقت", type="primary", use_container_width=True, key=f"auto_ov_save_{lk}"):
                loc_overrides[lk] = {
                    "visible": bool(new_vis),
                    "pct": float(new_pct),
                    "count_major": float(cnt_major),
                    "count_minor": float(cnt_minor)
                }
                st.session_state.pop("auto_tr_active_edit_key", None)
                st.rerun()
        with uc2:
            if st.button("إلغاء", use_container_width=True, key=f"auto_ov_cancel_{lk}"):
                st.session_state.pop("auto_tr_active_edit_key", None)
                st.rerun()

    if hasattr(st, "dialog"):
        @st.dialog("✏️ تحديث / جرد مؤقت للفرع")
        def open_auto_update_dialog(line_item):
            _render_auto_update_form(line_item)

    auto_lines = []
    for _, it_row in items_df_a.iterrows():
        iid = int(it_row["id"])
        m_rate = rate_by_item_a.get(iid, 0.0)
        if m_rate <= 0:
            continue
        needed_total = m_rate * float(months_auto)
        cur_sub_stock = float(sub_stock_by_item.get(iid, 0.0))
        net_deficit = max(0.0, needed_total - cur_sub_stock)
        if net_deficit <= 0:
            continue

        item_name = str(it_row["name"])
        unit_name = str(it_row.get("unit_name") or "علبة")
        sub_u = "اختبار" if str(it_row.get("sub_unit_name") or "") == "تست" else str(it_row.get("sub_unit_name") or "اختبار")
        raw_dm = str(it_row.get("dispensing_mode") or "whole_unit").strip()
        is_splittable = (raw_dm == "splittable")

        m_batches = main_batches_by_item.get(iid, [])
        if not m_batches:
            continue

        it_allocs = alloc_df_a[alloc_df_a["item_id"] == iid] if not alloc_df_a.empty else pd.DataFrame()
        splits = []
        if branch_uses_pct_a and not it_allocs.empty:
            for _, al_r in it_allocs.iterrows():
                pct_v = float(al_r.get("order_percentage") or 0.0)
                if pct_v <= 0:
                    continue
                m_n = str(al_r.get("manufacturer_name") or "").strip()
                d_c = str(al_r.get("device_code") or "").strip()
                dev_lbl = f"{m_n} / {d_c}" if (m_n and d_c) else (m_n or d_c or "-")
                sup_id_al = int(al_r["supplier_id"]) if pd.notna(al_r.get("supplier_id")) else None
                splits.append({
                    "pct": pct_v,
                    "dev_brand": dev_lbl,
                    "manuf": m_n,
                    "dev_code": d_c,
                    "supplier_id": sup_id_al
                })
        if not splits:
            b0 = (m_batches[0].get("batches") or {})
            m_n0 = str(b0.get("manufacturer_name") or "").strip()
            d_c0 = str(b0.get("device_code") or "").strip()
            dev_lbl0 = f"{m_n0} / {d_c0}" if (m_n0 and d_c0) else (m_n0 or d_c0 or "-")
            splits = [{
                "pct": 100.0,
                "dev_brand": dev_lbl0,
                "manuf": m_n0,
                "dev_code": d_c0,
                "supplier_id": b0.get("supplier_id")
            }]

        for sp_idx, sp in enumerate(splits):
            line_key = f"{iid}_{sp_idx}_{sp['pct']}"
            ov_cur = loc_overrides.get(line_key, {})
            eff_pct = float(ov_cur.get("pct", sp["pct"]))
            share_tests = net_deficit * (eff_pct / 100.0)
            is_vis = bool(ov_cur.get("visible", True))
            cnt_maj = float(ov_cur.get("count_major", 0.0))
            cnt_min = float(ov_cur.get("count_minor", 0.0))

            # Filter FEFO batches matching manufacturer/device if available
            cand_batches = m_batches
            if sp["manuf"]:
                by_m = [x for x in cand_batches if str((x.get("batches") or {}).get("manufacturer_name") or "").strip() == sp["manuf"]]
                if by_m:
                    cand_batches = by_m
            if sp["dev_code"]:
                by_d = [x for x in cand_batches if str((x.get("batches") or {}).get("device_code") or "").strip() == sp["dev_code"]]
                if by_d:
                    cand_batches = by_d

            ref_tpk = float((cand_batches[0].get("batches") or {}).get("tests_per_kit") or 1.0)
            if ref_tpk <= 0:
                ref_tpk = 1.0

            # Deduct temporary branch count from share_tests
            temp_deduct_tests = (cnt_maj * ref_tpk) + cnt_min
            adj_tests = max(0.0, share_tests - temp_deduct_tests)
            if adj_tests <= 0:
                continue

            # FEFO allocation across batches (spawns extra row per batch if needed)
            rem_need = adj_tests
            for b_inv in cand_batches:
                if rem_need <= 0:
                    break
                b_obj = b_inv.get("batches") or {}
                avail_t = float(b_inv.get("tests_available") or 0.0)
                if avail_t <= 0:
                    continue
                tpk_b = float(b_obj.get("tests_per_kit") or ref_tpk or 1.0)
                if tpk_b <= 0:
                    tpk_b = 1.0

                take_t = min(rem_need, avail_t)
                rem_need -= take_t

                has_frac_from_count = (cnt_maj > 0 or cnt_min > 0) and ((take_t % tpk_b) > 1e-6)
                eff_take_t = float(take_t)
                if is_splittable:
                    boxes_whole = int(take_t // tpk_b)
                    rem_units = int(round(take_t - (boxes_whole * tpk_b)))
                    qty_box_lbl = f"{boxes_whole} {unit_name}" if boxes_whole > 0 else "-"
                    qty_unit_lbl = f"{rem_units} {sub_u}" if rem_units > 0 else "-"
                else:
                    if has_frac_from_count:
                        # Non-splittable item with partial remainder from branch count -> show in sub_unit only
                        qty_box_lbl = "-"
                        qty_unit_lbl = f"{int(round(take_t))} {sub_u}"
                    else:
                        boxes_ceil = int(math.ceil(take_t / tpk_b - 1e-9))
                        qty_box_lbl = f"{boxes_ceil} {unit_name}"
                        qty_unit_lbl = "-"
                        eff_take_t = float(boxes_ceil * tpk_b)

                sup_id_eff = sp["supplier_id"] if sp["supplier_id"] is not None else b_obj.get("supplier_id")
                p_manuf_k = str(sp["manuf"] or "").strip()
                p_dev_k = str(sp["dev_code"] or "").strip()
                param_sub_t = float(sub_stock_by_param.get((iid, p_manuf_k, p_dev_k), 0.0))
                if param_sub_t <= 0 and not p_manuf_k and not p_dev_k:
                    param_sub_t = float(cur_sub_stock)
                param_sub_k = (param_sub_t / tpk_b) if tpk_b > 0 else 0.0
                sub_stock_lbl = f"{fmt_num_exact(param_sub_t)} {sub_u} ({fmt_num_exact(round(param_sub_k, 1))} {unit_name})"
                eff_param_rate = (m_rate * (eff_pct / 100.0)) if (m_rate > 0 and eff_pct > 0) else m_rate
                sub_cov_txt = format_coverage_months_only(param_sub_t, eff_param_rate) if eff_param_rate > 0 else "غير محدد"

                auto_lines.append({
                    "_line_key": line_key,
                    "_visible": is_vis,
                    "_pct_num": eff_pct,
                    "item_id": iid,
                    "item_name": item_name,
                    "unit_name": unit_name,
                    "sub_unit_name": sub_u,
                    "device_brand": sp["dev_brand"],
                    "pct_lbl": f"{eff_pct:g}%",
                    "tpk": int(round(tpk_b)),
                    "qty_unit_lbl": qty_unit_lbl,
                    "qty_box_lbl": qty_box_lbl,
                    "sub_stock_lbl": sub_stock_lbl,
                    "sub_cov_txt": sub_cov_txt,
                    "_m_rate": m_rate,
                    "_cur_sub_item_total": float(cur_sub_stock),
                    "lot_number": str(b_obj.get("lot_number") or "-"),
                    "expiry_date": str(b_obj.get("expiry_date") or "-"),
                    "batch_id": int(b_obj["id"]),
                    "supplier_id": int(sup_id_eff) if sup_id_eff is not None else None,
                    "kits_requested": round(eff_take_t / tpk_b, 4),
                    "tests_requested": float(eff_take_t),
                })

    auto_lines.sort(
        key=lambda ln: (
            _alpha_key(ln.get("item_name", "")),
            _alpha_key(ln.get("device_brand", "")),
            _alpha_key(ln.get("lot_number", "")),
        )
    )
    # Check active (unissued) transfer requests for this unit/branch
    active_tr_rows = (
        supabase.table("transfer_requests")
        .select("id, status, kits_requested, tests_requested, months_requested, created_at, items(name, unit_name, sub_unit_name), batches(lot_number, expiry_date, tests_per_kit, manufacturer_name, device_code)")
        .eq("to_location_id", sel_loc_id_a)
        .in_("status", ["pending_gm", "approved_ready_to_issue"])
        .order("id", desc=True)
        .execute()
        .data
        or []
    )

    if active_tr_rows:
        import base64
        statuses_present = {str(r.get("status") or "") for r in active_tr_rows}
        if "approved_ready_to_issue" in statuses_present and "pending_gm" in statuses_present:
            status_msg_ar = "حالياً يوجد أذونات تحت موافقة المدير العام وأذونات لم تُصرف من المخزن الرئيسي بعد."
        elif "approved_ready_to_issue" in statuses_present:
            status_msg_ar = "حالياً لم تُصرف من المخزن الرئيسي (معتمدة وبانتظار الصرف)."
        else:
            status_msg_ar = "حالياً تحت موافقة المدير العام."

        # Build PDF bytes from saved batch if available, otherwise from active_tr_rows
        batches_map = _read_auto_pdf_batches()
        loc_batches = batches_map.get(str(sel_loc_id_a)) or []
        active_req_ids = {int(r["id"]) for r in active_tr_rows if r.get("id") is not None}

        matched_entry = None
        for ent in loc_batches:
            ent_ids = {int(x) for x in (ent.get("request_ids") or [])}
            if ent_ids & active_req_ids:
                matched_entry = ent
                break

        if matched_entry and matched_entry.get("pdf_b64"):
            pdf_bytes_show = base64.b64decode(matched_entry["pdf_b64"])
            pdf_name_show = matched_entry.get("file_name") or f"auto_transfer_{sel_loc_name_a}_{date.today()}.pdf"
        else:
            fb_rows = []
            for r_act in active_tr_rows:
                it_o = r_act.get("items") or {}
                b_o = r_act.get("batches") or {}
                m_n = str(b_o.get("manufacturer_name") or "").strip()
                d_c = str(b_o.get("device_code") or "").strip()
                dev_lbl = f"{m_n} / {d_c}" if (m_n and d_c) else (m_n or d_c or "-")
                u_n = str(it_o.get("unit_name") or "علبة")
                su_n = "اختبار" if str(it_o.get("sub_unit_name") or "") == "تست" else str(it_o.get("sub_unit_name") or "اختبار")
                maj_t, min_t, _, _ = fmt_major_minor_units(
                    r_act.get("kits_requested"), r_act.get("tests_requested"), u_n, su_n, b_o.get("tests_per_kit")
                )
                fb_rows.append({
                    "اسم الصنف": str(it_o.get("name") or "-"),
                    "الجهاز / الماركة": dev_lbl,
                    "الكمية المطلوبة بالعلبة": maj_t,
                    "الكمية المطلوبة بالوحدة": min_t,
                })
            fb_rows.sort(key=lambda x: (_alpha_key(x.get("اسم الصنف", "")), _alpha_key(x.get("الجهاز / الماركة", ""))))
            pdf_bytes_show = generate_auto_transfer_pdf(pd.DataFrame(fb_rows), sel_loc_name_a, next_m_label)
            pdf_name_show = f"auto_transfer_{sel_loc_name_a}_{next_m_label}_{date.today()}.pdf"

        st.markdown("<br>", unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown(
                f"""
                <div style="display:flex; align-items:center; justify-content:center; gap:14px; padding:12px 16px; direction:rtl;">
                    <span style="background:#fef9c3; color:#854d0e; border:1.5px solid #facc15; border-radius:10px; padding:8px 16px; font-weight:900; font-size:15px;">
                        ⏳ {status_msg_ar}
                    </span>
                </div>
                """,
                unsafe_allow_html=True
            )
            _, dl_only_col, _ = st.columns([1.6, 1.3, 1.6], gap="small")
            with dl_only_col:
                st.download_button(
                    "📄 عرض / تحميل PDF الطلبية",
                    data=pdf_bytes_show,
                    file_name=pdf_name_show,
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True,
                    key=f"auto_tr_locked_pdf_{sel_loc_id_a}"
                )
    else:
        months_auto = st.slider("📅 اختر عدد شهور الطلبية:", min_value=1, max_value=6, value=1, key="auto_tr_months_slider")

        if "auto_tr_overrides" not in st.session_state:
            st.session_state["auto_tr_overrides"] = {}
        loc_ov_key = str(sel_loc_id_a)
        loc_overrides = st.session_state["auto_tr_overrides"].setdefault(loc_ov_key, {})

        branch_pct_map_a = get_branch_pct_settings()
        branch_uses_pct_a = branch_pct_map_a.get(str(sel_loc_id_a), True)

        # Current sub-location stock grouped by item_id AND per parameter (item_id, manufacturer_name, device_code)
        sub_inv_a = supabase.table("inventory").select("tests_available, batches(item_id, manufacturer_name, device_code)").eq("location_id", sel_loc_id_a).gt("tests_available", 0).execute().data or []
        sub_stock_by_item = {}
        sub_stock_by_param = {}
        for r_s in sub_inv_a:
            b_s = r_s.get("batches") or {}
            if b_s.get("item_id") is not None:
                iid_s = int(b_s["item_id"])
                t_av = float(r_s.get("tests_available") or 0.0)
                m_s = str(b_s.get("manufacturer_name") or "").strip()
                d_s = str(b_s.get("device_code") or "").strip()
                sub_stock_by_item[iid_s] = sub_stock_by_item.get(iid_s, 0.0) + t_av
                pk = (iid_s, m_s, d_s)
                sub_stock_by_param[pk] = sub_stock_by_param.get(pk, 0.0) + t_av

        # Main warehouse stock (location_id = 1) grouped by item_id, sorted FEFO
        main_inv_a = (
            supabase.table("inventory")
            .select("*, batches!inner(*, suppliers(id, name))")
            .eq("location_id", 1)
            .gt("tests_available", 0)
            .execute()
            .data
            or []
        )
        main_batches_by_item = {}
        main_stock_total_by_item = {}
        for r_m in main_inv_a:
            b_m = r_m.get("batches") or {}
            if b_m.get("item_id") is not None:
                iid_m = int(b_m["item_id"])
                main_batches_by_item.setdefault(iid_m, []).append(r_m)
                main_stock_total_by_item[iid_m] = main_stock_total_by_item.get(iid_m, 0.0) + float(r_m.get("tests_available") or 0.0)
        for iid_k in main_batches_by_item:
            main_batches_by_item[iid_k].sort(key=lambda x: str((x.get("batches") or {}).get("expiry_date") or "9999-12-31"))

        # Linked items for this branch
        loc_rates_a = rates_df_a[rates_df_a["location_id"] == sel_loc_id_a] if not rates_df_a.empty else pd.DataFrame()
        rate_by_item_a = {}
        if not loc_rates_a.empty:
            for _, rr in loc_rates_a.iterrows():
                rate_by_item_a[int(rr["item_id"])] = float(rr.get("monthly_tests_rate") or 0.0)

        def _render_auto_update_form(line_item):
            lk = line_item["_line_key"]
            ov_cur = loc_overrides.get(lk, {})
            st.markdown(
                f"**الصنف:** {line_item['item_name']} &nbsp;|&nbsp; **الجهاز/الماركة:** {line_item['device_brand']} &nbsp;|&nbsp; **التشغيلة:** `{line_item['lot_number']}`"
            )
            new_vis = st.checkbox("إظهار في الطلبية", value=bool(ov_cur.get("visible", True)), key=f"auto_ov_vis_{lk}")
            default_pct_val = float(ov_cur.get("pct", line_item.get("_pct_num", 100.0)))
            new_pct = st.number_input(
                "تعديل النسبة % (لهذه الطلبية فقط)",
                min_value=0.0,
                max_value=100.0,
                value=default_pct_val,
                step=5.0,
                key=f"auto_ov_pct_{lk}"
            )
            gc1, gc2 = st.columns(2, gap="small")
            with gc1:
                cnt_major = st.number_input(
                    f"جرد المخزن الفرعي — وحدة كبرى ({line_item['unit_name']})",
                    min_value=0.0,
                    value=float(ov_cur.get("count_major", 0.0)),
                    step=0.25,
                    format="%.2f",
                    key=f"auto_ov_maj_{lk}"
                )
            with gc2:
                cnt_minor = st.number_input(
                    f"جرد المخزن الفرعي — وحدة صغرى ({line_item['sub_unit_name']})",
                    min_value=0.0,
                    value=float(ov_cur.get("count_minor", 0.0)),
                    step=1.0,
                    format="%.0f",
                    key=f"auto_ov_min_{lk}"
                )
            uc1, uc2 = st.columns(2, gap="small")
            with uc1:
                if st.button("💾 حفظ التحديث المؤقت", type="primary", use_container_width=True, key=f"auto_ov_save_{lk}"):
                    loc_overrides[lk] = {
                        "visible": bool(new_vis),
                        "pct": float(new_pct),
                        "count_major": float(cnt_major),
                        "count_minor": float(cnt_minor)
                    }
                    st.session_state.pop("auto_tr_active_edit_key", None)
                    st.rerun()
            with uc2:
                if st.button("إلغاء", use_container_width=True, key=f"auto_ov_cancel_{lk}"):
                    st.session_state.pop("auto_tr_active_edit_key", None)
                    st.rerun()

        if hasattr(st, "dialog"):
            @st.dialog("✏️ تحديث / جرد مؤقت للفرع")
            def open_auto_update_dialog(line_item):
                _render_auto_update_form(line_item)

        auto_lines = []
        for _, it_row in items_df_a.iterrows():
            iid = int(it_row["id"])
            m_rate = rate_by_item_a.get(iid, 0.0)
            if m_rate <= 0:
                continue
            needed_total = m_rate * float(months_auto)
            cur_sub_stock = float(sub_stock_by_item.get(iid, 0.0))
            net_deficit = max(0.0, needed_total - cur_sub_stock)
            if net_deficit <= 0:
                continue

            item_name = str(it_row["name"])
            unit_name = str(it_row.get("unit_name") or "علبة")
            sub_u = "اختبار" if str(it_row.get("sub_unit_name") or "") == "تست" else str(it_row.get("sub_unit_name") or "اختبار")
            raw_dm = str(it_row.get("dispensing_mode") or "whole_unit").strip()
            is_splittable = (raw_dm == "splittable")

            m_batches = main_batches_by_item.get(iid, [])
            if not m_batches:
                continue

            it_allocs = alloc_df_a[alloc_df_a["item_id"] == iid] if not alloc_df_a.empty else pd.DataFrame()
            splits = []
            if branch_uses_pct_a and not it_allocs.empty:
                for _, al_r in it_allocs.iterrows():
                    pct_v = float(al_r.get("order_percentage") or 0.0)
                    if pct_v <= 0:
                        continue
                    m_n = str(al_r.get("manufacturer_name") or "").strip()
                    d_c = str(al_r.get("device_code") or "").strip()
                    dev_lbl = f"{m_n} / {d_c}" if (m_n and d_c) else (m_n or d_c or "-")
                    sup_id_al = int(al_r["supplier_id"]) if pd.notna(al_r.get("supplier_id")) else None
                    splits.append({
                        "pct": pct_v,
                        "dev_brand": dev_lbl,
                        "manuf": m_n,
                        "dev_code": d_c,
                        "supplier_id": sup_id_al
                    })
            if not splits:
                b0 = (m_batches[0].get("batches") or {})
                m_n0 = str(b0.get("manufacturer_name") or "").strip()
                d_c0 = str(b0.get("device_code") or "").strip()
                dev_lbl0 = f"{m_n0} / {d_c0}" if (m_n0 and d_c0) else (m_n0 or d_c0 or "-")
                splits = [{
                    "pct": 100.0,
                    "dev_brand": dev_lbl0,
                    "manuf": m_n0,
                    "dev_code": d_c0,
                    "supplier_id": b0.get("supplier_id")
                }]

            for sp_idx, sp in enumerate(splits):
                line_key = f"{iid}_{sp_idx}_{sp['pct']}"
                ov_cur = loc_overrides.get(line_key, {})
                eff_pct = float(ov_cur.get("pct", sp["pct"]))
                share_tests = net_deficit * (eff_pct / 100.0)
                is_vis = bool(ov_cur.get("visible", True))
                cnt_maj = float(ov_cur.get("count_major", 0.0))
                cnt_min = float(ov_cur.get("count_minor", 0.0))

                cand_batches = m_batches
                if sp["manuf"]:
                    by_m = [x for x in cand_batches if str((x.get("batches") or {}).get("manufacturer_name") or "").strip() == sp["manuf"]]
                    if by_m:
                        cand_batches = by_m
                if sp["dev_code"]:
                    by_d = [x for x in cand_batches if str((x.get("batches") or {}).get("device_code") or "").strip() == sp["dev_code"]]
                    if by_d:
                        cand_batches = by_d

                ref_tpk = float((cand_batches[0].get("batches") or {}).get("tests_per_kit") or 1.0)
                if ref_tpk <= 0:
                    ref_tpk = 1.0

                temp_deduct_tests = (cnt_maj * ref_tpk) + cnt_min
                adj_tests = max(0.0, share_tests - temp_deduct_tests)
                if adj_tests <= 0:
                    continue

                rem_need = adj_tests
                for b_inv in cand_batches:
                    if rem_need <= 0:
                        break
                    b_obj = b_inv.get("batches") or {}
                    avail_t = float(b_inv.get("tests_available") or 0.0)
                    if avail_t <= 0:
                        continue
                    tpk_b = float(b_obj.get("tests_per_kit") or ref_tpk or 1.0)
                    if tpk_b <= 0:
                        tpk_b = 1.0

                    take_t = min(rem_need, avail_t)
                    rem_need -= take_t

                    has_frac_from_count = (cnt_maj > 0 or cnt_min > 0) and ((take_t % tpk_b) > 1e-6)
                    eff_take_t = float(take_t)
                    if is_splittable:
                        boxes_whole = int(take_t // tpk_b)
                        rem_units = int(round(take_t - (boxes_whole * tpk_b)))
                        qty_box_lbl = f"{boxes_whole} {unit_name}" if boxes_whole > 0 else "-"
                        qty_unit_lbl = f"{rem_units} {sub_u}" if rem_units > 0 else "-"
                    else:
                        if has_frac_from_count:
                            qty_box_lbl = "-"
                            qty_unit_lbl = f"{int(round(take_t))} {sub_u}"
                        else:
                            boxes_ceil = int(math.ceil(take_t / tpk_b - 1e-9))
                            qty_box_lbl = f"{boxes_ceil} {unit_name}"
                            qty_unit_lbl = "-"
                            eff_take_t = float(boxes_ceil * tpk_b)

                    sup_id_eff = sp["supplier_id"] if sp["supplier_id"] is not None else b_obj.get("supplier_id")
                    p_manuf_k = str(sp["manuf"] or "").strip()
                    p_dev_k = str(sp["dev_code"] or "").strip()
                    param_sub_t = float(sub_stock_by_param.get((iid, p_manuf_k, p_dev_k), 0.0))
                    if param_sub_t <= 0 and not p_manuf_k and not p_dev_k:
                        param_sub_t = float(cur_sub_stock)
                    param_sub_k = (param_sub_t / tpk_b) if tpk_b > 0 else 0.0
                    sub_stock_lbl = f"{fmt_num_exact(param_sub_t)} {sub_u} ({fmt_num_exact(round(param_sub_k, 1))} {unit_name})"
                    eff_param_rate = (m_rate * (eff_pct / 100.0)) if (m_rate > 0 and eff_pct > 0) else m_rate
                    sub_cov_txt = format_coverage_months_only(param_sub_t, eff_param_rate) if eff_param_rate > 0 else "غير محدد"

                    auto_lines.append({
                        "_line_key": line_key,
                        "_visible": is_vis,
                        "_pct_num": eff_pct,
                        "item_id": iid,
                        "item_name": item_name,
                        "unit_name": unit_name,
                        "sub_unit_name": sub_u,
                        "device_brand": sp["dev_brand"],
                        "pct_lbl": f"{eff_pct:g}%",
                        "tpk": int(round(tpk_b)),
                        "qty_unit_lbl": qty_unit_lbl,
                        "qty_box_lbl": qty_box_lbl,
                        "sub_stock_lbl": sub_stock_lbl,
                        "sub_cov_txt": sub_cov_txt,
                        "_m_rate": m_rate,
                        "_cur_sub_item_total": float(cur_sub_stock),
                        "lot_number": str(b_obj.get("lot_number") or "-"),
                        "expiry_date": str(b_obj.get("expiry_date") or "-"),
                        "batch_id": int(b_obj["id"]),
                        "supplier_id": int(sup_id_eff) if sup_id_eff is not None else None,
                        "kits_requested": round(eff_take_t / tpk_b, 4),
                        "tests_requested": float(eff_take_t),
                    })

        auto_lines.sort(
            key=lambda ln: (
                _alpha_key(ln.get("item_name", "")),
                _alpha_key(ln.get("device_brand", "")),
                _alpha_key(ln.get("lot_number", "")),
            )
        )
        visible_auto_lines = [ln for ln in auto_lines if ln.get("_visible", True)]

        if not auto_lines:
            st.success(f"✅ رصيد فرع (**{sel_loc_name_a}**) مكتمل ولا يحتاج لأي أصناف إضافية لمدة {months_auto} شهر.")
        else:
            item_req_sum = {}
            for ln_t in visible_auto_lines:
                iid_t = int(ln_t["item_id"])
                item_req_sum[iid_t] = item_req_sum.get(iid_t, 0.0) + float(ln_t.get("tests_requested") or 0.0)

            hdr_w = [0.35, 1.0, 1.08, 0.58, 0.82, 0.85, 0.68, 0.78, 0.78, 1.08, 0.82, 0.92, 0.85, 0.65]
            hdr_titles = [
                "م", "اسم الصنف", "الجهاز / الشركة المصنعة", "النسبة %",
                "الكمية بالوحدة", "الكمية المطلوبة", "سعة العلبة",
                "رقم التشغيلة", "تاريخ الصلاحية",
                "رصيد المخزن الفرعي", "مدة التغطية",
                "الكمية بعد الصرف", "مدة التغطية بعد الصرف",
                "تحديث"
            ]
            hc = st.columns(hdr_w)
            for i_h, h_t in enumerate(hdr_titles):
                with hc[i_h]:
                    st.markdown(f"<div class='tbl-hdr-cell'>{h_t}</div>", unsafe_allow_html=True)

            seen_item_totals = set()
            total_lines_cnt = len(visible_auto_lines)
            for idx_l, ln in enumerate(visible_auto_lines, start=1):
                iid_cur = int(ln["item_id"])
                is_first_of_item = (iid_cur not in seen_item_totals)
                seen_item_totals.add(iid_cur)

                next_same_item = (idx_l < total_lines_cnt and int(visible_auto_lines[idx_l]["item_id"]) == iid_cur)
                if is_first_of_item:
                    tot_after_all = float(ln.get("_cur_sub_item_total") or 0.0) + float(item_req_sum.get(iid_cur, 0.0))
                    tot_after_lbl = f"{fmt_num_exact(tot_after_all)} {ln['sub_unit_name']}"
                    tot_cov_lbl = format_coverage_months_only(tot_after_all, float(ln.get("_m_rate") or 0.0)) if float(ln.get("_m_rate") or 0.0) > 0 else "غير محدد"
                else:
                    tot_after_lbl = "&nbsp;"
                    tot_cov_lbl = "&nbsp;"

                m_b_top = "border-top:none; border-top-left-radius:0; border-top-right-radius:0;" if not is_first_of_item else ""
                m_b_bot = "border-bottom:none; border-bottom-left-radius:0; border-bottom-right-radius:0; margin-bottom:-6px; padding-bottom:16px;" if next_same_item else ""
                merge_cell_style = f"background:#f0fdf4; {m_b_top} {m_b_bot}"

                rc = st.columns(hdr_w)
                with rc[0]:
                    st.markdown(f"<div class='tbl-row-cell' style='font-weight:800;'>{idx_l}</div>", unsafe_allow_html=True)
                with rc[1]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0e4d92; font-weight:800;'>{ln['item_name']}</div>", unsafe_allow_html=True)
                with rc[2]:
                    st.markdown(f"<div class='tbl-row-cell'>{ln['device_brand']}</div>", unsafe_allow_html=True)
                with rc[3]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0284c7; font-weight:800;'>{ln['pct_lbl']}</div>", unsafe_allow_html=True)
                with rc[4]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0d9488; font-weight:800;'>{ln['qty_unit_lbl']}</div>", unsafe_allow_html=True)
                with rc[5]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0e4d92; font-weight:900;'>{ln['qty_box_lbl']}</div>", unsafe_allow_html=True)
                with rc[6]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#475569; font-weight:800;'>{ln['tpk']} {ln['sub_unit_name']}</div>", unsafe_allow_html=True)
                with rc[7]:
                    st.markdown(f"<div class='tbl-row-cell' dir='ltr'>{ln['lot_number']}</div>", unsafe_allow_html=True)
                with rc[8]:
                    st.markdown(f"<div class='tbl-row-cell' dir='ltr'>{ln['expiry_date']}</div>", unsafe_allow_html=True)
                with rc[9]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0f172a; font-weight:800;'>{ln['sub_stock_lbl']}</div>", unsafe_allow_html=True)
                with rc[10]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0369a1; font-weight:800;'>{ln['sub_cov_txt']}</div>", unsafe_allow_html=True)
                with rc[11]:
                    st.markdown(f"<div class='tbl-row-cell' style='{merge_cell_style} color:#166534; font-weight:900;'>{tot_after_lbl}</div>", unsafe_allow_html=True)
                with rc[12]:
                    st.markdown(f"<div class='tbl-row-cell' style='{merge_cell_style} color:#16a34a; font-weight:900;'>{tot_cov_lbl}</div>", unsafe_allow_html=True)
                with rc[13]:
                    if st.button("تحديث", key=f"auto_upd_btn_{idx_l}_{ln['_line_key']}", use_container_width=True):
                        st.session_state["auto_tr_active_edit_key"] = ln["_line_key"]
                        if hasattr(st, "dialog"):
                            open_auto_update_dialog(ln)

            if not hasattr(st, "dialog") and st.session_state.get("auto_tr_active_edit_key"):
                t_k = st.session_state["auto_tr_active_edit_key"]
                t_obj = next((x for x in auto_lines if x["_line_key"] == t_k), None)
                if t_obj:
                    with st.container(border=True):
                        _render_auto_update_form(t_obj)

            hidden_cnt_a = len(auto_lines) - len(visible_auto_lines)
            if hidden_cnt_a > 0:
                st.caption(f"ℹ️ يوجد **{hidden_cnt_a}** بند مخفي مؤقتاً في هذا الفرع.")

            st.markdown("<br>", unsafe_allow_html=True)
            act_c1, act_c2, act_c3 = st.columns([1.6, 1.2, 1.6], gap="small")
        confirm_key_a = f"auto_tr_confirm_send_{sel_loc_id_a}"
        with act_c2:
            if st.button("🚀 إرسال الطلبية للموافقة", type="primary", use_container_width=True, key="auto_send_approve_btn"):
                if not visible_auto_lines:
                    st.error("❌ لا توجد بنود ظاهرة لإرسالها.")
                else:
                    st.session_state[confirm_key_a] = True
                    st.rerun()

        if st.session_state.get(confirm_key_a):
            with st.container(border=True):
                st.warning(f"⚠️ هل أنت متأكد من إرسال الطلبية ({len(visible_auto_lines)} صنف) لفرع **{sel_loc_name_a}** للاعتماد؟")
                c_yes, c_no = st.columns(2, gap="small")
                with c_yes:
                    if st.button("✅ نعم، إرسال الطلبية", type="primary", use_container_width=True, key=f"auto_confirm_yes_{sel_loc_id_a}"):
                        batch_ref_a = datetime.now().strftime("AUTO-%Y%m%d-%H%M%S")
                        pdf_rows = []
                        total_cnt_a = len(visible_auto_lines)
                        prog_bar = st.progress(0, text=f"جاري إرسال الأصناف... 0 / {total_cnt_a}")
                        prog_txt = st.empty()

                        for idx_send, ln in enumerate(visible_auto_lines, start=1):
                            def _safe_num_a(v):
                                fv = float(v)
                                return int(round(fv)) if abs(fv - round(fv)) < 1e-9 else fv

                            supabase.table("transfer_requests").insert({
                                "from_location_id": 1,
                                "to_location_id": sel_loc_id_a,
                                "item_id": int(ln["item_id"]),
                                "supplier_id": ln["supplier_id"],
                                "batch_id": int(ln["batch_id"]),
                                "months_requested": float(months_auto),
                                "kits_requested": _safe_num_a(ln["kits_requested"]),
                                "tests_requested": _safe_num_a(ln["tests_requested"]),
                                "status": "pending_gm",
                                "requested_by": user["id"]
                            }).execute()

                            log_user_action(
                                user,
                                "إرسال طلب صرف أوتوميشن",
                                "إذن الصرف أوتوميشن",
                                f"[{batch_ref_a}] طلب صرف {ln['kits_requested']} {ln['unit_name']} ({ln['tests_requested']} {ln['sub_unit_name']}) من صنف ({ln['item_name']}) تشغيلة ({ln['lot_number']})",
                                sel_loc_name_a
                            )
                            pdf_rows.append({
                                "اسم الصنف": ln["item_name"],
                                "الجهاز / الماركة": ln["device_brand"],
                                "الكمية المطلوبة بالعلبة": ln["qty_box_lbl"],
                                "الكمية المطلوبة بالوحدة": ln["qty_unit_lbl"],
                            })
                            prog_bar.progress(idx_send / max(total_cnt_a, 1), text=f"جاري إرسال الأصناف... {idx_send} / {total_cnt_a}")
                            prog_txt.info(f"📤 تم إرسال الصنف رقم {idx_send} من {total_cnt_a}: **{ln['item_name']}**")

                        pdf_rows.sort(
                            key=lambda r: (
                                _alpha_key(r.get("اسم الصنف", "")),
                                _alpha_key(r.get("الجهاز / الماركة", "")),
                            )
                        )
                        pdf_bytes_a = generate_auto_transfer_pdf(pd.DataFrame(pdf_rows), sel_loc_name_a, next_m_label)
                        st.session_state["auto_tr_last_pdf"] = pdf_bytes_a
                        st.session_state["auto_tr_last_pdf_name"] = f"auto_transfer_{sel_loc_name_a}_{next_m_label}_{date.today()}.pdf"
                        st.session_state["auto_tr_sent_msg"] = f"تم إرسال الطلبية للموافقة ({total_cnt_a} صنف)."
                        st.session_state.pop(confirm_key_a, None)
                        st.rerun()
                with c_no:
                    if st.button("❌ لا، إلغاء", use_container_width=True, key=f"auto_confirm_no_{sel_loc_id_a}"):
                        st.session_state.pop(confirm_key_a, None)
                        st.rerun()

        if st.session_state.get("auto_tr_last_pdf"):
            if st.session_state.get("auto_tr_sent_msg"):
                st.success(f"✅ {st.session_state['auto_tr_sent_msg']}")
            _, dl_mid, rst_mid, _ = st.columns([1.3, 1.4, 1.1, 1.3], gap="small")
            with dl_mid:
                st.download_button(
                    "📄 تحميل PDF",
                    data=st.session_state["auto_tr_last_pdf"],
                    file_name=st.session_state.get("auto_tr_last_pdf_name") or f"auto_transfer_{date.today()}.pdf",
                    mime="application/pdf",
                    type="secondary",
                    use_container_width=True,
                    key="auto_tr_dl_pdf_btn"
                )
            with rst_mid:
                if st.button("🔄 receipt all", use_container_width=True, key="auto_tr_receipt_all_btn"):
                    st.session_state.pop("auto_tr_last_pdf", None)
                    st.session_state.pop("auto_tr_last_pdf_name", None)
                    st.session_state.pop("auto_tr_sent_msg", None)
                    st.session_state["auto_tr_overrides"] = {}
                    st.session_state.pop("auto_tr_active_edit_key", None)
                    st.rerun()

# =========================================================================
# 11. الموافقات (عرض الأصناف المطلوبة بوضوح وإمكانية الموافقة عليها)
# =========================================================================
elif selected_page == "✍️ الموافقات":
    render_page_header("✍️ الموافقات")
    
    pending_res = supabase.table("transfer_requests").select(
        "*, locations!transfer_requests_to_location_id_fkey(name), items(id, name, variant, unit_name, sub_unit_name), suppliers(name), batches(lot_number, expiry_date, tests_per_kit, manufacturer_name, device_code)"
    ).eq("status", "pending_gm").execute()
    all_pending = pending_res.data or []
    
    if not all_pending:
        st.info("✅ لا توجد أذونات صرف معلقة بانتظار الموافقة حالياً.")
    else:
        rates_df = get_df("location_consumption_rates")
        all_sub_inv = supabase.table("inventory").select("location_id, kits_available, tests_available, batches(item_id)").neq("location_id", 1).execute().data or []

        rates_lookup = {}
        if not rates_df.empty:
            for _, rr in rates_df.iterrows():
                rates_lookup[(int(rr["location_id"]), int(rr["item_id"]))] = float(rr["monthly_tests_rate"] or 0)

        sub_stock_lookup = {}
        for inv_r in all_sub_inv:
            if inv_r.get("batches"):
                key = (int(inv_r["location_id"]), int(inv_r["batches"]["item_id"]))
                if key not in sub_stock_lookup:
                    sub_stock_lookup[key] = {"kits": 0.0, "tests": 0.0}
                sub_stock_lookup[key]["kits"] += float(inv_r["kits_available"] or 0)
                sub_stock_lookup[key]["tests"] += float(inv_r["tests_available"] or 0)

        # تقييد الوحدات الظاهرة حسب صلاحية المستخدم (المشرف/الموظف يرى فرعه أو وحدته فقط)
        all_pending_loc_names = sorted(
            list({r["locations"]["name"] for r in all_pending if r.get("locations") and r["locations"].get("name")}),
            key=_alpha_key
        )
        is_restricted_app = is_branch_scoped_user(user)
        if is_restricted_app:
            pending_locs = [ln for ln in all_pending_loc_names if ln == user_loc_name]
            if not pending_locs:
                st.info(f"✅ لا توجد أذونات صرف معلقة خاصة بـ ({user_loc_name}) حالياً.")
                st.stop()
        else:
            pending_locs = all_pending_loc_names

        if not pending_locs:
            st.info("✅ لا توجد أذونات صرف معلقة بانتظار الموافقة حالياً.")
            st.stop()

        sel_app_loc_key = "gm_app_selected_loc_btn"
        if sel_app_loc_key not in st.session_state or st.session_state[sel_app_loc_key] not in pending_locs:
            st.session_state[sel_app_loc_key] = pending_locs[0]
        sel_app_loc = st.session_state[sel_app_loc_key]

        # أزرار صغيرة للوحدات مع عدد الأصناف المعلقة داخل كل وحدة (بدون زر "الكل")
        st.markdown("""
        <style>
        .gm-loc-btn-row .stButton > button {
            height: 30px !important;
            min-height: 30px !important;
            max-height: 30px !important;
            padding: 2px 8px !important;
            font-size: 12px !important;
            font-weight: 800 !important;
            border-radius: 8px !important;
        }
        </style>
        """, unsafe_allow_html=True)

        pending_loc_counts = {}
        for r in all_pending:
            if r.get("locations") and r["locations"].get("name"):
                ln = r["locations"]["name"]
                pending_loc_counts[ln] = pending_loc_counts.get(ln, 0) + 1

        st.markdown("<div class='gm-loc-btn-row'>", unsafe_allow_html=True)
        btn_per_row_gm = 8
        for i in range(0, len(pending_locs), btn_per_row_gm):
            row_opts = pending_locs[i:i + btn_per_row_gm]
            b_cols = st.columns(max(len(row_opts), 1), gap="small")
            for col_obj, opt_name in zip(b_cols, row_opts):
                with col_obj:
                    is_active = (sel_app_loc == opt_name)
                    cnt = pending_loc_counts.get(opt_name, 0)
                    if st.button(
                        f"{opt_name} ({cnt})",
                        key=f"gm_app_loc_btn_{opt_name}",
                        type="primary" if is_active else "secondary",
                        use_container_width=True
                    ):
                        st.session_state[sel_app_loc_key] = opt_name
                        st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        loc_filtered_pending = [
            r for r in all_pending
            if r.get("locations") and r["locations"]["name"] == sel_app_loc
        ]
        pending_items = ["الكل"] + sorted(
            list({r["items"]["name"] for r in loc_filtered_pending if r.get("items") and r["items"].get("name")}),
            key=_alpha_key
        )
        sel_app_item = st.selectbox("🧪 تصفية حسب الصنف المطلوب:", pending_items, key="app_filter_item")

        filtered_pending = [
            r for r in loc_filtered_pending
            if sel_app_item == "الكل" or (r.get("items") and r["items"]["name"] == sel_app_item)
        ]
        # ترتيب الشاشة أبجدياً حسب اسم الصنف
        filtered_pending = sorted(
            filtered_pending,
            key=lambda r: _alpha_key((r.get("items") or {}).get("name", ""))
        )

        if not filtered_pending:
            st.warning("لا توجد طلبات مطابقة للفلاتر المختارة.")
        else:
            st.markdown("<br>", unsafe_allow_html=True)

            col_widths = [1.3, 1.2, 1.1, 0.9, 0.85, 0.95, 1.0, 1.2, 0.95, 0.95, 1.2]
            headers = [
                "الصنف المطلوب",
                "الجهة الطالبة",
                "المصنّع / الجهاز",
                "الشركة",
                "الوحدة الكبرى",
                "الوحدة الصغرى",
                "تكفي لمدة",
                "الرصيد الحالي",
                "رقم التشغيلة",
                "الصلاحية",
                "موافقة / رفض"
            ]
            hdr_cols = st.columns(col_widths)
            for idx, h_title in enumerate(headers):
                with hdr_cols[idx]:
                    st.markdown(f"<div class='tbl-hdr-cell'>{h_title}</div>", unsafe_allow_html=True)

            for req in filtered_pending:
                to_loc_id = int(req["to_location_id"])
                it_id = int(req["item_id"])
                sub_u = "اختبار" if req["items"].get("sub_unit_name") == "تست" else (req["items"].get("sub_unit_name") or "اختبار")
                
                unit_rate = rates_lookup.get((to_loc_id, it_id), 0.0)
                req_tests = float(req["tests_requested"] or 0)
                req_coverage_txt = format_coverage_duration(req_tests, unit_rate)
                
                cur_sub_stock = sub_stock_lookup.get((to_loc_id, it_id), {"kits": 0.0, "tests": 0.0})
                cur_kits = int(cur_sub_stock["kits"])
                cur_tests = int(cur_sub_stock["tests"])
                if cur_tests > 0:
                    cur_cov_txt = format_coverage_duration(cur_tests, unit_rate)
                    cur_stock_txt = f"{cur_kits} {req['items']['unit_name']} ({cur_tests} {sub_u}) — يكفي {cur_cov_txt}"
                else:
                    cur_stock_txt = "صفر"

                maj_req, min_req, _, _ = fmt_major_minor_units(req['kits_requested'], req_tests, req['items']['unit_name'], sub_u, (req.get("batches") or {}).get("tests_per_kit"))
                b_m = (req.get("batches") or {}).get("manufacturer_name") or "-"
                b_d = (req.get("batches") or {}).get("device_code") or "-"
                md_txt = f"{b_m} ({b_d})" if (b_m != "-" or b_d != "-") else "-"

                row_cols = st.columns(col_widths)
                with row_cols[0]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0e4d92; font-weight:900;'>{req['items']['name']}</div>", unsafe_allow_html=True)
                with row_cols[1]:
                    st.markdown(f"<div class='tbl-row-cell'>{req['locations']['name']}</div>", unsafe_allow_html=True)
                with row_cols[2]:
                    st.markdown(f"<div class='tbl-row-cell'>{md_txt}</div>", unsafe_allow_html=True)
                with row_cols[3]:
                    st.markdown(f"<div class='tbl-row-cell'>{req['suppliers']['name']}</div>", unsafe_allow_html=True)
                with row_cols[4]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0e4d92; font-weight:800;'>{maj_req}</div>", unsafe_allow_html=True)
                with row_cols[5]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0284c7; font-weight:800;'>{min_req}</div>", unsafe_allow_html=True)
                with row_cols[6]:
                    st.markdown(f"<div class='tbl-row-cell' style='color:#0d9488;'>{req_coverage_txt}</div>", unsafe_allow_html=True)
                with row_cols[7]:
                    st.markdown(f"<div class='tbl-row-cell'>{cur_stock_txt}</div>", unsafe_allow_html=True)
                with row_cols[8]:
                    st.markdown(f"<div class='tbl-row-cell' dir='ltr'>{req['batches']['lot_number']}</div>", unsafe_allow_html=True)
                with row_cols[9]:
                    st.markdown(f"<div class='tbl-row-cell' dir='ltr'>{req['batches']['expiry_date']}</div>", unsafe_allow_html=True)
                
                with row_cols[10]:
                    btn_a, btn_r = st.columns(2)
                    with btn_a:
                        if st.button("✅", key=f"app_{req['id']}", type="primary", help="موافقة واعتماد"):
                            supabase.table("transfer_requests").update({
                                "status": "approved_ready_to_issue",
                                "approved_by": user["id"],
                                "approved_at": datetime.now().isoformat()
                            }).eq("id", req["id"]).execute()
                            log_user_action(
                                user,
                                "موافقة على إذن صرف",
                                "الموافقات",
                                f"اعتماد طلب #{req['id']} لصنف ({req['items']['name']}) كمية ({req['kits_requested']} {req['items']['unit_name']})",
                                req["locations"]["name"]
                            )
                            st.rerun()
                    with btn_r:
                        if st.button("❌", key=f"rej_{req['id']}", help="رفض الطلب"):
                            supabase.table("transfer_requests").update({"status": "rejected"}).eq("id", req["id"]).execute()
                            log_user_action(
                                user,
                                "رفض إذن صرف",
                                "الموافقات",
                                f"رفض طلب #{req['id']} لصنف ({req['items']['name']}) كمية ({req['kits_requested']} {req['items']['unit_name']})",
                                req["locations"]["name"]
                            )
                            st.rerun()

            st.markdown("<br>", unsafe_allow_html=True)
            app_all_c1, app_all_c2 = st.columns(2, gap="small")
            with app_all_c1:
                if st.button(f"✅ موافقة واعتماد الكل ({len(filtered_pending)} صنف)", type="primary", key="approve_all_filtered_btn", use_container_width=True):
                    ids_to_approve = [r["id"] for r in filtered_pending]
                    supabase.table("transfer_requests").update({
                        "status": "approved_ready_to_issue",
                        "approved_by": user["id"],
                        "approved_at": datetime.now().isoformat()
                    }).in_("id", ids_to_approve).execute()
                    log_user_action(
                        user,
                        "موافقة جماعية",
                        "الموافقات",
                        f"اعتماد جماعي لعدد {len(ids_to_approve)} صنف صرف",
                        sel_app_loc
                    )
                    st.success(f"🎉 تم اعتماد والموافقة على {len(ids_to_approve)} صنف دفعة واحدة!")
                    st.rerun()
            with app_all_c2:
                if st.button(f"❌ رفض الكل ({len(filtered_pending)} صنف)", key="reject_all_filtered_btn", use_container_width=True):
                    ids_to_reject = [r["id"] for r in filtered_pending]
                    supabase.table("transfer_requests").update({"status": "rejected"}).in_("id", ids_to_reject).execute()
                    log_user_action(
                        user,
                        "رفض جماعي",
                        "الموافقات",
                        f"رفض جماعي لعدد {len(ids_to_reject)} صنف صرف",
                        sel_app_loc
                    )
                    st.warning(f"↩️ تم رفض {len(ids_to_reject)} صنف دفعة واحدة!")
                    st.rerun()

# =========================================================================
# 12. التقارير
# =========================================================================
elif selected_page == "📈 التقارير":
    render_page_header("📈 التقارير")
    
    rep_t1, rep_t2, rep_t3, rep_t4, rep_t5 = st.tabs([
        "💰 التقرير الكمي والمالي (حسب الصنف)",
        "📊 تقرير الاستهلاك الكمي والمالي (بالصنف والشركة)",
        "💲 مقارنة وتطور أسعار الشركات الموردة",
        "📉 تقرير الهدر والفاقد",
        "🕵️ سجل حركات المستخدمين (Audit Log)"
    ])

    with rep_t1:
        st.markdown("<h3 class='section-center-title'>💰 التقرير الكمي والمالي (إجمالي الكمية والتكلفة ومتوسط سعر الاختبار لكل صنف)</h3>", unsafe_allow_html=True)
        fc_d1, fc_d2, fc_d3 = st.columns(3)
        start_fin = fc_d1.date_input("من تاريخ", value=date.today().replace(day=1), key="fin_from_d")
        end_fin = fc_d2.date_input("إلى تاريخ", value=date.today(), key="fin_to_d")

        fin_logs = supabase.table("consumption_logs").select("*, items(id, name, sub_unit_name)").gte("consumed_at", str(start_fin)).lte("consumed_at", str(end_fin) + "T23:59:59").execute().data or []
        all_fin_items = ["الكل"] + sorted(list({l["items"]["name"] for l in fin_logs if l.get("items")}))
        with fc_d3:
            sel_fin_test = st.selectbox("🧪 فلترة بناءً على التيست / الصنف:", all_fin_items, key="fin_test_filter")

        if fin_logs:
            df_fin_raw = pd.DataFrame([{
                "الصنف": l["items"]["name"],
                "الكمية": float(l["tests_consumed"] or 0),
                "التكلفة": float(l["cost_incurred"] or 0)
            } for l in fin_logs if l.get("items")])

            if sel_fin_test != "الكل":
                df_fin_raw = df_fin_raw[df_fin_raw["الصنف"] == sel_fin_test]

            if not df_fin_raw.empty:
                fin_grp = df_fin_raw.groupby("الصنف", as_index=False).agg(
                    إجمالي_الكمية=("الكمية", "sum"),
                    إجمالي_التكلفة_جنيه=("التكلفة", "sum")
                )
                fin_grp["متوسط_سعر_الاختبار"] = fin_grp.apply(
                    lambda x: round(x["إجمالي_التكلفة_جنيه"] / x["إجمالي_الكمية"], 2) if x["إجمالي_الكمية"] > 0 else 0.0,
                    axis=1
                )

                fin_tbl_rows = []
                for _, fr in fin_grp.iterrows():
                    fin_tbl_rows.append([
                        (fr["الصنف"], "color:#0e4d92; font-weight:800;"),
                        (f"{fr['إجمالي_الكمية']:,.0f}", "color:#0284c7; font-weight:800;"),
                        (f"{fr['إجمالي_التكلفة_جنيه']:,.2f} ج.م", "color:#0d9488; font-weight:800;"),
                        (f"{fr['متوسط_سعر_الاختبار']:,.2f} ج.م", "font-weight:800;")
                    ])
                render_styled_table(
                    ["الصنف / التيست", "إجمالي الكمية", "إجمالي التكلفة", "متوسط سعر الاختبار"],
                    fin_tbl_rows
                )

                df_fin_export = fin_grp.rename(columns={
                    "الصنف": "الصنف / التيست",
                    "إجمالي_الكمية": "إجمالي الكمية",
                    "إجمالي_التكلفة_جنيه": "إجمالي التكلفة (ج.م)",
                    "متوسط_سعر_الاختبار": "متوسط سعر الاختبار (ج.م)"
                })
                render_export_buttons(
                    df_fin_export,
                    f"financial_by_item_{start_fin}_{end_fin}",
                    "التقرير الكمي والمالي حسب الصنف",
                    f"الفترة: {start_fin} إلى {end_fin} | الصنف: {sel_fin_test}",
                    key_prefix="fin_item_exp"
                )
            else:
                st.info("لا توجد بيانات مطابقة لفلتر الصنف المحدد.")
        else:
            st.info("لا توجد حركات مسجلة في هذه الفترة.")

    with rep_t2:
        c1, c2 = st.columns(2)
        start_d = c1.date_input("من تاريخ", value=date.today().replace(day=1), key="cons_from_d")
        end_d = c2.date_input("إلى تاريخ", value=date.today(), key="cons_to_d")
        
        logs = supabase.table("consumption_logs").select("*, items(name, variant, sub_unit_name), suppliers(name), locations(name)").gte("consumed_at", str(start_d)).lte("consumed_at", str(end_d) + "T23:59:59").execute()
        
        if logs.data:
            cf1, cf2 = st.columns(2)
            cons_items_opts = ["الكل"] + sorted(list({l["items"]["name"] for l in logs.data if l.get("items")}))
            cons_sups_opts = ["الكل"] + sorted(list({l["suppliers"]["name"] for l in logs.data if l.get("suppliers")}))
            with cf1:
                sel_cons_item = st.selectbox("🧪 فلترة حسب الصنف:", cons_items_opts, key="cons_item_filter")
            with cf2:
                sel_cons_sup = st.selectbox("🏭 فلترة حسب الشركة الموردة:", cons_sups_opts, key="cons_sup_filter")

            df_l = pd.DataFrame([{
                "التاريخ": l["consumed_at"][:10],
                "الوحدة/الفرع": l["locations"]["name"],
                "الصنف": l['items']['name'],
                "الشركة الموردة": l["suppliers"]["name"],
                "الكمية المستهلكة": float(l["tests_consumed"]),
                "التكلفة الإجمالية (ج.م)": float(l["cost_incurred"])
            } for l in logs.data])

            if sel_cons_item != "الكل":
                df_l = df_l[df_l["الصنف"] == sel_cons_item]
            if sel_cons_sup != "الكل":
                df_l = df_l[df_l["الشركة الموردة"] == sel_cons_sup]

            if not df_l.empty:
                st.markdown("<h3 class='section-center-title'>ملخص الاستهلاك مقسماً بالصنف والشركة الموردة</h3>", unsafe_allow_html=True)
                summary = df_l.groupby(["الصنف", "الشركة الموردة"], as_index=False).agg(
                    إجمالي_الكمية=("الكمية المستهلكة", "sum"),
                    إجمالي_التكلفة_جنيه=("التكلفة الإجمالية (ج.م)", "sum")
                )
                summary["متوسط_سعر_الاختبار"] = summary.apply(
                    lambda x: round(x["إجمالي_التكلفة_جنيه"] / x["إجمالي_الكمية"], 2) if x["إجمالي_الكمية"] > 0 else 0.0,
                    axis=1
                )
                
                sum_rows = []
                for _, sr in summary.iterrows():
                    sum_rows.append([
                        (sr["الصنف"], "color:#0e4d92; font-weight:800;"),
                        sr["الشركة الموردة"],
                        (f"{sr['إجمالي_الكمية']:,.0f}", "color:#0284c7; font-weight:800;"),
                        (f"{sr['إجمالي_التكلفة_جنيه']:,.2f} ج.م", "color:#0d9488; font-weight:800;"),
                        f"{sr['متوسط_سعر_الاختبار']:,.2f} ج.م"
                    ])
                render_styled_table(
                    ["الصنف", "الشركة الموردة", "إجمالي الكمية", "إجمالي التكلفة", "متوسط سعر الاختبار"],
                    sum_rows
                )

                render_export_buttons(
                    summary,
                    f"consumption_item_supplier_{start_d}_{end_d}",
                    "تقرير الاستهلاك الكمي والمالي بالصنف والشركة",
                    f"الفترة: {start_d} إلى {end_d} | الصنف: {sel_cons_item} | الشركة: {sel_cons_sup}",
                    key_prefix="cons_sum_exp"
                )
                
                with st.expander("عرض السجل التفصيلي لكل حركة سحب"):
                    df_to_styled_table(df_l)
            else:
                st.info("لا توجد حركات مطابقة للفلاتر المختارة.")
        else:
            st.info("لا توجد حركات استهلاك مسجلة في هذه الفترة.")

    with rep_t3:
        st.markdown("<h3 class='section-center-title'>تتبع ومقارنة أسعار التوريد عبر الزمن بين الشركات</h3>", unsafe_allow_html=True)
        batches_res = supabase.table("batches").select("*, items(name, variant), suppliers(name)").order("received_date").execute()
        if batches_res.data:
            df_b = pd.DataFrame([{
                "تاريخ التوريد": b["received_date"],
                "الصنف": b['items']['name'],
                "الشركة الموردة": b["suppliers"]["name"],
                "رقم التشغيلة": b["lot_number"],
                "سعر الاختبار/القطعة (ج.م)": float(b["unit_price_per_test"]),
                "سعر العلبة (ج.م)": float(b["kit_price"])
            } for b in batches_res.data])
            
            pf1, pf2 = st.columns(2)
            with pf1:
                sel_p_item = st.selectbox("🧪 اختر الصنف لمقارنة أسعار شركاته:", sorted(df_b["الصنف"].unique().tolist()), key="price_item_sel")
            with pf2:
                price_sups = ["الكل"] + sorted(df_b[df_b["الصنف"] == sel_p_item]["الشركة الموردة"].unique().tolist())
                sel_p_sup = st.selectbox("🏭 فلترة حسب الشركة الموردة:", price_sups, key="price_sup_sel")

            sub_b = df_b[df_b["الصنف"] == sel_p_item]
            if sel_p_sup != "الكل":
                sub_b = sub_b[sub_b["الشركة الموردة"] == sel_p_sup]
            
            fig_p = px.line(sub_b, x="تاريخ التوريد", y="سعر الاختبار/القطعة (ج.م)", color="الشركة الموردة", markers=True, title=f"تطور ومقارنة سعر ({sel_p_item}) بين الشركات")
            fig_p.update_layout(font_family="Cairo", title_x=0.5, paper_bgcolor="white", plot_bgcolor="#f8fafc")
            st.plotly_chart(fig_p, use_container_width=True)
            df_to_styled_table(sub_b)

            render_export_buttons(
                sub_b,
                f"price_comparison_{sel_p_item}",
                f"مقارنة وتطور أسعار {sel_p_item}",
                f"الصنف: {sel_p_item} | الشركة: {sel_p_sup}",
                key_prefix="price_exp"
            )
        else:
            st.info("لم يتم تسجيل فواتير توريد بعد.")

    with rep_t4:
        st.markdown("<h3 class='section-center-title'>📉 تقرير الهدر والفاقد المسجل</h3>", unsafe_allow_html=True)
        try:
            w_res = supabase.table("wastage_logs").select("*, items(name, sub_unit_name), locations(name)").order("id", desc=True).execute()
            w_data = w_res.data or []
        except Exception:
            w_data = []

        if not w_data:
            st.info("لا توجد سجلات هدر محفوظة بعد. يمكنك تسجيلها من شاشة **📉 حساب الهدر**.")
        else:
            wf1, wf2 = st.columns(2)
            with wf1:
                w_locs_opts = ["الكل"] + sorted(list({
                    (r["locations"]["name"] if r.get("locations") and r["locations"].get("name") else "الكل (إجمالي المعمل)")
                    for r in w_data
                }))
                sel_w_rep_loc = st.selectbox("🏥 فلترة حسب الوحدة / الفرع:", w_locs_opts, key="w_rep_loc_sel")
            with wf2:
                w_items_opts = ["الكل"] + sorted(list({r["items"]["name"] for r in w_data if r.get("items")}))
                sel_w_rep_item = st.selectbox("🧪 فلترة حسب الصنف:", w_items_opts, key="w_rep_item_sel")

            w_rows_disp = []
            w_colors_disp = []
            w_export_list = []

            for wr in w_data:
                it_n = wr["items"]["name"] if wr.get("items") else "-"
                loc_n = wr["locations"]["name"] if wr.get("locations") and wr["locations"].get("name") else "الكل (إجمالي المعمل)"

                if sel_w_rep_loc != "الكل" and loc_n != sel_w_rep_loc:
                    continue
                if sel_w_rep_item != "الكل" and it_n != sel_w_rep_item:
                    continue

                w_qty = float(wr.get("wastage_qty") or 0)
                w_pct = float(wr.get("wastage_pct") or 0)
                w_cost = float(wr.get("wastage_cost") or 0)
                allow_pct = float(wr.get("allowed_wastage_pct") or 0)

                bg = "#fee2e2" if w_pct >= 15 else ("#fef9c3" if w_pct > 5 else "#ffffff")
                w_rows_disp.append([
                    (it_n, "font-weight:800;"),
                    (loc_n, "color:#0e4d92; font-weight:800;"),
                    f"{wr['period_from']} إلى {wr['period_to']}",
                    f"{float(wr.get('issued_qty') or 0):,.0f}",
                    f"{allow_pct:.0f}%",
                    f"{float(wr.get('actual_patient_tests') or 0):,.0f}",
                    (f"{w_qty:,.0f}", "font-weight:800;"),
                    (f"{w_pct:.1f}%", "font-weight:800;"),
                    f"{w_cost:,.2f} ج.م",
                    wr.get("notes") or "-"
                ])
                w_colors_disp.append(bg)
                w_export_list.append({
                    "الصنف": it_n,
                    "الوحدة / الفرع": loc_n,
                    "من تاريخ": wr["period_from"],
                    "إلى تاريخ": wr["period_to"],
                    "المسحوب": float(wr.get("issued_qty") or 0),
                    "المسموح %": allow_pct,
                    "الفعلي بالسيستم": float(wr.get("actual_patient_tests") or 0),
                    "كمية الهدر": w_qty,
                    "نسبة الهدر %": w_pct,
                    "تكلفة الهدر (ج.م)": w_cost,
                    "ملاحظات": wr.get("notes") or "-"
                })

            if w_rows_disp:
                render_styled_table(
                    ["الصنف", "الوحدة / الفرع", "الفترة", "المسحوب", "المسموح %", "الفعلي بالسيستم", "كمية الهدر", "نسبة الهدر", "تكلفة الهدر", "ملاحظات"],
                    w_rows_disp,
                    row_bg_colors=w_colors_disp
                )
                render_export_buttons(
                    pd.DataFrame(w_export_list),
                    "wastage_report",
                    "تقرير الهدر والفاقد",
                    f"الجهة: {sel_w_rep_loc} | الصنف: {sel_w_rep_item}",
                    key_prefix="w_rep_exp"
                )

                st.markdown("<br>", unsafe_allow_html=True)
                confirm_reset_w = st.checkbox("تأكيد رغبتي في مسح جميع سجلات الهدر (ريست أول)", key="confirm_reset_wastage_chk")
                if st.button("🔄 ريسيت أول (مسح كل سجلات الهدر)", key="reset_all_wastage_btn"):
                    if not confirm_reset_w:
                        st.warning("⚠️ برجاء تفعيل مربع التأكيد أولاً قبل تنفيذ (ريست أول).")
                    else:
                        supabase.table("wastage_logs").delete().neq("id", 0).execute()
                        log_user_action(
                            user,
                            "ريست أول للهدر",
                            "تقرير الهدر والفاقد",
                            "مسح جميع سجلات الهدر بالكامل",
                            sel_w_rep_loc
                        )
                        st.success("✅ تم تنفيذ (ريست أول) ومسح جميع سجلات الهدر بنجاح!")
                        st.rerun()
            else:
                st.info("لا توجد سجلات مطابقة للفلاتر المختارة.")

    with rep_t5:
        st.markdown("<h3 class='section-center-title'>🕵️ سجل حركات المستخدمين (من قام بأي أكشن ومتى)</h3>", unsafe_allow_html=True)
        try:
            a_res = supabase.table("audit_logs").select("*").order("id", desc=True).limit(200).execute()
            a_data = a_res.data or []
        except Exception:
            a_data = []

        if not a_data:
            st.info("لا توجد حركات مسجلة في سجل التتبع بعد.")
        else:
            af_u1, af_u2 = st.columns(2)
            u_names_opts = ["الكل"] + sorted(list({r.get("full_name") for r in a_data if r.get("full_name")}))
            act_types_opts = ["الكل"] + sorted(list({r.get("action_type") for r in a_data if r.get("action_type")}))
            with af_u1:
                sel_audit_user = st.selectbox("👤 فلترة حسب المستخدم:", u_names_opts, key="audit_u_flt")
            with af_u2:
                sel_audit_act = st.selectbox("⚡ فلترة حسب نوع الأكشن:", act_types_opts, key="audit_act_flt")

            a_rows_disp = []
            a_export_list = []
            for ar in a_data:
                u_fn = ar.get("full_name") or "-"
                a_tp = ar.get("action_type") or "-"
                if sel_audit_user != "الكل" and u_fn != sel_audit_user:
                    continue
                if sel_audit_act != "الكل" and a_tp != sel_audit_act:
                    continue

                dt_str = str(ar.get("created_at") or "")[:19].replace("T", " ")
                a_rows_disp.append([
                    (u_fn, "color:#0e4d92; font-weight:800;"),
                    ar.get("username") or "-",
                    (a_tp, "color:#0284c7; font-weight:800;"),
                    ar.get("page_name") or "-",
                    ar.get("location_name") or "-",
                    ar.get("details") or "-",
                    dt_str
                ])
                a_export_list.append({
                    "المستخدم": u_fn,
                    "اسم الدخول": ar.get("username") or "-",
                    "نوع الأكشن": a_tp,
                    "الشاشة": ar.get("page_name") or "-",
                    "الوحدة / الفرع": ar.get("location_name") or "-",
                    "التفاصيل": ar.get("details") or "-",
                    "التاريخ والوقت": dt_str
                })

            if a_rows_disp:
                render_styled_table(
                    ["المستخدم", "اسم الدخول", "نوع الأكشن", "الشاشة", "الوحدة / الفرع", "التفاصيل", "التاريخ والوقت"],
                    a_rows_disp
                )
                render_export_buttons(
                    pd.DataFrame(a_export_list),
                    f"audit_log_{date.today()}",
                    "سجل حركات المستخدمين",
                    f"المستخدم: {sel_audit_user} | الأكشن: {sel_audit_act}",
                    key_prefix="audit_log_exp"
                )
            else:
                st.info("لا توجد سجلات مطابقة للفلاتر المختارة.")

# =========================================================================
# 13. التكويد (عناوين رئيسية مميزة + 4 حقول متساوية + المخازن في سطر كامل + 4 وحدات في الصف)
# =========================================================================
elif selected_page == "⚙️ التكويد":
    if "coding_active_tab" not in st.session_state:
        st.session_state.coding_active_tab = "items"

    st.markdown("""
    <style>
    /* نفس ستايل حقول إضافة فاتورة: خط أسود بولد 14px في المنتصف */
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) > div.element-container:has(.inv-box-marker) {
        display: none !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) [data-testid="stWidgetLabel"] {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        width: 100% !important;
        text-align: center !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) [data-testid="stWidgetLabel"] p,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) [data-testid="stWidgetLabel"] label,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) [data-testid="stWidgetLabel"] span {
        text-align: center !important;
        width: 100% !important;
        font-family: 'Cairo', sans-serif !important;
        font-size: 14px !important;
        font-weight: 900 !important;
        color: #000000 !important;
        margin-bottom: 5px !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) .stTextInput input,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) .stNumberInput input,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) .stDateInput input,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) [data-baseweb="select"] span,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .inv-box-marker) [data-baseweb="select"] div {
        font-size: 13px !important;
        font-weight: 800 !important;
        color: #000000 !important;
        text-align: center !important;
        justify-content: center !important;
    }
    /* بادج العنوان الرئيسي المميز على أقصى اليمين باللون الأزرق */
    .coding-main-badge-right {
        display: flex;
        justify-content: flex-start;
        align-items: center;
        width: 100%;
        direction: rtl;
        margin: 0 0 12px 0;
    }
    .coding-main-badge-right span {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: linear-gradient(90deg, #eff6ff 0%, #dbeafe 100%);
        color: #0e4d92;
        border: 1.5px solid #93c5fd;
        border-right: 6px solid #0e4d92;
        border-radius: 12px;
        padding: 7px 18px;
        font-family: 'Cairo', sans-serif !important;
        font-size: 17px !important;
        font-weight: 900 !important;
        box-shadow: 0 3px 8px rgba(14, 77, 146, 0.08);
    }
    /* بادج معدل الاستهلاك الشهري بنفس لون وشكل التعديل أو الحذف مع الإبقاء على أيقونة القياس */
    .coding-sub-badge-left {
        display: flex;
        justify-content: flex-start;
        align-items: center;
        width: 100%;
        direction: rtl;
        margin: 12px 0 10px 0;
    }
    .coding-sub-badge-left span {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: linear-gradient(90deg, #eff6ff 0%, #dbeafe 100%);
        color: #0e4d92;
        border: 1.5px solid #93c5fd;
        border-right: 6px solid #0e4d92;
        border-radius: 12px;
        padding: 7px 18px;
        font-family: 'Cairo', sans-serif !important;
        font-size: 16px !important;
        font-weight: 900 !important;
        box-shadow: 0 3px 8px rgba(14, 77, 146, 0.08);
    }
    /* أزرار التبويبات الأربعة بنفس شكل كروت الشاشة الرئيسية */
    div[data-testid="stVerticalBlock"]:has(> div.element-container .coding-tab-marker) > div.element-container:has(.coding-tab-marker) {
        display: none !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .coding-tab-marker) div.stButton {
        width: 100% !important;
        margin: 0 0 10px 0 !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .coding-tab-marker) div.stButton > button {
        width: 100% !important;
        height: 48px !important;
        min-height: 48px !important;
        max-height: 48px !important;
        border-radius: 12px !important;
        border: 1.5px solid #cbd5e1 !important;
        border-bottom: 3px solid #94a3b8 !important;
        box-shadow: 0 4px 10px rgba(15, 23, 42, 0.07), inset 0 1px 0 #ffffff !important;
        padding: 4px 8px !important;
        display: flex !important;
        flex-direction: row !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 6px !important;
        direction: rtl !important;
        transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .coding-tab-marker) div.stButton > button:hover {
        transform: translateY(-2px) !important;
        border-color: #0284c7 !important;
        border-bottom-color: #0284c7 !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .coding-tab-marker) div.stButton > button::before {
        width: 26px !important;
        height: 26px !important;
        min-width: 26px !important;
        border-radius: 8px !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        font-size: 14px !important;
        line-height: 1 !important;
        box-shadow: inset 0 1px 1px rgba(255, 255, 255, 0.85), 0 2px 5px rgba(15, 23, 42, 0.1) !important;
        flex-shrink: 0 !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .coding-tab-marker) div.stButton > button > div,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .coding-tab-marker) div.stButton > button [data-testid="stMarkdownContainer"] {
        width: auto !important;
        flex: 0 1 auto !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container .coding-tab-marker) div.stButton > button p,
    div[data-testid="stVerticalBlock"]:has(> div.element-container .coding-tab-marker) div.stButton > button span {
        font-family: 'Cairo', sans-serif !important;
        font-size: 12px !important;
        font-weight: 900 !important;
        color: #0f172a !important;
        line-height: 1.15 !important;
        margin: 0 !important;
        white-space: nowrap !important;
    }
    .ctab-items button { background: linear-gradient(135deg, #ffffff 0%, #f0f9ff 100%) !important; }
    .ctab-items button::before { content: "🧪" !important; background: linear-gradient(135deg, #e0f2fe 0%, #bae6fd 100%) !important; }
    .ctab-manuf button { background: linear-gradient(135deg, #ffffff 0%, #f5f3ff 100%) !important; }
    .ctab-manuf button::before { content: "🏭" !important; background: linear-gradient(135deg, #ede9fe 0%, #ddd6fe 100%) !important; }
    .ctab-sups button { background: linear-gradient(135deg, #ffffff 0%, #fff1f2 100%) !important; }
    .ctab-sups button::before { content: "🏢" !important; background: linear-gradient(135deg, #ffe4e6 0%, #fecdd3 100%) !important; }
    .ctab-locs button { background: linear-gradient(135deg, #ffffff 0%, #ecfdf5 100%) !important; }
    .ctab-locs button::before { content: "🏥" !important; background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%) !important; }
    .ctab-items-list button { background: linear-gradient(135deg, #ffffff 0%, #eff6ff 100%) !important; }
    .ctab-items-list button::before { content: "📋" !important; background: linear-gradient(135deg, #dbeafe 0%, #93c5fd 100%) !important; }
    .ctab-manuf-list button { background: linear-gradient(135deg, #ffffff 0%, #faf5ff 100%) !important; }
    .ctab-manuf-list button::before { content: "📊" !important; background: linear-gradient(135deg, #f3e8ff 0%, #d8b4fe 100%) !important; }
    .ctab-active button {
        border-color: #0284c7 !important;
        border-bottom-color: #0e4d92 !important;
        box-shadow: 0 8px 18px rgba(14, 77, 146, 0.18) !important;
    }
    </style>
    """, unsafe_allow_html=True)

    # أزرار التكويد الستة في صف واحد مدمج
    cur_ctab = st.session_state.coding_active_tab
    ct1, ct2, ct3, ct4, ct5, ct6 = st.columns([1.25, 1.45, 0.95, 1.25, 1.15, 1.35], gap="small")
    with ct1:
        with st.container():
            st.markdown(f'<span class="coding-tab-marker ctab-items {"ctab-active" if cur_ctab == "items" else ""}"></span>', unsafe_allow_html=True)
            if st.button("الأصناف والمعدلات", key="ctab_btn_items", use_container_width=True):
                st.session_state.coding_active_tab = "items"
                st.rerun()
    with ct2:
        with st.container():
            st.markdown(f'<span class="coding-tab-marker ctab-manuf {"ctab-active" if cur_ctab == "manuf" else ""}"></span>', unsafe_allow_html=True)
            if st.button("المصنّعون والأجهزة والنسب", key="ctab_btn_manuf", use_container_width=True):
                st.session_state.coding_active_tab = "manuf"
                st.rerun()
    with ct3:
        with st.container():
            st.markdown(f'<span class="coding-tab-marker ctab-sups {"ctab-active" if cur_ctab == "sups" else ""}"></span>', unsafe_allow_html=True)
            if st.button("الشركات الموردة", key="ctab_btn_sups", use_container_width=True):
                st.session_state.coding_active_tab = "sups"
                st.rerun()
    with ct4:
        with st.container():
            st.markdown(f'<span class="coding-tab-marker ctab-locs {"ctab-active" if cur_ctab == "locs" else ""}"></span>', unsafe_allow_html=True)
            if st.button("المخازن والوحدات", key="ctab_btn_locs", use_container_width=True):
                st.session_state.coding_active_tab = "locs"
                st.rerun()
    with ct5:
        with st.container():
            st.markdown(f'<span class="coding-tab-marker ctab-items-list {"ctab-active" if cur_ctab == "items_list" else ""}"></span>', unsafe_allow_html=True)
            if st.button("جدول الأصناف", key="ctab_btn_items_list", use_container_width=True):
                st.session_state.coding_active_tab = "items_list"
                st.rerun()
    with ct6:
        with st.container():
            st.markdown(f'<span class="coding-tab-marker ctab-manuf-list {"ctab-active" if cur_ctab == "manuf_list" else ""}"></span>', unsafe_allow_html=True)
            if st.button("جدول الشركات والنسب", key="ctab_btn_manuf_list", use_container_width=True):
                st.session_state.coding_active_tab = "manuf_list"
                st.rerun()

    # =====================================================================
    # 13A. تبويب: الأصناف ومعدلات استهلاكها
    # =====================================================================
    if cur_ctab == "items":
        locs_df = get_df("locations")
        sub_locs_df = locs_df[locs_df["location_type"] != "main"] if not locs_df.empty else pd.DataFrame()
        sub_loc_names = sub_locs_df["name"].tolist() if not sub_locs_df.empty else []
        ALL_LOCS_OPTION = "🌐 كل المخازن الفرعية والوحدات"

        with st.container(border=True):
            st.markdown('<span class="inv-box-marker"></span>', unsafe_allow_html=True)
            st.markdown('<div class="coding-main-badge-right"><span>➕ إضافة صنف جديد</span></div>', unsafe_allow_html=True)

            # 5 بوكسات متساوية المسافة في صف واحد
            ac1, ac2, ac3, ac4, ac5 = st.columns(5, gap="small")
            with ac1:
                i_name = st.text_input("اسم الصنف / التحليل (مثال: ALT أو H. Pylori)", key="new_i_name")
            with ac2:
                i_cat = st.selectbox("التصنيف", ["reagent", "consumable"], format_func=lambda x: "محاليل وكواشف (Reagent)" if x == "reagent" else "مستهلكات طبية (Consumable)", key="new_i_cat")
            with ac3:
                i_unit = st.text_input("وحدة التوريد الكبرى (مثال: علبة، باكيت، راك)", value="علبة", key="new_i_unit")
            with ac4:
                i_sub = st.text_input("وحدة القياس الصغرى (مثال: اختبار، سرنجة، جوانتي)", value="اختبار", key="new_i_sub")
            with ac5:
                i_disp_mode = st.selectbox(
                    "طريقة الصرف",
                    ["whole_unit", "splittable"],
                    format_func=lambda x: "وحدة كاملة فقط" if x == "whole_unit" else "قابل للتقسيم",
                    key="new_i_disp_mode"
                )

            # المخازن الفرعية والوحدات في سطر كامل بعرض الصفحة
            selected_targets = st.multiselect(
                "المخازن الفرعية والوحدات التي تستخدم هذا الصنف:",
                options=[ALL_LOCS_OPTION] + sub_loc_names,
                default=[],
                key="new_item_locs_multi"
            )

            if ALL_LOCS_OPTION in selected_targets:
                effective_locs = sub_loc_names
            else:
                effective_locs = selected_targets

            unit_rates_input = {}
            if effective_locs:
                st.markdown('<div class="coding-sub-badge-left"><span>📏 معدل الاستهلاك الشهري (عدد الاختبارات)</span></div>', unsafe_allow_html=True)
                # 4 وحدات بحد أقصى في الصف الواحد، ثم يفتح سطراً جديداً بعد كل 4
                for chunk_start in range(0, len(effective_locs), 4):
                    chunk_locs = effective_locs[chunk_start:chunk_start + 4]
                    rate_cols = st.columns(4, gap="small")
                    for idx_in_row, loc_n in enumerate(chunk_locs):
                        with rate_cols[idx_in_row]:
                            unit_rates_input[loc_n] = st.number_input(
                                f"{loc_n}",
                                min_value=0.0,
                                step=0.05,
                                format="%.4f",
                                key=f"add_rate_{loc_n}"
                            )
                total_monthly_rate = sum(unit_rates_input.values())
                st.info(f"📊 إجمالي الاستهلاك الشهري الكلي للمعمل من هذا الصنف: **{fmt_num_exact(total_monthly_rate)}** {i_sub}/شهر")
            else:
                total_monthly_rate = 0.0

            _, sv_mid, _ = st.columns([1.5, 1.6, 1.5], gap="small")
            with sv_mid:
                if st.button("💾 حفظ الصنف وربطه بالمخازن المختارة", type="primary", key="save_new_item_btn", use_container_width=True):
                    if not i_name.strip():
                        st.error("برجاء إدخال اسم الصنف.")
                    elif not effective_locs:
                        st.error("برجاء اختيار مخزن فرعي أو وحدة واحدة على الأقل.")
                    else:
                        try:
                            item_ins_payload = {
                                "name": i_name.strip(),
                                "variant": "عام",
                                "category": i_cat,
                                "unit_name": i_unit.strip(),
                                "sub_unit_name": i_sub.strip(),
                                "monthly_consumption_rate": float(total_monthly_rate)
                            }
                            try:
                                ins_res = supabase.table("items").insert({**item_ins_payload, "dispensing_mode": i_disp_mode}).execute()
                            except Exception:
                                ins_res = supabase.table("items").insert(item_ins_payload).execute()
                                st.warning("⚠️ تمت إضافة الصنف، لكن لم يتم حفظ (طريقة الصرف) لأن عمود `dispensing_mode` غير موجود في جدول `items` على Supabase.")
                            new_item_id = ins_res.data[0]["id"]

                            rates_payload = []
                            for loc_n, r_val in unit_rates_input.items():
                                l_id = int(sub_locs_df[sub_locs_df["name"] == loc_n].iloc[0]["id"])
                                rates_payload.append({
                                    "location_id": l_id,
                                    "item_id": int(new_item_id),
                                    "monthly_tests_rate": float(r_val)
                                })
                            if rates_payload:
                                supabase.table("location_consumption_rates").insert(rates_payload).execute()

                            log_user_action(user, "إضافة صنف", "التكويد", f"إضافة صنف ({i_name.strip()}) بمعدل شهري {fmt_num_exact(total_monthly_rate)}", "الكل")
                            st.success(f"🎉 تم حفظ الصنف ({i_name.strip()}) وربطه بـ {len(effective_locs)} موقع بنجاح!")
                            st.rerun()
                        except Exception:
                            st.error("هذا الصنف مسجل بالفعل. يمكنك تعديله من القسم بالأسفل.")

        items_df = get_df("items")
        rates_df = get_df("location_consumption_rates")

        if not items_df.empty:
            with st.container(border=True):
                st.markdown('<span class="inv-box-marker"></span>', unsafe_allow_html=True)
                st.markdown('<div class="coding-main-badge-right"><span>✏️ التعديل أو الحذف</span></div>', unsafe_allow_html=True)

                _, sel_ed_mid, _ = st.columns([1.4, 1.8, 1.4], gap="small")
                with sel_ed_mid:
                    edit_item_choice = st.selectbox("اختر الصنف", items_df["name"].tolist(), key="edit_item_sel")

                cur_item = items_df[items_df["name"] == edit_item_choice].iloc[0]
                cur_item_id = int(cur_item["id"])

                cur_rates_map = {}
                if not rates_df.empty and not sub_locs_df.empty:
                    item_rates_rows = rates_df[rates_df["item_id"] == cur_item_id]
                    for _, rr in item_rates_rows.iterrows():
                        match_loc = sub_locs_df[sub_locs_df["id"] == rr["location_id"]]
                        if not match_loc.empty:
                            cur_rates_map[match_loc.iloc[0]["name"]] = float(rr["monthly_tests_rate"] or 0)

                # 5 بوكسات متساوية في نفس الصف (مرتبطة بـ cur_item_id حتى تتحدث فوراً عند تغيير الصنف)
                ec1, ec2, ec3, ec4, ec5 = st.columns(5, gap="small")
                with ec1:
                    new_i_name = st.text_input("اسم الصنف / التحليل", value=str(cur_item["name"]), key=f"upd_i_name_{cur_item_id}")
                with ec2:
                    cat_opts = ["reagent", "consumable"]
                    cur_cat_val = cur_item["category"] if cur_item["category"] in cat_opts else "reagent"
                    new_i_cat = st.selectbox(
                        "التصنيف",
                        cat_opts,
                        index=cat_opts.index(cur_cat_val),
                        format_func=lambda x: "محاليل وكواشف (Reagent)" if x == "reagent" else "مستهلكات طبية (Consumable)",
                        key=f"upd_i_cat_{cur_item_id}"
                    )
                with ec3:
                    new_i_unit = st.text_input("وحدة التوريد الكبرى", value=str(cur_item["unit_name"]), key=f"upd_i_unit_{cur_item_id}")
                with ec4:
                    cur_sub_val = "اختبار" if cur_item["sub_unit_name"] == "تست" else str(cur_item["sub_unit_name"])
                    new_i_sub = st.text_input("وحدة القياس الصغرى", value=cur_sub_val, key=f"upd_i_sub_{cur_item_id}")
                with ec5:
                    raw_dm = cur_item.get("dispensing_mode")
                    cur_dm_val = str(raw_dm) if (raw_dm is not None and str(raw_dm).strip() in ["whole_unit", "splittable"]) else "whole_unit"
                    dm_opts = ["whole_unit", "splittable"]
                    cur_dm_idx = dm_opts.index(cur_dm_val)
                    new_i_disp_mode = st.selectbox(
                        "طريقة الصرف",
                        dm_opts,
                        index=cur_dm_idx,
                        format_func=lambda x: "وحدة كاملة فقط" if x == "whole_unit" else "قابل للتقسيم",
                        key=f"upd_i_disp_mode_{cur_item_id}"
                    )

                # سطر جديد بعرض الصفحة للمخازن الفرعية والوحدات المربوطة بهذا الصنف
                default_locs = list(cur_rates_map.keys()) if cur_rates_map else []
                edit_selected_targets = st.multiselect(
                    "المخازن الفرعية والوحدات المربوطة بهذا الصنف:",
                    options=[ALL_LOCS_OPTION] + sub_loc_names,
                    default=default_locs,
                    key=f"edit_locs_multi_{cur_item_id}"
                )

                if ALL_LOCS_OPTION in edit_selected_targets:
                    edit_effective_locs = sub_loc_names
                else:
                    edit_effective_locs = edit_selected_targets

                edit_unit_rates = {}
                if edit_effective_locs:
                    st.markdown('<div class="coding-sub-badge-left"><span>📏 معدل الاستهلاك الشهري (عدد الاختبارات)</span></div>', unsafe_allow_html=True)
                    # 4 وحدات بحد أقصى في الصف الواحد، ثم يفتح سطراً جديداً بعد كل 4
                    for chunk_start in range(0, len(edit_effective_locs), 4):
                        chunk_locs = edit_effective_locs[chunk_start:chunk_start + 4]
                        er_cols = st.columns(4, gap="small")
                        for idx_in_row, loc_n in enumerate(chunk_locs):
                            with er_cols[idx_in_row]:
                                edit_unit_rates[loc_n] = st.number_input(
                                    f"{loc_n}",
                                    min_value=0.0,
                                    value=float(cur_rates_map.get(loc_n, 0.0)),
                                    step=0.05,
                                    format="%.4f",
                                    key=f"upd_rate_{cur_item_id}_{loc_n}"
                                )
                    upd_total_rate = sum(edit_unit_rates.values())
                    st.info(f"📊 إجمالي الاستهلاك الشهري الكلي المحدّث: **{fmt_num_exact(upd_total_rate)}** {new_i_sub}/شهر")
                else:
                    upd_total_rate = 0.0

                _, btn_c1, btn_c2, _ = st.columns([0.8, 1.4, 1.4, 0.8], gap="small")
                with btn_c1:
                    if st.button("💾 حفظ تعديلات الصنف والمعدلات", type="primary", key="btn_upd_item", use_container_width=True):
                        if not new_i_name.strip():
                            st.error("برجاء إدخال اسم الصنف.")
                        elif not edit_effective_locs:
                            st.error("برجاء اختيار مخزن فرعي أو وحدة واحدة على الأقل.")
                        else:
                            try:
                                upd_item_payload = {
                                    "name": new_i_name.strip(),
                                    "category": new_i_cat,
                                    "unit_name": new_i_unit.strip(),
                                    "sub_unit_name": new_i_sub.strip(),
                                    "monthly_consumption_rate": float(upd_total_rate)
                                }
                                try:
                                    supabase.table("items").update({**upd_item_payload, "dispensing_mode": new_i_disp_mode}).eq("id", cur_item_id).execute()
                                except Exception as e_dm:
                                    supabase.table("items").update(upd_item_payload).eq("id", cur_item_id).execute()
                                    st.warning("⚠️ تم حفظ باقي البيانات، لكن لم يتم حفظ (طريقة الصرف) لأن عمود `dispensing_mode` غير موجود في جدول `items` على Supabase. نفّذ أمر SQL الخاص بإضافته في SQL Editor.")

                                supabase.table("location_consumption_rates").delete().eq("item_id", cur_item_id).execute()
                                new_rates_rows = []
                                for loc_n, r_val in edit_unit_rates.items():
                                    l_id = int(sub_locs_df[sub_locs_df["name"] == loc_n].iloc[0]["id"])
                                    new_rates_rows.append({
                                        "location_id": l_id,
                                        "item_id": cur_item_id,
                                        "monthly_tests_rate": float(r_val)
                                    })
                                if new_rates_rows:
                                    supabase.table("location_consumption_rates").insert(new_rates_rows).execute()

                                log_user_action(user, "تعديل صنف", "التكويد", f"تعديل صنف ({new_i_name.strip()}) بمعدل شهري {fmt_num_exact(upd_total_rate)}", "الكل")
                                st.success("✅ تم تحديث بيانات الصنف ومعدلات كل وحدة/فرع بنجاح!")
                                st.rerun()
                            except Exception:
                                st.error("تعذر التحديث: يوجد صنف آخر بنفس الاسم.")

                with btn_c2:
                    if st.button("🗑️ حذف الصنف نهائياً", key="btn_del_item", use_container_width=True):
                        has_batches = supabase.table("batches").select("id").eq("item_id", cur_item_id).limit(1).execute()
                        if has_batches.data:
                            st.error("❌ لا يمكن حذف هذا الصنف لأنه مرتبط بفواتير توريد أو أرصدة سابقة بالمخزن.")
                        else:
                            supabase.table("items").delete().eq("id", cur_item_id).execute()
                            log_user_action(user, "حذف صنف", "التكويد", f"حذف صنف ({cur_item['name']})", "الكل")
                            st.success("🗑️ تم حذف الصنف بنجاح!")
                            st.rerun()

            st.info("📋 يمكنك استعراض وتصفية جدول كل الأصناف المكوّدة من تبويب **جدول الأصناف المكوّدة** بالأعلى.")

    # =====================================================================
    # 13B. تبويب: الشركات المصنعة وكود الجهاز والنسب
    # =====================================================================
    elif cur_ctab == "manuf":
        items_df_m = get_df("items")
        sups_df_m = get_df("suppliers")
        alloc_df_m = get_df("item_manufacturer_allocations")

        if items_df_m.empty:
            st.warning("⚠️ برجاء إضافة الأصناف أولاً من تبويب 'الأصناف ومعدلات استهلاكها'.")
        else:
            with st.container(border=True):
                st.markdown('<span class="inv-box-marker"></span>', unsafe_allow_html=True)
                st.markdown('<div class="coding-main-badge-right"><span>➕ إضافة شركة مصنعة وكود جهاز ونسبة طلبية</span></div>', unsafe_allow_html=True)

                am1, am2, am3, am4, am5 = st.columns(5, gap="small")
                with am1:
                    sel_m_item_name = st.selectbox("اختر الصنف", items_df_m["name"].tolist(), key="m_alloc_item_sel")
                    cur_m_item_id = int(items_df_m[items_df_m["name"] == sel_m_item_name].iloc[0]["id"])
                with am2:
                    m_manuf_name = st.text_input("الشركة المصنعة", key="new_m_manuf_inp")
                with am3:
                    m_dev_code = st.text_input("كود الجهاز", key="new_m_dev_inp")
                with am4:
                    m_pct_val = st.number_input("نسبة الطلبية (%)", min_value=0.0, max_value=100.0, value=50.0, step=5.0, key="new_m_pct_inp")
                with am5:
                    sup_names_m = ["بدون تحديد مورد"] + (sups_df_m["name"].tolist() if not sups_df_m.empty else [])
                    m_sup_choice = st.selectbox("المورد المرتبط (اختياري)", sup_names_m, key="new_m_sup_sel")

                _, add_m_mid, _ = st.columns([1.5, 1.6, 1.5], gap="small")
                with add_m_mid:
                    if st.button("➕ إضافة نسبة وشركة مصنعة للصنف", type="primary", key="add_m_alloc_btn", use_container_width=True):
                        if not m_manuf_name.strip():
                            st.error("❌ برجاء إدخال اسم الشركة المصنعة.")
                        else:
                            s_id_val = None
                            if m_sup_choice != "بدون تحديد مورد" and not sups_df_m.empty:
                                s_id_val = int(sups_df_m[sups_df_m["name"] == m_sup_choice].iloc[0]["id"])
                            try:
                                supabase.table("item_manufacturer_allocations").insert({
                                    "item_id": cur_m_item_id,
                                    "supplier_id": s_id_val,
                                    "manufacturer_name": m_manuf_name.strip(),
                                    "device_code": m_dev_code.strip(),
                                    "order_percentage": float(m_pct_val)
                                }).execute()
                                log_user_action(
                                    user,
                                    "إضافة نسبة شركة مصنعة",
                                    "التكويد",
                                    f"إضافة ({m_manuf_name.strip()}) جهاز ({m_dev_code.strip() or '-'}) بنسبة ({m_pct_val:g}%) لصنف ({sel_m_item_name})",
                                    ""
                                )
                                st.success("✅ تم حفظ الشركة المصنعة وكود الجهاز والنسبة بنجاح!")
                                st.rerun()
                            except Exception:
                                st.error("⚠️ تأكد من إنشاء جدول item_manufacturer_allocations في Supabase أولاً.")

            cur_item_allocs = alloc_df_m[alloc_df_m["item_id"] == cur_m_item_id] if not alloc_df_m.empty else pd.DataFrame()
            if not cur_item_allocs.empty:
                st.markdown(f"#### 📋 النسب والشركات المصنعة المسجلة لصنف ({sel_m_item_name})")
                sup_map_m = {int(r["id"]): str(r["name"]) for _, r in sups_df_m.iterrows()} if not sups_df_m.empty else {}
                a_rows_m = []
                total_pct_sum = 0.0
                for _, ar in cur_item_allocs.iterrows():
                    p_v = float(ar.get("order_percentage") or 0)
                    total_pct_sum += p_v
                    s_n = sup_map_m.get(int(ar["supplier_id"]), "-") if pd.notna(ar.get("supplier_id")) else "-"
                    a_rows_m.append([
                        (sel_m_item_name, "color:#0e4d92; font-weight:800;"),
                        str(ar.get("manufacturer_name") or "-"),
                        str(ar.get("device_code") or "-"),
                        s_n,
                        f"{p_v:g}%"
                    ])
                render_styled_table(["الصنف / الاختبار", "الشركة المصنعة", "كود الجهاز", "المورد", "النسبة %"], a_rows_m)
                st.info(f"📊 إجمالي النسب المسجلة لهذا الصنف: **{total_pct_sum:g}%**")

                with st.container(border=True):
                    st.markdown('<span class="inv-box-marker"></span>', unsafe_allow_html=True)
                    st.markdown('<div class="coding-main-badge-right"><span>✏️ التعديل أو الحذف</span></div>', unsafe_allow_html=True)

                    alloc_opts = [
                        f"#{int(ar['id'])} | {sel_m_item_name} — {ar.get('manufacturer_name') or '-'} ({ar.get('device_code') or '-'}) — {float(ar.get('order_percentage') or 0):g}%"
                        for _, ar in cur_item_allocs.iterrows()
                    ]
                    sel_alloc_idx = st.selectbox("اختر السطر", range(len(alloc_opts)), format_func=lambda i: alloc_opts[i], key="edit_del_m_alloc_sel")
                    target_alloc_row = cur_item_allocs.iloc[sel_alloc_idx]
                    target_a_id = int(target_alloc_row["id"])

                    em1, em2, em3, em4 = st.columns(4, gap="small")
                    upd_m_name = em1.text_input("الشركة المصنعة", value=str(target_alloc_row.get("manufacturer_name") or ""), key=f"upd_m_manuf_{target_a_id}")
                    upd_d_code = em2.text_input("كود الجهاز", value=str(target_alloc_row.get("device_code") or ""), key=f"upd_m_dev_{target_a_id}")
                    upd_pct_val = em3.number_input("نسبة الطلبية (%)", min_value=0.0, max_value=100.0, value=float(target_alloc_row.get("order_percentage") or 0.0), step=5.0, key=f"upd_m_pct_{target_a_id}")

                    cur_sup_id = int(target_alloc_row["supplier_id"]) if pd.notna(target_alloc_row.get("supplier_id")) else None
                    cur_sup_label = sup_map_m.get(cur_sup_id, "بدون تحديد مورد") if cur_sup_id else "بدون تحديد مورد"
                    upd_sup_idx = sup_names_m.index(cur_sup_label) if cur_sup_label in sup_names_m else 0
                    upd_sup_choice = em4.selectbox("المورد المرتبط", sup_names_m, index=upd_sup_idx, key=f"upd_m_sup_{target_a_id}")

                    _, act_c1, act_c2, _ = st.columns([0.8, 1.4, 1.4, 0.8], gap="small")
                    with act_c1:
                        if st.button("💾 حفظ تعديل السطر المختار", type="primary", key=f"save_m_alloc_btn_{target_a_id}", use_container_width=True):
                            if not upd_m_name.strip():
                                st.error("❌ برجاء إدخال اسم الشركة المصنعة.")
                            else:
                                new_s_id = None
                                if upd_sup_choice != "بدون تحديد مورد" and not sups_df_m.empty:
                                    new_s_id = int(sups_df_m[sups_df_m["name"] == upd_sup_choice].iloc[0]["id"])
                                supabase.table("item_manufacturer_allocations").update({
                                    "supplier_id": new_s_id,
                                    "manufacturer_name": upd_m_name.strip(),
                                    "device_code": upd_d_code.strip(),
                                    "order_percentage": float(upd_pct_val)
                                }).eq("id", target_a_id).execute()
                                log_user_action(
                                    user,
                                    "تعديل نسبة شركة مصنعة",
                                    "التكويد",
                                    f"تعديل سطر #{target_a_id} لصنف ({sel_m_item_name}) -> ({upd_m_name.strip()}) جهاز ({upd_d_code.strip() or '-'}) بنسبة ({upd_pct_val:g}%)",
                                    ""
                                )
                                st.success("✅ تم حفظ تعديل السطر بنجاح!")
                                st.rerun()
                    with act_c2:
                        if st.button("🗑️ حذف السطر المختار", key=f"del_m_alloc_btn_{target_a_id}", use_container_width=True):
                            supabase.table("item_manufacturer_allocations").delete().eq("id", target_a_id).execute()
                            log_user_action(user, "حذف نسبة شركة مصنعة", "التكويد", f"حذف سطر #{target_a_id} من صنف ({sel_m_item_name})", "")
                            st.success("🗑️ تم حذف السطر بنجاح!")
                            st.rerun()

    # =====================================================================
    # 13C. تبويب: الشركات الموردة
    # =====================================================================
    elif cur_ctab == "sups":
        with st.container(border=True):
            st.markdown('<span class="inv-box-marker"></span>', unsafe_allow_html=True)
            st.markdown('<div class="coding-main-badge-right"><span>➕ إضافة شركة موردة جديدة</span></div>', unsafe_allow_html=True)
            sc_a1, sc_a2 = st.columns(2, gap="small")
            s_name = sc_a1.text_input("اسم الشركة الموردة (مثال: Roche, Abbott, Mindray)", key="add_s_name_inp")
            s_contact = sc_a2.text_input("بيانات التواصل / المندوب (اختياري)", key="add_s_contact_inp")
            _, s_btn_mid, _ = st.columns([1.5, 1.4, 1.5], gap="small")
            with s_btn_mid:
                if st.button("➕ إضافة الشركة", type="primary", key="add_s_submit_btn", use_container_width=True):
                    if s_name.strip():
                        try:
                            supabase.table("suppliers").insert({"name": s_name.strip(), "contact_info": s_contact.strip()}).execute()
                            log_user_action(user, "إضافة شركة موردة", "التكويد", f"إضافة شركة ({s_name.strip()})", "")
                            st.success("تم إضافة الشركة بنجاح!")
                            st.rerun()
                        except Exception:
                            st.error("هذه الشركة مسجلة بالفعل.")
                    else:
                        st.error("برجاء إدخال اسم الشركة.")

        sups_df = get_df("suppliers")
        if not sups_df.empty:
            with st.container(border=True):
                st.markdown('<span class="inv-box-marker"></span>', unsafe_allow_html=True)
                st.markdown('<div class="coding-main-badge-right"><span>✏️ التعديل أو الحذف</span></div>', unsafe_allow_html=True)
                es_c1, es_c2, es_c3 = st.columns(3, gap="small")
                with es_c1:
                    edit_sup_choice = st.selectbox("اختر الشركة", sups_df["name"].tolist(), key="edit_sup_sel")
                    cur_sup = sups_df[sups_df["name"] == edit_sup_choice].iloc[0]
                with es_c2:
                    new_s_name = st.text_input("اسم الشركة الموردة", value=cur_sup["name"], key=f"upd_s_name_{cur_sup['id']}")
                with es_c3:
                    new_s_contact = st.text_input("بيانات التواصل / المندوب", value=cur_sup["contact_info"] or "", key=f"upd_s_cont_{cur_sup['id']}")
                
                _, sc1, sc2, _ = st.columns([0.8, 1.4, 1.4, 0.8], gap="small")
                with sc1:
                    if st.button("💾 حفظ تعديل الشركة", type="primary", key=f"upd_s_btn_{cur_sup['id']}", use_container_width=True):
                        if new_s_name.strip():
                            try:
                                supabase.table("suppliers").update({
                                    "name": new_s_name.strip(),
                                    "contact_info": new_s_contact.strip()
                                }).eq("id", int(cur_sup["id"])).execute()
                                log_user_action(user, "تعديل شركة موردة", "التكويد", f"تعديل شركة ({new_s_name.strip()})", "")
                                st.success("✅ تم تعديل بيانات الشركة بنجاح!")
                                st.rerun()
                            except Exception:
                                st.error("اسم الشركة مستخدم بالفعل.")
                with sc2:
                    if st.button("🗑️ حذف الشركة", key=f"del_s_btn_{cur_sup['id']}", use_container_width=True):
                        has_sup_batches = supabase.table("batches").select("id").eq("supplier_id", int(cur_sup["id"])).limit(1).execute()
                        if has_sup_batches.data:
                            st.error("❌ لا يمكن حذف هذه الشركة لأنها مرتبطة بفواتير توريد سابقة.")
                        else:
                            supabase.table("suppliers").delete().eq("id", int(cur_sup["id"])).execute()
                            log_user_action(user, "حذف شركة موردة", "التكويد", f"حذف شركة ({cur_sup['name']})", "")
                            st.success("🗑️ تم حذف الشركة بنجاح!")
                            st.rerun()

            disp_sups = sups_df[["id", "name", "contact_info"]].copy()
            disp_sups.columns = ["الكود", "اسم الشركة", "بيانات التواصل"]
            df_to_styled_table(disp_sups)

    # =====================================================================
    # 13D. تبويب: المخازن الفرعية والوحدات
    # =====================================================================
    elif cur_ctab == "locs":
        LOC_TYPE_LABELS = {
            "branch": "فرع خارجي (مخزن فرعي)",
            "unit": "وحدة داخلية بالمعمل",
            "main": "المخزن الرئيسي"
        }
        
        with st.container(border=True):
            st.markdown('<span class="inv-box-marker"></span>', unsafe_allow_html=True)
            st.markdown('<div class="coding-main-badge-right"><span>➕ إضافة مخزن فرعي أو وحدة جديدة</span></div>', unsafe_allow_html=True)
            lc1, lc2 = st.columns(2, gap="small")
            loc_name_new = lc1.text_input("اسم الفرع أو الوحدة (مثال: فرع مدينة نصر، وحدة الباثولوجي)", key="new_loc_n_inp")
            loc_type_new = lc2.selectbox("نوع الموقع", ["branch", "unit"], format_func=lambda x: LOC_TYPE_LABELS[x], key="new_loc_t_sel")
            
            _, l_btn_mid, _ = st.columns([1.4, 1.6, 1.4], gap="small")
            with l_btn_mid:
                if st.button("➕ إضافة المخزن الفرعي / الوحدة", type="primary", key="add_loc_submit_btn", use_container_width=True):
                    if loc_name_new.strip():
                        try:
                            supabase.table("locations").insert({
                                "name": loc_name_new.strip(),
                                "location_type": loc_type_new
                            }).execute()
                            log_user_action(user, "إضافة موقع", "التكويد", f"إضافة ({loc_name_new.strip()})", loc_name_new.strip())
                            st.success(f"🎉 تم إضافة ({loc_name_new.strip()}) بنجاح!")
                            st.rerun()
                        except Exception:
                            st.error("هذا الاسم مسجل بالفعل.")
                    else:
                        st.error("برجاء كتابة اسم الفرع أو الوحدة.")

        locs_df = get_df("locations")
        sub_locs_edit = locs_df[locs_df["location_type"] != "main"]
        if not sub_locs_edit.empty:
            with st.container(border=True):
                st.markdown('<span class="inv-box-marker"></span>', unsafe_allow_html=True)
                st.markdown('<div class="coding-main-badge-right"><span>✏️ التعديل أو الحذف</span></div>', unsafe_allow_html=True)
                elc1, elc2, elc3 = st.columns(3, gap="small")
                with elc1:
                    sel_loc_edit = st.selectbox("اختر الفرع أو الوحدة", sub_locs_edit["name"].tolist(), key="edit_loc_sel")
                    cur_loc = sub_locs_edit[sub_locs_edit["name"] == sel_loc_edit].iloc[0]
                with elc2:
                    upd_loc_name = st.text_input("اسم الفرع / الوحدة", value=cur_loc["name"], key=f"upd_loc_n_{cur_loc['id']}")
                with elc3:
                    t_opts = ["branch", "unit"]
                    upd_loc_type = st.selectbox("النوع", t_opts, index=t_opts.index(cur_loc["location_type"]), format_func=lambda x: LOC_TYPE_LABELS[x], key=f"upd_loc_t_{cur_loc['id']}")
                
                _, lbc1, lbc2, _ = st.columns([0.8, 1.4, 1.4, 0.8], gap="small")
                with lbc1:
                    if st.button("💾 حفظ التعديل", type="primary", key=f"upd_loc_btn_{cur_loc['id']}", use_container_width=True):
                        if upd_loc_name.strip():
                            try:
                                supabase.table("locations").update({
                                    "name": upd_loc_name.strip(),
                                    "location_type": upd_loc_type
                                }).eq("id", int(cur_loc["id"])).execute()
                                log_user_action(user, "تعديل موقع", "التكويد", f"تعديل موقع ({upd_loc_name.strip()})", upd_loc_name.strip())
                                st.success("✅ تم تعديل بيانات الموقع بنجاح!")
                                st.rerun()
                            except Exception:
                                st.error("الاسم مستخدم بالفعل.")
                with lbc2:
                    if st.button("🗑️ حذف الفرع / الوحدة", key=f"del_loc_btn_{cur_loc['id']}", use_container_width=True):
                        has_inv = supabase.table("inventory").select("id").eq("location_id", int(cur_loc["id"])).gt("tests_available", 0).limit(1).execute()
                        if has_inv.data:
                            st.error("❌ لا يمكن حذف هذا الفرع لأن لديه أرصدة متاحة حالياً.")
                        else:
                            supabase.table("locations").delete().eq("id", int(cur_loc["id"])).execute()
                            log_user_action(user, "حذف موقع", "التكويد", f"حذف موقع ({cur_loc['name']})", cur_loc["name"])
                            st.success("🗑️ تم حذف الموقع بنجاح!")
                            st.rerun()

        disp_locs = locs_df[["id", "name", "location_type"]].copy()
        disp_locs["location_type"] = disp_locs["location_type"].map(LOC_TYPE_LABELS)
        disp_locs.columns = ["الكود", "اسم المخزن / الوحدة", "النوع"]
        df_to_styled_table(disp_locs)

    # =====================================================================
    # 13E. تبويب مستقل: جدول الأصناف المكوّدة (3 فلاتر: الوحدة / التصنيف / طريقة الصرف)
    # =====================================================================
    elif cur_ctab == "items_list":
        items_df_il = get_df("items")
        locs_df_il = get_df("locations")
        rates_df_il = get_df("location_consumption_rates")
        sub_locs_il = locs_df_il[locs_df_il["location_type"] != "main"] if not locs_df_il.empty else pd.DataFrame()
        sub_loc_names_il = sub_locs_il["name"].tolist() if not sub_locs_il.empty else []

        with st.container(border=True):
            st.markdown('<span class="inv-box-marker"></span>', unsafe_allow_html=True)
            st.markdown('<div class="coding-main-badge-right"><span>📋 جدول الأصناف المكوّدة</span></div>', unsafe_allow_html=True)

            if items_df_il.empty:
                st.info("لا توجد أصناف مكوّدة بعد.")
            else:
                item_opts_il = ["الكل"] + sorted(items_df_il["name"].dropna().astype(str).unique().tolist())
                il_f1, il_f2, il_f3, il_f4 = st.columns(4, gap="small")
                with il_f1:
                    sel_il_item = st.selectbox("اسم الصنف", item_opts_il, key="il_flt_item")
                with il_f2:
                    sel_il_loc = st.selectbox("الوحدة", ["الكل"] + sub_loc_names_il, key="il_flt_loc")
                with il_f3:
                    sel_il_cat = st.selectbox("التصنيف", ["الكل", "محاليل وكواشف", "مستهلكات"], key="il_flt_cat")
                with il_f4:
                    sel_il_dm = st.selectbox("طريقة الصرف", ["الكل", "وحدة كاملة فقط", "قابل للتقسيم"], key="il_flt_dm")

                filtered_items_list = []
                for _, it_row in items_df_il.iterrows():
                    iid = int(it_row["id"])
                    cat_lbl = "محاليل وكواشف" if it_row["category"] == "reagent" else "مستهلكات"
                    raw_dm_row = it_row.get("dispensing_mode")
                    dm_lbl = "قابل للتقسيم" if (raw_dm_row is not None and str(raw_dm_row).strip() == "splittable") else "وحدة كاملة فقط"

                    if sel_il_item != "الكل" and str(it_row["name"]) != sel_il_item:
                        continue
                    if sel_il_cat != "الكل" and cat_lbl != sel_il_cat:
                        continue
                    if sel_il_dm != "الكل" and dm_lbl != sel_il_dm:
                        continue

                    linked_names = []
                    linked_loc_set = set()
                    if not rates_df_il.empty and not sub_locs_il.empty:
                        sub_r = rates_df_il[rates_df_il["item_id"] == iid]
                        for _, rr in sub_r.iterrows():
                            m_loc = sub_locs_il[sub_locs_il["id"] == rr["location_id"]]
                            if not m_loc.empty:
                                l_n = m_loc.iloc[0]["name"]
                                linked_loc_set.add(l_n)
                                linked_names.append(f"{l_n} ({fmt_num_exact(rr['monthly_tests_rate'])})")

                    if sel_il_loc != "الكل" and sel_il_loc not in linked_loc_set:
                        continue

                    sub_u_lbl = "اختبار" if it_row["sub_unit_name"] == "تست" else it_row["sub_unit_name"]
                    filtered_items_list.append({
                        "الكود": iid,
                        "اسم الصنف": it_row["name"],
                        "التصنيف": cat_lbl,
                        "طريقة الصرف": dm_lbl,
                        "الوحدة الكبرى": it_row["unit_name"],
                        "الوحدة الصغرى": sub_u_lbl,
                        "المخازن الفرعية والوحدات (المعدل الشهري)": " | ".join(linked_names) if linked_names else "غير مربوط",
                        "الإجمالي الشهري الكلي": float(it_row["monthly_consumption_rate"] or 0)
                    })

                if filtered_items_list:
                    st.caption(f"عدد الأصناف المعروضة: **{len(filtered_items_list)}** صنف")
                    df_to_styled_table(pd.DataFrame(filtered_items_list))
                else:
                    st.warning("لا توجد أصناف مطابقة للفلاتر المختارة.")

    # =====================================================================
    # 13F. تبويب مستقل: جدول الشركات المصنعة وكود الجهاز والنسب
    # =====================================================================
    elif cur_ctab == "manuf_list":
        items_df_ml = get_df("items")
        sups_df_ml = get_df("suppliers")
        alloc_df_ml = get_df("item_manufacturer_allocations")

        with st.container(border=True):
            st.markdown('<span class="inv-box-marker"></span>', unsafe_allow_html=True)
            st.markdown('<div class="coding-main-badge-right"><span>📊 جدول الشركات المصنعة وكود الجهاز والنسب</span></div>', unsafe_allow_html=True)

            if alloc_df_ml.empty:
                st.info("لا توجد نسب أو شركات مصنعة مسجلة بعد.")
            else:
                item_map_ml = {int(r["id"]): str(r["name"]) for _, r in items_df_ml.iterrows()} if not items_df_ml.empty else {}
                sup_map_ml = {int(r["id"]): str(r["name"]) for _, r in sups_df_ml.iterrows()} if not sups_df_ml.empty else {}

                manuf_opts_ml = ["الكل"] + sorted(list({
                    str(x).strip() for x in alloc_df_ml["manufacturer_name"].dropna().tolist() if str(x).strip()
                }))
                dev_opts_ml = ["الكل"] + sorted(list({
                    str(x).strip() for x in alloc_df_ml["device_code"].dropna().tolist() if str(x).strip()
                }))

                ml_f1, ml_f2 = st.columns(2, gap="small")
                with ml_f1:
                    sel_ml_manuf = st.selectbox("🏭 فلتر الشركة المصنعة", manuf_opts_ml, key="ml_flt_manuf")
                with ml_f2:
                    sel_ml_dev = st.selectbox("🖥️ فلتر كود الجهاز", dev_opts_ml, key="ml_flt_dev")

                ml_rows = []
                for _, ar in alloc_df_ml.iterrows():
                    m_n = str(ar.get("manufacturer_name") or "").strip() or "-"
                    d_c = str(ar.get("device_code") or "").strip() or "-"

                    if sel_ml_manuf != "الكل" and m_n != sel_ml_manuf:
                        continue
                    if sel_ml_dev != "الكل" and d_c != sel_ml_dev:
                        continue

                    it_n = item_map_ml.get(int(ar["item_id"]), "-") if pd.notna(ar.get("item_id")) else "-"
                    sup_n = sup_map_ml.get(int(ar["supplier_id"]), "-") if pd.notna(ar.get("supplier_id")) else "-"
                    pct_v = float(ar.get("order_percentage") or 0)

                    ml_rows.append([
                        (it_n, "color:#0e4d92; font-weight:800;"),
                        m_n,
                        d_c,
                        sup_n,
                        (f"{pct_v:g}%", "color:#0284c7; font-weight:800;")
                    ])

                if ml_rows:
                    st.caption(f"عدد السجلات المعروضة: **{len(ml_rows)}** سجل")
                    render_styled_table(
                        ["الصنف", "الشركة المصنعة", "كود الجهاز", "الشركة الموردة", "النسبة %"],
                        ml_rows
                    )
                else:
                    st.warning("لا توجد سجلات مطابقة للفلاتر المختارة.")

# =========================================================================
# 14. إدارة المستخدمين والصلاحيات
# =========================================================================
elif selected_page == "👥 الإعدادات والصلاحيات":
    render_page_header("⚙️ الإعدادات والصلاحيات")
    set_tab_users, set_tab_cfg = st.tabs([
        "👥 إدارة المستخدمين",
        "⚙️ الإعدادات"
    ])

    with set_tab_users:


        locs_df = get_df("locations")
        loc_names_all = locs_df["name"].tolist() if not locs_df.empty else ["المخزن الرئيسي"]

        with st.expander("➕ إنشاء حساب مستخدم جديد", expanded=True):
            with st.container(border=True):
                c1, c2 = st.columns(2)
                f_name = c1.text_input("الاسم الكامل للموظف", key="new_u_fn")
                u_name = c2.text_input("اسم الدخول (Username بالإنجليزية)", key="new_u_un")
                u_pass = c1.text_input("كلمة المرور (Password)", type="password", key="new_u_pw")
                u_role = c2.selectbox("الصلاحية / الدور الوظيفي", list(ROLE_LABELS.keys()), format_func=lambda x: ROLE_LABELS[x], key="new_u_rl")
                u_loc = st.selectbox("الفرع / الوحدة التابع لها", loc_names_all, key="new_u_lc")
                u_custom_pages = st.multiselect(
                    "☑️ تحديد الشاشات المسموحة للمستخدم (اتركه فارغاً لاستخدام صلاحيات الدور الافتراضية):",
                    options=ALL_SYSTEM_PAGES,
                    default=[],
                    key="new_u_pages_multi"
                )

                if st.button("✅ إنشاء الحساب", type="primary", key="create_u_submit_btn"):
                    if f_name and u_name and u_pass:
                        loc_id = int(locs_df[locs_df["name"] == u_loc].iloc[0]["id"]) if not locs_df.empty else 1
                        try:
                            base_u_payload = {
                                "full_name": f_name.strip(),
                                "username": u_name.strip(),
                                "password_hash": hash_password(u_pass),
                                "role": u_role,
                                "location_id": loc_id,
                                "is_active": True
                            }
                            if u_custom_pages:
                                try:
                                    supabase.table("users").insert({**base_u_payload, "allowed_pages": json.dumps(u_custom_pages, ensure_ascii=False)}).execute()
                                except Exception:
                                    supabase.table("users").insert(base_u_payload).execute()
                            else:
                                supabase.table("users").insert(base_u_payload).execute()

                            log_user_action(
                                user,
                                "إنشاء مستخدم",
                                "إدارة المستخدمين والصلاحيات",
                                f"إنشاء حساب ({u_name.strip()}) باسم ({f_name.strip()}) بصلاحية ({ROLE_LABELS.get(u_role, u_role)})",
                                u_loc
                            )
                            st.success(f"🎉 تم إنشاء الحساب! ابعت للموظف البيانات دي:\n- **اسم الدخول:** `{u_name.strip()}`\n- **كلمة المرور:** `{u_pass}`")
                            st.rerun()
                        except Exception:
                            st.error("اسم المستخدم ده موجود قبل كده، اختار اسم تاني.")
                    else:
                        st.error("برجاء ملء جميع الحقول.")

        st.divider()
        st.subheader("✏️ تعديل مستخدم (الاسم، الصلاحية، الحالة Active/Inactive، والشاشات المسموحة)")
        all_users_res = supabase.table("users").select("*").order("id").execute().data or []
        if all_users_res:
            user_choice_labels = [f"{u['full_name']} ({u['username']})" for u in all_users_res]
            sel_u_idx = st.selectbox("اختر المستخدم المراد تعديله:", range(len(all_users_res)), format_func=lambda i: user_choice_labels[i], key="edit_u_selector")
            cur_u = all_users_res[sel_u_idx]
            cur_u_id = int(cur_u["id"])

            cur_u_loc_name = loc_names_all[0]
            if not locs_df.empty:
                m_l = locs_df[locs_df["id"] == cur_u.get("location_id")]
                if not m_l.empty:
                    cur_u_loc_name = m_l.iloc[0]["name"]

            active_pages_for_u = [normalize_page_key(p) for p in get_effective_pages_for_user(cur_u) if normalize_page_key(p) in ALL_SYSTEM_PAGES]

            with st.container(border=True):
                ec1, ec2 = st.columns(2)
                upd_full_name = ec1.text_input("الاسم الكامل للموظف", value=cur_u["full_name"], key=f"u_fn_{cur_u_id}")
                role_keys = list(ROLE_LABELS.keys())
                cur_r_idx = role_keys.index(cur_u["role"]) if cur_u["role"] in role_keys else 0
                upd_role = ec2.selectbox("الصلاحية / الدور الوظيفي", role_keys, index=cur_r_idx, format_func=lambda x: ROLE_LABELS[x], key=f"u_rl_{cur_u_id}")

                upd_loc_name = ec1.selectbox("الفرع / الوحدة التابع لها", loc_names_all, index=loc_names_all.index(cur_u_loc_name) if cur_u_loc_name in loc_names_all else 0, key=f"u_lc_{cur_u_id}")
                upd_is_active = ec2.selectbox(
                    "حالة الحساب (Active / Inactive)",
                    options=[True, False],
                    index=0 if cur_u.get("is_active", True) else 1,
                    format_func=lambda x: "نشط (Active) ✅" if x else "غير نشط / موقوف (Inactive) ❌",
                    key=f"u_act_{cur_u_id}"
                )

                upd_pages = st.multiselect(
                    "☑️ الشاشات الظاهرة والمسموحة للمستخدم (يمكنك إضافة أو حذف أي شاشة مباشرة):",
                    options=ALL_SYSTEM_PAGES,
                    default=active_pages_for_u,
                    key=f"u_pgs_{cur_u_id}"
                )

                if active_pages_for_u:
                    st.markdown("**الشاشات الحالية للمستخدم (اضغط ➖ لحذف شاشة):**")
                    p_cols = st.columns(min(len(active_pages_for_u), 3))
                    for idx_p, pg_item in enumerate(active_pages_for_u):
                        with p_cols[idx_p % 3]:
                            c_lbl, c_rem = st.columns([3, 1])
                            with c_lbl:
                                st.write(f"• {pg_item}")
                            with c_rem:
                                if st.button("➖", key=f"rem_pg_{cur_u_id}_{idx_p}", help=f"حذف {pg_item}"):
                                    remaining_pages = [x for x in active_pages_for_u if x != pg_item]
                                    pages_json_rem = json.dumps(remaining_pages, ensure_ascii=False)
                                    try:
                                        supabase.table("users").update({"allowed_pages": pages_json_rem}).eq("id", cur_u_id).execute()
                                        if int(user["id"]) == cur_u_id:
                                            st.session_state.user["allowed_pages"] = pages_json_rem
                                        log_user_action(user, "إزالة صلاحية شاشة", "إدارة المستخدمين والصلاحيات", f"إزالة ({pg_item}) من حساب ({cur_u['username']})", upd_loc_name)
                                        st.rerun()
                                    except Exception:
                                        st.error("تعذر تحديث الصلاحيات.")

                reset_pass_val = st.text_input("إعادة تعيين كلمة مرور جديدة للمستخدم (اختياري - اتركه فارغاً للإبقاء على الحالية)", type="password", key=f"u_np_{cur_u_id}")

                if st.button("💾 حفظ التعديلات والصلاحيات", type="primary", key=f"save_u_upd_btn_{cur_u_id}"):
                    if not upd_full_name.strip():
                        st.error("❌ برجاء إدخال الاسم الكامل.")
                    else:
                        new_loc_id = int(locs_df[locs_df["name"] == upd_loc_name].iloc[0]["id"]) if not locs_df.empty else 1
                        upd_payload = {
                            "full_name": upd_full_name.strip(),
                            "role": upd_role,
                            "location_id": new_loc_id,
                            "is_active": bool(upd_is_active)
                        }
                        if reset_pass_val.strip():
                            upd_payload["password_hash"] = hash_password(reset_pass_val.strip())

                        pages_json_str = json.dumps(upd_pages, ensure_ascii=False)
                        try:
                            supabase.table("users").update({**upd_payload, "allowed_pages": pages_json_str}).eq("id", cur_u_id).execute()
                        except Exception:
                            supabase.table("users").update(upd_payload).eq("id", cur_u_id).execute()

                        if int(user["id"]) == cur_u_id:
                            st.session_state.user = {**st.session_state.user, **upd_payload, "allowed_pages": pages_json_str}

                        log_user_action(
                            user,
                            "تعديل مستخدم/صلاحيات",
                            "إدارة المستخدمين والصلاحيات",
                            f"تحديث حساب ({cur_u['username']}) -> الاسم: ({upd_full_name.strip()}) | الصلاحية: ({ROLE_LABELS.get(upd_role, upd_role)}) | الحالة: ({'Active' if upd_is_active else 'Inactive'})",
                            upd_loc_name
                        )
                        st.success("✅ تم حفظ تعديلات المستخدم والصلاحيات بنجاح!")
                        st.rerun()

        st.subheader("قائمة المستخدمين الحاليين")
        users_df = get_df("users")
        if not users_df.empty:
            loc_map_id = {}
            if not locs_df.empty:
                for _, lr in locs_df.iterrows():
                    loc_map_id[int(lr["id"])] = lr["name"]

            disp_u_rows = []
            for _, ur in users_df.iterrows():
                u_pages_list = get_effective_pages_for_user(ur.to_dict())
                pages_summary = "، ".join(u_pages_list) if u_pages_list else "-"
                act_txt = ("نشط (Active) ✅", "color:#166534; font-weight:800;") if ur.get("is_active", True) else ("غير نشط (Inactive) ❌", "color:#991b1b; font-weight:800;")
                disp_u_rows.append([
                    str(ur["id"]),
                    (str(ur["full_name"]), "color:#0e4d92; font-weight:800;"),
                    str(ur["username"]),
                    ROLE_LABELS.get(ur["role"], ur["role"]),
                    loc_map_id.get(int(ur["location_id"]) if ur.get("location_id") else 1, "-"),
                    act_txt,
                    pages_summary
                ])
            render_styled_table(
                ["الكود", "الاسم الكامل", "اسم الدخول", "الصلاحية", "الوحدة / الفرع", "الحالة", "الشاشات المسموحة"],
                disp_u_rows
            )

    with set_tab_cfg:
        st.markdown("<h3 class='section-center-title'>⚙️ ضبط أذونات الصرف (الاعتماد على النسبة المئوية لكل فرع)</h3>", unsafe_allow_html=True)
        st.info("علّم ✅ أمام الفروع التي تعتمد على تقسيمة النسب المئوية (حسب الشركة المصنعة/الجهاز). أي فرع غير مُعلّم سيتم حساب إذن الصرف له بنسبة **100%** من المتاح أياً كانت الشركة.")
        locs_df_cfg = get_df("locations")
        sub_locs_cfg = locs_df_cfg[locs_df_cfg["location_type"] != "main"] if not locs_df_cfg.empty else pd.DataFrame()
        if sub_locs_cfg.empty:
            st.warning("لا توجد فروع أو وحدات مسجلة حالياً.")
        else:
            cur_pct_map = get_branch_pct_settings()
            new_pct_map = {}
            with st.container(border=True):
                cfg_cols = st.columns(3, gap="small")
                for idx_lc, (_, l_row) in enumerate(sub_locs_cfg.iterrows()):
                    l_id_str = str(int(l_row["id"]))
                    l_name = str(l_row["name"])
                    cur_val = cur_pct_map.get(l_id_str, True)
                    with cfg_cols[idx_lc % 3]:
                        new_pct_map[l_id_str] = st.checkbox(
                            f"{l_name} — اعتماد النسبة المئوية",
                            value=cur_val,
                            key=f"cfg_branch_pct_{l_id_str}"
                        )
                st.markdown("<br>", unsafe_allow_html=True)
                _, sv_cfg_mid, _ = st.columns([1.4, 1.6, 1.4])
                with sv_cfg_mid:
                    if st.button("💾 حفظ إعدادات أذونات الصرف", type="primary", use_container_width=True, key="save_branch_pct_cfg_btn"):
                        db_saved, db_info = save_branch_pct_settings(new_pct_map)
                        log_user_action(
                            user,
                            "تعديل إعدادات أذونات الصرف",
                            "الإعدادات والصلاحيات",
                            f"تحديث الفروع المعتمدة على النسبة المئوية في أذونات الصرف (حفظ قاعدة البيانات: {db_saved})",
                            user_loc_name
                        )
                        if db_saved:
                            st.success("✅ تم حفظ إعدادات أذونات الصرف في قاعدة البيانات بنجاح!")
                        else:
                            st.warning("⚠️ تم الحفظ مؤقتاً على السيرفر، لكن جدول `app_settings` غير موجود أو غير مهيأ في Supabase. نفّذ كود SQL بالأسفل لضمان بقاء الإعدادات بعد الخروج وإعادة التشغيل.")
                            st.code("""CREATE TABLE IF NOT EXISTS public.app_settings (
    id bigserial PRIMARY KEY,
    setting_key text UNIQUE NOT NULL,
    setting_value text NOT NULL,
    updated_at timestamptz DEFAULT now()
);""", language="sql")
                        st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("<h3 class='section-center-title'>📦 ضبط الصرف من المخزن الرئيسي (إسناد وحدات لمستخدمين محددين)</h3>", unsafe_allow_html=True)
        st.info("اختر لكل وحدة أو فرع المستخدمين المسموح لهم برؤية وصرف أذوناتها من شاشة **📦 صرف من المخزن الرئيسي** (بالإضافة إلى فرعهم الأساسي).")

        locs_df_iss = get_df("locations")
        sub_locs_iss = locs_df_iss[locs_df_iss["location_type"] != "main"] if not locs_df_iss.empty else pd.DataFrame()
        users_df_iss = get_df("users")

        if sub_locs_iss.empty or users_df_iss.empty:
            st.warning("لا توجد وحدات فرعية أو مستخدمون مسجلون حالياً.")
        else:
            active_users_iss = users_df_iss[users_df_iss.get("is_active", True) == True] if "is_active" in users_df_iss.columns else users_df_iss
            user_ids_all = [int(r["id"]) for _, r in active_users_iss.iterrows()]
            user_label_map = {
                int(r["id"]): f"{r['full_name']} ({r['username']})"
                for _, r in active_users_iss.iterrows()
            }

            cur_issue_map = get_main_issue_access_settings()
            new_issue_map = {}

            with st.container(border=True):
                sub_locs_iss_sorted = sub_locs_iss.sort_values(by="name", key=lambda s: s.astype(str).str.strip().str.casefold())
                for _, l_row in sub_locs_iss_sorted.iterrows():
                    l_id = int(l_row["id"])
                    l_id_str = str(l_id)
                    l_name = str(l_row["name"])
                    existing_uids = [uid for uid in cur_issue_map.get(l_id_str, []) if uid in user_label_map]

                    selected_uids = st.multiselect(
                        f"🏥 {l_name}",
                        options=user_ids_all,
                        default=existing_uids,
                        format_func=lambda uid, m=user_label_map: m.get(uid, str(uid)),
                        key=f"cfg_main_issue_users_{l_id_str}"
                    )
                    new_issue_map[l_id_str] = selected_uids

                st.markdown("<br>", unsafe_allow_html=True)
                _, sv_iss_mid, _ = st.columns([1.4, 1.6, 1.4])
                with sv_iss_mid:
                    if st.button("💾 حفظ صلاحيات الصرف من المخزن الرئيسي", type="primary", use_container_width=True, key="save_main_issue_access_btn"):
                        db_saved_iss, _ = save_main_issue_access_settings(new_issue_map)
                        log_user_action(
                            user,
                            "تعديل صلاحيات الصرف من المخزن الرئيسي",
                            "الإعدادات والصلاحيات",
                            f"تحديث المستخدمين المسموح لهم بالصرف من المخزن الرئيسي حسب الوحدة (حفظ قاعدة البيانات: {db_saved_iss})",
                            user_loc_name
                        )
                        if db_saved_iss:
                            st.success("✅ تم حفظ صلاحيات الصرف من المخزن الرئيسي بنجاح!")
                        else:
                            st.warning("⚠️ تم الحفظ مؤقتاً على السيرفر؛ تأكد من وجود جدول `app_settings` في Supabase لاستمرار الحفظ.")
                        st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("<h3 class='section-center-title'>🔄 ضبط أذونات الصرف (إسناد وحدات لمستخدمين محددين)</h3>", unsafe_allow_html=True)
        st.info("اختر لكل وحدة أو فرع المستخدمين المسموح لهم بإنشاء أذونات صرف لها من شاشة **🔄 أذونات الصرف** (بالإضافة إلى فرعهم الأساسي).")

        if sub_locs_iss.empty or users_df_iss.empty:
            st.warning("لا توجد وحدات فرعية أو مستخدمون مسجلون حالياً.")
        else:
            cur_tr_map = get_transfer_access_settings()
            new_tr_map = {}

            with st.container(border=True):
                sub_locs_tr_sorted = sub_locs_iss.sort_values(by="name", key=lambda s: s.astype(str).str.strip().str.casefold())
                for _, l_row in sub_locs_tr_sorted.iterrows():
                    l_id = int(l_row["id"])
                    l_id_str = str(l_id)
                    l_name = str(l_row["name"])
                    existing_tr_uids = [uid for uid in cur_tr_map.get(l_id_str, []) if uid in user_label_map]

                    selected_tr_uids = st.multiselect(
                        f"🔄 {l_name}",
                        options=user_ids_all,
                        default=existing_tr_uids,
                        format_func=lambda uid, m=user_label_map: m.get(uid, str(uid)),
                        key=f"cfg_transfer_users_{l_id_str}"
                    )
                    new_tr_map[l_id_str] = selected_tr_uids

                st.markdown("<br>", unsafe_allow_html=True)
                _, sv_tr_mid, _ = st.columns([1.4, 1.6, 1.4])
                with sv_tr_mid:
                    if st.button("💾 حفظ صلاحيات أذونات الصرف", type="primary", use_container_width=True, key="save_transfer_access_btn"):
                        db_saved_tr, _ = save_transfer_access_settings(new_tr_map)
                        log_user_action(
                            user,
                            "تعديل صلاحيات أذونات الصرف",
                            "الإعدادات والصلاحيات",
                            f"تحديث المستخدمين المسموح لهم بإنشاء أذونات الصرف حسب الوحدة (حفظ قاعدة البيانات: {db_saved_tr})",
                            user_loc_name
                        )
                        if db_saved_tr:
                            st.success("✅ تم حفظ صلاحيات أذونات الصرف بنجاح!")
                        else:
                            st.warning("⚠️ تم الحفظ مؤقتاً على السيرفر؛ تأكد من وجود جدول `app_settings` في Supabase لاستمرار الحفظ.")
                        st.rerun()
