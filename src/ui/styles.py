"""
UI Styles and Theme Configuration for MailU Streamlit Interface.

This module provides professional, accessible, and responsive styling
following industry design standards (WCAG 2.1 AA compliance).
"""

from typing import Dict, Any
import streamlit as st


# Color Palette - Professional, Accessible (WCAG AA compliant)
COLORS = {
    # Primary colors
    "primary": "#1f77b4",
    "primary_dark": "#1565a0",
    "primary_light": "#42a5f5",
    
    # Secondary colors
    "secondary": "#2c3e50",
    "secondary_light": "#546e7a",
    "secondary_dark": "#1a252f",
    
    # Neutral colors
    "background": "#ffffff",
    "background_alt": "#f8f9fa",
    "surface": "#f0f2f6",
    "border": "#e0e0e0",
    "border_light": "#f0f0f0",
    
    # Text colors
    "text_primary": "#2c3e50",
    "text_secondary": "#666666",
    "text_tertiary": "#999999",
    "text_inverse": "#ffffff",
    
    # Status colors
    "success": "#4caf50",
    "warning": "#ff9800",
    "error": "#f44336",
    "info": "#2196f3",
    
    # Semantic colors
    "read": "#e8f5e9",
    "unread": "#fff3e0",
    "starred": "#fff9c4",
    "archived": "#f5f5f5",
}

# Typography
TYPOGRAPHY = {
    "font_family": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif",
    "font_size_base": "16px",
    "font_size_small": "14px",
    "font_size_large": "18px",
    "font_size_h1": "2.5rem",
    "font_size_h2": "2rem",
    "font_size_h3": "1.5rem",
    "font_weight_normal": "400",
    "font_weight_medium": "500",
    "font_weight_bold": "700",
    "line_height": "1.6",
}

# Spacing
SPACING = {
    "xs": "0.25rem",
    "sm": "0.5rem",
    "md": "1rem",
    "lg": "1.5rem",
    "xl": "2rem",
    "xxl": "3rem",
}

# Border radius
BORDER_RADIUS = {
    "small": "4px",
    "medium": "8px",
    "large": "12px",
    "round": "50%",
}

# Shadows
SHADOWS = {
    "none": "none",
    "sm": "0 1px 2px rgba(0,0,0,0.05)",
    "md": "0 2px 4px rgba(0,0,0,0.1)",
    "lg": "0 4px 8px rgba(0,0,0,0.15)",
    "xl": "0 8px 16px rgba(0,0,0,0.2)",
}

# Transitions
TRANSITIONS = {
    "fast": "0.15s ease-in-out",
    "normal": "0.3s ease-in-out",
    "slow": "0.5s ease-in-out",
}

# Breakpoints (for responsive design)
BREAKPOINTS = {
    "mobile": "768px",
    "tablet": "1024px",
    "desktop": "1280px",
}


def get_base_css() -> str:
    """
    Get base CSS styles for the application.
    
    Returns:
        CSS string with base styles
    """
    return f"""
    <style>
    /* CSS Variables for Theming */
    :root {{
        --color-primary: {COLORS["primary"]};
        --color-primary-dark: {COLORS["primary_dark"]};
        --color-primary-light: {COLORS["primary_light"]};
        --color-secondary: {COLORS["secondary"]};
        --color-background: {COLORS["background"]};
        --color-surface: {COLORS["surface"]};
        --color-border: {COLORS["border"]};
        --color-text-primary: {COLORS["text_primary"]};
        --color-text-secondary: {COLORS["text_secondary"]};
        --spacing-md: {SPACING["md"]};
        --border-radius: {BORDER_RADIUS["medium"]};
        --transition: {TRANSITIONS["normal"]};
        --shadow-md: {SHADOWS["md"]};
        --shadow-lg: {SHADOWS["lg"]};
    }}
    
    /* Base Typography */
    * {{
        font-family: {TYPOGRAPHY["font_family"]};
        box-sizing: border-box;
    }}
    
    html, body {{
        font-size: {TYPOGRAPHY["font_size_base"]};
        line-height: {TYPOGRAPHY["line_height"]};
        color: {COLORS["text_primary"]};
        background-color: {COLORS["background"]};
    }}
    
    /* Headings */
    h1, h2, h3, h4, h5, h6 {{
        color: {COLORS["text_primary"]};
        font-weight: {TYPOGRAPHY["font_weight_bold"]};
        margin-top: {SPACING["lg"]};
        margin-bottom: {SPACING["md"]};
    }}
    
    h1 {{
        font-size: {TYPOGRAPHY["font_size_h1"]};
        color: {COLORS["primary"]};
        border-bottom: 3px solid {COLORS["primary"]};
        padding-bottom: {SPACING["sm"]};
    }}
    
    h2 {{
        font-size: {TYPOGRAPHY["font_size_h2"]};
        color: {COLORS["secondary"]};
        margin-top: {SPACING["xl"]};
    }}
    
    h3 {{
        font-size: {TYPOGRAPHY["font_size_h3"]};
        color: {COLORS["secondary"]};
    }}
    
    /* Main Container */
    .main .block-container {{
        padding-top: {SPACING["xl"]};
        padding-bottom: {SPACING["xl"]};
        max-width: 1400px;
        background-color: {COLORS["background"]};
    }}
    
    /* Main Content Area */
    .main {{
        background: linear-gradient(135deg, #f5f7fa 0%, #e8eef5 50%, #c3cfe2 100%);
        min-height: 100vh;
        position: relative;
    }}
    
    /* Add subtle pattern overlay */
    .main::before {{
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background-image: 
            radial-gradient(circle at 20% 50%, rgba(102, 126, 234, 0.03) 0%, transparent 50%),
            radial-gradient(circle at 80% 80%, rgba(118, 75, 162, 0.03) 0%, transparent 50%);
        pointer-events: none;
    }}
    
    /* Page Headers */
    .main h1 {{
        background: linear-gradient(135deg, {COLORS["primary"]} 0%, {COLORS["primary_dark"]} 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        padding-bottom: {SPACING["sm"]};
        border-bottom: 3px solid {COLORS["primary"]};
        margin-bottom: {SPACING["lg"]};
        font-weight: 800 !important;
        letter-spacing: -0.5px;
        text-shadow: 0 2px 10px rgba(31, 119, 180, 0.1);
    }}
    
    .main h2 {{
        color: {COLORS["secondary"]};
        margin-top: {SPACING["xl"]};
        padding-left: {SPACING["sm"]};
        border-left: 4px solid {COLORS["primary"]};
        font-weight: 700 !important;
    }}
    
    .main h3 {{
        color: {COLORS["secondary"]};
        font-weight: 600 !important;
        margin-top: {SPACING["lg"]};
    }}
    
    /* Sidebar Toggle Button */
    .sidebar-toggle-btn {{
        position: fixed;
        top: 1rem;
        left: 1rem;
        z-index: 999;
        background: {COLORS["primary"]} !important;
        color: {COLORS["text_inverse"]} !important;
        border: none !important;
        border-radius: {BORDER_RADIUS["medium"]} !important;
        padding: {SPACING["sm"]} {SPACING["md"]} !important;
        font-size: 1.2rem !important;
        cursor: pointer !important;
        box-shadow: {SHADOWS["lg"]} !important;
        transition: all {TRANSITIONS["fast"]} !important;
    }}
    
    .sidebar-toggle-btn:hover {{
        background: {COLORS["primary_dark"]} !important;
        transform: scale(1.05) !important;
        box-shadow: {SHADOWS["xl"]} !important;
    }}
    
    /* Sidebar Styling - Enhanced */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #1e3a8a 0%, #1e40af 50%, #1e4788 100%);
        border-right: 2px solid rgba(255, 255, 255, 0.1);
        box-shadow: 2px 0 10px rgba(0, 0, 0, 0.1);
        transition: transform {TRANSITIONS["normal"]} !important;
    }}
    
    /* Sidebar hidden state */
    [data-testid="stSidebar"][aria-hidden="true"],
    .sidebar-hidden [data-testid="stSidebar"] {{
        transform: translateX(-100%) !important;
        visibility: hidden !important;
    }}
    
    [data-testid="stSidebar"] .element-container {{
        padding: {SPACING["md"]};
    }}
    
    /* Sidebar Title */
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] .stMarkdown h1 {{
        color: #ffffff !important;
        font-size: 1.75rem !important;
        font-weight: 700 !important;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
        margin-bottom: {SPACING["md"]} !important;
        padding-bottom: {SPACING["sm"]} !important;
        border-bottom: 2px solid rgba(255, 255, 255, 0.2) !important;
    }}
    
    /* Sidebar Text */
    [data-testid="stSidebar"] .stMarkdown,
    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] label {{
        color: #e0e7ff !important;
    }}
    
    /* Sidebar Dividers */
    [data-testid="stSidebar"] hr {{
        border-color: rgba(255, 255, 255, 0.2) !important;
        margin: {SPACING["md"]} 0 !important;
    }}
    
    /* Sidebar Radio Buttons - Enhanced */
    [data-testid="stSidebar"] .stRadio label {{
        color: #e0e7ff !important;
        font-weight: 500 !important;
        padding: {SPACING["sm"]} {SPACING["md"]} !important;
        border-radius: {BORDER_RADIUS["medium"]} !important;
        margin: {SPACING["xs"]} 0 !important;
        transition: all {TRANSITIONS["fast"]} !important;
        display: flex !important;
        align-items: center !important;
    }}
    
    [data-testid="stSidebar"] .stRadio label:hover {{
        background-color: rgba(255, 255, 255, 0.1) !important;
        transform: translateX(4px) !important;
    }}
    
    [data-testid="stSidebar"] .stRadio input[type="radio"]:checked + label {{
        background-color: rgba(255, 255, 255, 0.2) !important;
        color: #ffffff !important;
        font-weight: 600 !important;
        border-left: 3px solid #ffffff !important;
        padding-left: calc({SPACING["md"]} - 3px) !important;
    }}
    
    /* Sidebar Buttons */
    [data-testid="stSidebar"] .stButton > button {{
        background: rgba(255, 255, 255, 0.15) !important;
        border: 1px solid rgba(255, 255, 255, 0.3) !important;
        color: #ffffff !important;
        font-weight: 600 !important;
        transition: all {TRANSITIONS["fast"]} !important;
        backdrop-filter: blur(10px) !important;
    }}
    
    [data-testid="stSidebar"] .stButton > button:hover {{
        background: rgba(255, 255, 255, 0.25) !important;
        border-color: rgba(255, 255, 255, 0.5) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2) !important;
    }}
    
    /* Status Indicators in Sidebar */
    [data-testid="stSidebar"] .stSuccess {{
        background-color: rgba(76, 175, 80, 0.2) !important;
        border: 1px solid rgba(76, 175, 80, 0.4) !important;
        border-radius: {BORDER_RADIUS["medium"]} !important;
        padding: {SPACING["sm"]} !important;
        color: #c8e6c9 !important;
    }}
    
    [data-testid="stSidebar"] .stWarning {{
        background-color: rgba(255, 152, 0, 0.2) !important;
        border: 1px solid rgba(255, 152, 0, 0.4) !important;
        border-radius: {BORDER_RADIUS["medium"]} !important;
        padding: {SPACING["sm"]} !important;
        color: #ffe0b2 !important;
    }}
    
    [data-testid="stSidebar"] .stError {{
        background-color: rgba(244, 67, 54, 0.2) !important;
        border: 1px solid rgba(244, 67, 54, 0.4) !important;
        border-radius: {BORDER_RADIUS["medium"]} !important;
        padding: {SPACING["sm"]} !important;
        color: #ffcdd2 !important;
    }}
    
    /* Button Styling */
    .stButton > button {{
        width: 100%;
        border-radius: {BORDER_RADIUS["medium"]};
        border: none;
        padding: {SPACING["sm"]} {SPACING["md"]};
        font-weight: {TYPOGRAPHY["font_weight_medium"]};
        transition: all {TRANSITIONS["fast"]};
        background: linear-gradient(135deg, {COLORS["primary"]} 0%, {COLORS["primary_dark"]} 100%);
        color: {COLORS["text_inverse"]};
        box-shadow: {SHADOWS["sm"]};
        cursor: pointer;
    }}
    
    .stButton > button:hover {{
        background: linear-gradient(135deg, {COLORS["primary_dark"]} 0%, {COLORS["primary"]} 100%);
        box-shadow: {SHADOWS["lg"]};
        transform: translateY(-2px);
    }}
    
    .stButton > button:active {{
        transform: translateY(0);
        box-shadow: {SHADOWS["sm"]};
    }}
    
    /* Primary Button */
    .stButton > button[kind="primary"],
    .stButton > button[data-baseweb="button"][kind="primary"] {{
        background: linear-gradient(135deg, {COLORS["primary"]} 0%, {COLORS["primary_dark"]} 100%);
        box-shadow: 0 4px 12px rgba(31, 119, 180, 0.3);
    }}
    
    .stButton > button[kind="primary"]:hover {{
        box-shadow: 0 6px 16px rgba(31, 119, 180, 0.5);
        transform: translateY(-3px);
    }}
    
    /* Secondary Button */
    .stButton > button[kind="secondary"] {{
        background: rgba(255, 255, 255, 0.9);
        color: {COLORS["primary"]};
        border: 2px solid {COLORS["primary"]};
    }}
    
    .stButton > button[kind="secondary"]:hover {{
        background: {COLORS["primary"]};
        color: white;
        border-color: {COLORS["primary_dark"]};
    }}
    
    /* Link Button */
    a.stLinkButton {{
        text-decoration: none;
    }}
    
    /* Email Card Styling */
    .email-card {{
        background: linear-gradient(135deg, {COLORS["background"]} 0%, rgba(248, 249, 250, 0.8) 100%);
        border: 1px solid {COLORS["border"]};
        border-radius: {BORDER_RADIUS["large"]};
        padding: {SPACING["lg"]};
        margin-bottom: {SPACING["lg"]};
        box-shadow: {SHADOWS["md"]};
        transition: all {TRANSITIONS["normal"]};
        position: relative;
        overflow: hidden;
    }}
    
    .email-card::before {{
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 4px;
        height: 100%;
        background: linear-gradient(180deg, {COLORS["primary"]} 0%, {COLORS["primary_light"]} 100%);
        opacity: 0;
        transition: opacity {TRANSITIONS["fast"]};
    }}
    
    .email-card:hover {{
        box-shadow: {SHADOWS["xl"]};
        border-color: {COLORS["primary"]};
        transform: translateY(-3px) scale(1.01);
    }}
    
    .email-card:hover::before {{
        opacity: 1;
    }}
    
    .email-card.unread {{
        background: linear-gradient(135deg, {COLORS["unread"]} 0%, rgba(255, 243, 224, 0.6) 100%);
        border-left: 5px solid {COLORS["primary"]};
        font-weight: 600;
    }}
    
    .email-card.unread::before {{
        opacity: 1;
        width: 5px;
    }}
    
    .email-card.starred {{
        background: linear-gradient(135deg, {COLORS["starred"]} 0%, rgba(255, 249, 196, 0.6) 100%);
        border: 2px solid {COLORS["warning"]};
    }}
    
    /* Email Preview Tooltip */
    .email-preview-tooltip {{
        position: absolute;
        background-color: {COLORS["secondary"]};
        color: {COLORS["text_inverse"]};
        padding: {SPACING["sm"]};
        border-radius: {BORDER_RADIUS["small"]};
        font-size: {TYPOGRAPHY["font_size_small"]};
        z-index: 1000;
        max-width: 300px;
        box-shadow: {SHADOWS["xl"]};
        display: none;
    }}
    
    /* Chat Message Styling */
    .user-message {{
        background-color: {COLORS["primary"]};
        color: {COLORS["text_inverse"]};
        padding: {SPACING["md"]};
        border-radius: {BORDER_RADIUS["large"]};
        margin: {SPACING["sm"]} 0;
        text-align: right;
        max-width: 80%;
        margin-left: auto;
        box-shadow: {SHADOWS["sm"]};
    }}
    
    .assistant-message {{
        background-color: {COLORS["surface"]};
        color: {COLORS["text_primary"]};
        padding: {SPACING["md"]};
        border-radius: {BORDER_RADIUS["large"]};
        margin: {SPACING["sm"]} 0;
        text-align: left;
        max-width: 80%;
        border-left: 4px solid {COLORS["primary"]};
        box-shadow: {SHADOWS["sm"]};
    }}
    
    /* Source Citation Styling */
    .source-citation {{
        font-size: {TYPOGRAPHY["font_size_small"]};
        color: {COLORS["text_secondary"]};
        margin-top: {SPACING["sm"]};
        padding-top: {SPACING["sm"]};
        border-top: 1px solid {COLORS["border"]};
    }}
    
    /* Metric Card Styling */
    .metric-card {{
        background: linear-gradient(135deg, {COLORS["background"]} 0%, {COLORS["background_alt"]} 100%);
        border: 1px solid {COLORS["border"]};
        border-radius: {BORDER_RADIUS["large"]};
        padding: {SPACING["lg"]};
        text-align: center;
        box-shadow: {SHADOWS["md"]};
        transition: all {TRANSITIONS["normal"]};
        position: relative;
        overflow: hidden;
    }}
    
    .metric-card::before {{
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, {COLORS["primary"]} 0%, {COLORS["primary_light"]} 100%);
    }}
    
    .metric-card:hover {{
        box-shadow: {SHADOWS["lg"]};
        transform: translateY(-4px) scale(1.02);
        border-color: {COLORS["primary"]};
    }}
    
    /* Streamlit Metric Styling Enhancement */
    [data-testid="stMetric"] {{
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(248, 249, 250, 0.9) 100%);
        padding: {SPACING["md"]};
        border-radius: {BORDER_RADIUS["large"]};
        box-shadow: {SHADOWS["md"]};
        transition: all {TRANSITIONS["fast"]};
        border: 1px solid {COLORS["border"]};
    }}
    
    [data-testid="stMetric"]:hover {{
        box-shadow: {SHADOWS["lg"]};
        transform: translateY(-2px);
        border-color: {COLORS["primary"]};
    }}
    
    [data-testid="stMetric"] label {{
        font-weight: {TYPOGRAPHY["font_weight_medium"]};
        color: {COLORS["text_secondary"]};
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-size: 0.75rem;
    }}
    
    [data-testid="stMetric"] [data-testid="stMetricValue"] {{
        font-size: 2rem;
        font-weight: {TYPOGRAPHY["font_weight_bold"]};
        color: {COLORS["primary"]};
    }}
    
    /* Badge Styling */
    .badge {{
        display: inline-block;
        padding: {SPACING["xs"]} {SPACING["sm"]};
        border-radius: {BORDER_RADIUS["small"]};
        font-size: {TYPOGRAPHY["font_size_small"]};
        font-weight: {TYPOGRAPHY["font_weight_medium"]};
        background-color: {COLORS["surface"]};
        color: {COLORS["text_secondary"]};
        margin-right: {SPACING["xs"]};
    }}
    
    .badge-primary {{
        background-color: {COLORS["primary"]};
        color: {COLORS["text_inverse"]};
    }}
    
    .badge-success {{
        background-color: {COLORS["success"]};
        color: {COLORS["text_inverse"]};
    }}
    
    .badge-warning {{
        background-color: {COLORS["warning"]};
        color: {COLORS["text_inverse"]};
    }}
    
    /* Loading Spinner */
    .loading-spinner {{
        border: 3px solid {COLORS["border"]};
        border-top: 3px solid {COLORS["primary"]};
        border-radius: 50%;
        width: 40px;
        height: 40px;
        animation: spin 1s linear infinite;
        margin: {SPACING["md"]} auto;
    }}
    
    @keyframes spin {{
        0% {{ transform: rotate(0deg); }}
        100% {{ transform: rotate(360deg); }}
    }}
    
    /* Skeleton Loader */
    .skeleton {{
        background: linear-gradient(90deg, {COLORS["surface"]} 25%, {COLORS["border_light"]} 50%, {COLORS["surface"]} 75%);
        background-size: 200% 100%;
        animation: loading 1.5s infinite;
        border-radius: {BORDER_RADIUS["small"]};
        height: 20px;
        margin: {SPACING["sm"]} 0;
    }}
    
    @keyframes loading {{
        0% {{ background-position: 200% 0; }}
        100% {{ background-position: -200% 0; }}
    }}
    
    /* Progress Bar */
    .progress-bar {{
        width: 100%;
        height: 8px;
        background-color: {COLORS["border"]};
        border-radius: {BORDER_RADIUS["small"]};
        overflow: hidden;
        margin: {SPACING["sm"]} 0;
    }}
    
    .progress-bar-fill {{
        height: 100%;
        background-color: {COLORS["primary"]};
        transition: width {TRANSITIONS["normal"]};
        border-radius: {BORDER_RADIUS["small"]};
    }}
    
    /* Responsive Design */
    @media (max-width: {BREAKPOINTS["mobile"]}) {{
        .main .block-container {{
            padding-top: {SPACING["md"]};
            padding-bottom: {SPACING["md"]};
        }}
        
        h1 {{
            font-size: {TYPOGRAPHY["font_size_h2"]};
        }}
        
        .user-message,
        .assistant-message {{
            max-width: 95%;
        }}
    }}
    
    /* Accessibility Improvements */
    *:focus {{
        outline: 2px solid {COLORS["primary"]};
        outline-offset: 2px;
    }}
    
    button:focus,
    a:focus {{
        outline: 2px solid {COLORS["primary"]};
        outline-offset: 2px;
    }}
    
    /* Hide Streamlit Branding */
    #MainMenu {{ visibility: hidden; }}
    footer {{ visibility: hidden; }}
    header {{ visibility: hidden; }}
    
    /* Scrollbar Styling */
    ::-webkit-scrollbar {{
        width: 8px;
        height: 8px;
    }}
    
    ::-webkit-scrollbar-track {{
        background: {COLORS["surface"]};
    }}
    
    ::-webkit-scrollbar-thumb {{
        background: {COLORS["border"]};
        border-radius: {BORDER_RADIUS["small"]};
    }}
    
    ::-webkit-scrollbar-thumb:hover {{
        background: {COLORS["text_secondary"]};
    }}
    
    /* Animation Classes */
    .fade-in {{
        animation: fadeIn {TRANSITIONS["normal"]} ease-in;
    }}
    
    @keyframes fadeIn {{
        from {{ opacity: 0; }}
        to {{ opacity: 1; }}
    }}
    
    .slide-in {{
        animation: slideIn {TRANSITIONS["normal"]} ease-out;
    }}
    
    @keyframes slideIn {{
        from {{
            transform: translateX(-20px);
            opacity: 0;
        }}
        to {{
            transform: translateX(0);
            opacity: 1;
        }}
    }}
    
    /* Expander Styling */
    [data-testid="stExpander"] {{
        border: 1px solid {COLORS["border"]};
        border-radius: {BORDER_RADIUS["medium"]};
        background-color: {COLORS["background"]};
        box-shadow: {SHADOWS["sm"]};
        transition: all {TRANSITIONS["fast"]};
        margin-bottom: {SPACING["md"]};
    }}
    
    [data-testid="stExpander"]:hover {{
        box-shadow: {SHADOWS["md"]};
        border-color: {COLORS["primary_light"]};
    }}
    
    [data-testid="stExpander"] summary {{
        background: linear-gradient(135deg, {COLORS["surface"]} 0%, {COLORS["background_alt"]} 100%);
        padding: {SPACING["md"]};
        border-radius: {BORDER_RADIUS["medium"]};
        font-weight: {TYPOGRAPHY["font_weight_medium"]};
        color: {COLORS["text_primary"]};
        cursor: pointer;
        transition: all {TRANSITIONS["fast"]};
    }}
    
    [data-testid="stExpander"] summary:hover {{
        background: linear-gradient(135deg, {COLORS["primary_light"]} 0%, {COLORS["primary"]} 100%);
        color: white;
    }}
    
    /* Input Fields */
    .stTextInput > div > div > input,
    .stTextArea textarea,
    .stSelectbox select {{
        border: 2px solid {COLORS["border"]};
        border-radius: {BORDER_RADIUS["medium"]};
        padding: {SPACING["sm"]} {SPACING["md"]};
        transition: all {TRANSITIONS["fast"]};
        background-color: {COLORS["background"]};
    }}
    
    .stTextInput > div > div > input:focus,
    .stTextArea textarea:focus,
    .stSelectbox select:focus {{
        border-color: {COLORS["primary"]};
        box-shadow: 0 0 0 3px rgba(31, 119, 180, 0.1);
        outline: none;
    }}
    
    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {{
        gap: {SPACING["sm"]};
        background-color: transparent;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background: linear-gradient(135deg, {COLORS["surface"]} 0%, {COLORS["background_alt"]} 100%);
        border-radius: {BORDER_RADIUS["medium"]} {BORDER_RADIUS["medium"]} 0 0;
        padding: {SPACING["sm"]} {SPACING["lg"]};
        font-weight: {TYPOGRAPHY["font_weight_medium"]};
        border: 2px solid {COLORS["border"]};
        border-bottom: none;
        transition: all {TRANSITIONS["fast"]};
    }}
    
    .stTabs [data-baseweb="tab"]:hover {{
        background: linear-gradient(135deg, {COLORS["primary_light"]} 0%, {COLORS["primary"]} 100%);
        color: white;
        transform: translateY(-2px);
    }}
    
    .stTabs [data-baseweb="tab"][aria-selected="true"] {{
        background: linear-gradient(135deg, {COLORS["primary"]} 0%, {COLORS["primary_dark"]} 100%);
        color: white;
        border-color: {COLORS["primary"]};
    }}
    
    /* Divider Styling */
    hr {{
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent 0%, {COLORS["primary"]} 50%, transparent 100%);
        margin: {SPACING["xl"]} 0;
    }}
    
    /* Link Styling */
    a {{
        color: {COLORS["primary"]};
        text-decoration: none;
        font-weight: {TYPOGRAPHY["font_weight_medium"]};
        transition: all {TRANSITIONS["fast"]};
    }}
    
    a:hover {{
        color: {COLORS["primary_dark"]};
        text-decoration: underline;
    }}
    
    /* Plotly Chart Container */
    .js-plotly-plot {{
        border-radius: {BORDER_RADIUS["medium"]};
        box-shadow: {SHADOWS["md"]};
        background-color: {COLORS["background"]};
        padding: {SPACING["sm"]};
    }}
    </style>
    """


def apply_custom_css() -> None:
    """Apply custom CSS styling to the Streamlit app."""
    st.markdown(get_base_css(), unsafe_allow_html=True)


def get_color(color_name: str) -> str:
    """
    Get a color value by name.
    
    Args:
        color_name: Name of the color from COLORS dictionary
        
    Returns:
        Color hex value
        
    Raises:
        KeyError: If color_name is not found
    """
    if color_name not in COLORS:
        raise KeyError(f"Color '{color_name}' not found. Available colors: {list(COLORS.keys())}")
    return COLORS[color_name]


def get_theme_config() -> Dict[str, Any]:
    """
    Get Streamlit theme configuration.
    
    Returns:
        Dictionary with theme configuration
    """
    return {
        "primaryColor": COLORS["primary"],
        "backgroundColor": COLORS["background"],
        "secondaryBackgroundColor": COLORS["surface"],
        "textColor": COLORS["text_primary"],
        "font": TYPOGRAPHY["font_family"].split(",")[0].strip(),
    }
