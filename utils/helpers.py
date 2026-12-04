"""Shared UI and formatting helpers for GeoSiaga."""

from pathlib import Path
import base64
import streamlit as st

import config


def format_int(value: int | float) -> str:
    """Format an integer with Indonesian thousand separators (dot)."""
    try:
        return f"{int(round(value)):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "0"


def inject_custom_css() -> None:
    """Load and inject custom CSS from assets/style.css."""
    css_path = Path(config.STYLE_PATH)
    if css_path.exists():
        css = css_path.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def _get_image_base64(image_path: Path) -> str | None:
    """Return base64-encoded string if the image file exists."""
    if image_path.exists():
        return base64.b64encode(image_path.read_bytes()).decode("utf-8")
    return None


def _get_logo_base64() -> str | None:
    """Return base64-encoded GeoSiaga logo string if assets/logo.png exists."""
    return _get_image_base64(Path(config.LOGO_PATH))


def render_sidebar_brand() -> None:
    """Render the GeoSiaga brand header and metadata footer in the sidebar."""
    logo_b64 = _get_logo_base64()
    logo_html = (
        f'<img src="data:image/png;base64,{logo_b64}" '
        f'style="width:42px;height:42px;border-radius:10px;margin-right:10px;" />'
        if logo_b64
        else ""
    )
    with st.sidebar:
        st.markdown(
            f"""
            <div class="sidebar-brand">
                <div style="display:flex;align-items:center;">
                    {logo_html}
                    <div>
                        <div class="sidebar-brand-title">{config.APP_NAME}</div>
                        <div class="sidebar-brand-tagline">{config.APP_TAGLINE}</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_sidebar_footer(total_rows: int | None = None, period_str: str = "") -> None:
    """Render dataset status summary at the bottom of the sidebar."""
    with st.sidebar:
        info_lines = ["<strong>Platform:</strong> Disaster Intelligence"]
        if total_rows is not None:
            info_lines.append(f"<strong>Dataset Aktif:</strong> {format_int(total_rows)} baris")
        if period_str:
            info_lines.append(f"<strong>Periode:</strong> {period_str}")
        st.markdown(
            f'<div class="sidebar-footer">{"<br>".join(info_lines)}</div>',
            unsafe_allow_html=True,
        )


def render_academic_identity_html() -> str:
    """Return reusable HTML block for UTI logo, course name, and group members."""
    uti_b64 = _get_image_base64(Path(config.UTI_LOGO_PATH))
    logo_html = (
        f'<div class="academic-logo-wrap">'
        f'<img src="data:image/png;base64,{uti_b64}" alt="Logo Universitas Teknokrat Indonesia" class="academic-logo" />'
        f"</div>"
        if uti_b64
        else ""
    )
    members_html = "".join(
        f'<div class="academic-member">'
        f'<span class="member-idx">{idx}.</span> '
        f'<span class="member-name">{name}</span> '
        f'<span class="member-npm">&mdash; {npm}</span>'
        f"</div>"
        for idx, (name, npm) in enumerate(config.GROUP_MEMBERS, start=1)
    )
    return (
        f'<div class="page-header-right">'
        f"{logo_html}"
        f'<div class="academic-course">{config.COURSE_NAME}</div>'
        f'<div class="academic-divider"></div>'
        f'<div class="academic-members">{members_html}</div>'
        f"</div>"
    )


def render_page_header(title: str, subtitle: str, badge: str | None = None) -> None:
    """Render a consistent two-column Navy-to-Blue gradient page header."""
    badge_html = f'<div class="badge-period">{badge}</div>' if badge else ""
    identity_html = render_academic_identity_html()
    st.markdown(
        f"""
        <div class="page-header">
            <div class="page-header-grid">
                <div class="page-header-left">
                    <h1>{title}</h1>
                    <p>{subtitle}</p>
                    {badge_html}
                </div>
                {identity_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label: str,
    value: str,
    sub: str = "",
    accent: str = "blue",
) -> None:
    """Render a styled KPI card inside the current column."""
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    st.markdown(
        f"""
        <div class="kpi-card kpi-accent-{accent}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def setup_page(page_title: str, layout: str = "wide") -> None:
    """Common page setup: page config, CSS injection, and sidebar branding."""
    st.set_page_config(
        page_title=f"{page_title} | {config.APP_NAME}",
        page_icon=str(config.LOGO_PATH) if Path(config.LOGO_PATH).exists() else None,
        layout=layout,
        initial_sidebar_state="expanded",
    )
    inject_custom_css()
    render_sidebar_brand()
