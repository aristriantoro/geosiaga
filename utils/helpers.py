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
    """Render the GeoSiaga brand header in the sidebar (fallback if opened)."""
    logo_b64 = _get_logo_base64()
    logo_html = (
        f'<img src="data:image/png;base64,{logo_b64}" '
        f'style="width:38px;height:38px;border-radius:10px;margin-right:10px;" />'
        if logo_b64
        else ""
    )
    with st.sidebar:
        st.markdown(
            f"""
            <div style="padding:0.5rem 0.25rem 0.9rem 0.25rem;border-bottom:1px solid rgba(255,255,255,0.12);margin-bottom:0.75rem;">
                <div style="display:flex;align-items:center;">
                    {logo_html}
                    <div>
                        <div style="font-size:1.25rem;font-weight:800;color:#FFFFFF;">{config.APP_NAME}</div>
                        <div style="font-size:0.7rem;font-weight:700;color:#F59E0B;letter-spacing:0.06em;">{config.APP_TAGLINE}</div>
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
            f'<div style="margin-top:1rem;padding:0.75rem;border-radius:10px;background:rgba(255,255,255,0.06);font-size:0.78rem;line-height:1.5;">{"<br>".join(info_lines)}</div>',
            unsafe_allow_html=True,
        )


def render_academic_identity_html() -> str:
    """Return reusable glassmorphic HTML card for UTI logo, course name, and group members."""
    uti_b64 = _get_image_base64(Path(config.UTI_LOGO_PATH))
    logo_html = (
        f'<img src="data:image/png;base64,{uti_b64}" alt="Logo Universitas Teknokrat Indonesia" class="academic-logo" />'
        if uti_b64
        else ""
    )
    members_html = "".join(
        f'<div class="academic-member">'
        f'<span><span class="member-idx">{idx}.</span>{name}</span>'
        f'<span class="member-npm">{npm}</span>'
        f"</div>"
        for idx, (name, npm) in enumerate(config.GROUP_MEMBERS, start=1)
    )
    return (
        f'<div class="hero-banner-right">'
        f'<div class="academic-header-row">'
        f"{logo_html}"
        f"<div>"
        f'<div class="academic-kicker">Tim Pengembang Akademik</div>'
        f'<div class="academic-course">{config.COURSE_NAME}</div>'
        f"</div>"
        f"</div>"
        f'<div class="academic-members">{members_html}</div>'
        f"</div>"
    )


def render_page_header(
    title: str,
    subtitle: str,
    badge: str | None = None,
    secondary_badge: str | None = None,
    mini_stats: list[tuple[str, str, str]] | None = None,
) -> None:
    """Render the Disaster Intelligence Hero Banner with photo background and team card."""
    badges_html = ""
    if badge or secondary_badge:
        parts = []
        if badge:
            parts.append(f'<span class="badge-amber">{badge}</span>')
        if secondary_badge:
            parts.append(f'<span class="badge-glass">{secondary_badge}</span>')
        badges_html = f'<div class="hero-badges">{"".join(parts)}</div>'

    mini_html = ""
    if mini_stats:
        pills = "".join(
            f'<div class="hero-mini-pill">'
            f'<span class="mini-lbl">{lbl}</span>'
            f'<span class="mini-val">{val}</span>'
            f'<span style="font-size:0.68rem;color:#CBD5E1;">{sub}</span>'
            f"</div>"
            for lbl, val, sub in mini_stats
        )
        mini_html = f'<div class="hero-mini-stats">{pills}</div>'

    identity_html = render_academic_identity_html()
    st.markdown(
        f"""
        <div class="hero-banner" style="background-image: url('{config.HERO_BG_URL}');">
            <div class="hero-banner-overlay">
                <div class="hero-grid">
                    <div class="hero-left">
                        {badges_html}
                        <h1>{title}</h1>
                        <p class="hero-banner-sub">{subtitle}</p>
                        {mini_html}
                    </div>
                    {identity_html}
                </div>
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


def render_footer(period_str: str) -> None:
    """Render the GeoSiaga dark navy footer."""
    st.markdown(
        f"""
        <div class="geosiaga-footer">
            <div>
                <strong>GeoSiaga Disaster Intelligence Platform</strong> &bull;
                Klasifikasi Bencana Sumatra (Decision Tree, Random Forest, Naive Bayes)
            </div>
            <div class="footer-mono">
                {config.COURSE_NAME} &bull; {period_str}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
