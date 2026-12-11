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
    """Load and inject custom CSS from assets/style.css using st.html."""
    css_path = Path(config.STYLE_PATH)
    if css_path.exists():
        css = css_path.read_text(encoding="utf-8")
        st.html(f"<style>{css}</style>")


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


@st.cache_data(show_spinner=False)
def _get_hero_bg_data_uri() -> str:
    """Return data URI for local assets/hero_sumatra.jpg or fallback URL."""
    hero_path = Path(config.HERO_IMAGE_PATH)
    if hero_path.exists():
        b64 = base64.b64encode(hero_path.read_bytes()).decode("utf-8")
        return f"data:image/jpeg;base64,{b64}"
    return config.HERO_BG_URL


def render_academic_identity_html() -> str:
    """Return reusable team strip HTML with member pills."""
    members_html = "".join(
        f'<span class="hero-member-pill">'
        f'<span class="member-idx">{idx}.</span>'
        f"<span>{name}</span>"
        f'<span class="member-npm">({npm})</span>'
        f"</span>"
        for idx, (name, npm) in enumerate(config.GROUP_MEMBERS, start=1)
    )
    return f'<div class="hero-team-strip">{members_html}</div>'


def render_page_header(
    title: str,
    subtitle: str,
    badge: str | None = None,
    secondary_badge: str | None = None,
    mini_stats: list[tuple[str, str, str]] | None = None,
) -> None:
    """Render the centered BeachFinder-inspired Hero Banner with local Sumatra landscape photo."""
    bg_uri = _get_hero_bg_data_uri()
    uti_b64 = _get_image_base64(Path(config.UTI_LOGO_PATH))
    uti_img = (
        f'<img src="data:image/png;base64,{uti_b64}" alt="Logo Universitas Teknokrat Indonesia" class="academic-logo" />'
        if uti_b64
        else ""
    )

    left_pill = badge or "GeoSiaga Sumatra"
    topbar_html = (
        f'<div class="hero-topbar">'
        f'<div class="hero-top-pill">{left_pill}</div>'
        f'<div class="hero-uti-pill">{uti_img}<span>{config.COURSE_NAME}</span></div>'
        f"</div>"
    )

    ctx_parts = ['<span class="badge-glass">GeoSiaga Indonesia &bull; 10 Provinsi Sumatra</span>']
    if secondary_badge:
        ctx_parts.append(f'<span class="badge-amber">{secondary_badge}</span>')
    ctx_html = f'<div class="hero-context-row">{"".join(ctx_parts)}</div>'

    # Highlight key words in title cleanly
    styled_title = title
    if "Intelligence" in styled_title:
        styled_title = styled_title.replace(
            "Intelligence", '<span class="hero-hl-cyan">Intelligence</span>'
        )
    if "Sumatra" in styled_title:
        styled_title = styled_title.replace(
            "Sumatra", '<span class="hero-hl-amber">Sumatra</span>'
        )

    cards_html = ""
    if mini_stats:
        cards = "".join(
            f'<div class="hero-feature-card">'
            f'<div class="hero-feature-title">{lbl}</div>'
            f'<div class="hero-feature-val">{val}</div>'
            f'<div class="hero-feature-sub">{sub}</div>'
            f"</div>"
            for lbl, val, sub in mini_stats
        )
        cards_html = f'<div class="hero-feature-grid">{cards}</div>'

    team_html = render_academic_identity_html()

    html_block = (
        f'<div class="hero-banner" style="background-image: url(\'{bg_uri}\');">'
        f'<div class="hero-banner-overlay">'
        f"{topbar_html}"
        f'<div class="hero-center">'
        f"{ctx_html}"
        f"<h1>{styled_title}</h1>"
        f'<p class="hero-banner-sub">{subtitle}</p>'
        f"{cards_html}"
        f"{team_html}"
        f"</div>"
        f"</div>"
        f"</div>"
    )
    st.html(html_block)


def render_category_filter_pills(key: str, categories: list[str]) -> list[str]:
    """
    Render a rounded pill bar with disaster category icons (matching reference UI).

    Returns a list of selected disaster names (empty list means 'Semua Bencana').
    """
    all_label = "Semua Bencana"
    display_map = {
        cat: f"{config.DISASTER_ICONS.get(cat, '📍')} {cat}"
        for cat in categories
    }
    options = [all_label] + list(display_map.keys())

    def _fmt(opt: str) -> str:
        return all_label if opt == all_label else display_map.get(opt, opt)

    st.markdown(
        '<div style="font-size:0.74rem;font-weight:800;letter-spacing:0.05em;color:#475569;margin-bottom:0.15rem;">'
        "🏷️ FILTER KATEGORI BENCANA:"
        "</div>",
        unsafe_allow_html=True,
    )
    selected = st.pills(
        "Filter Kategori Bencana",
        options=options,
        default=all_label,
        selection_mode="single",
        format_func=_fmt,
        key=key,
        label_visibility="collapsed",
    )
    if not selected or selected == all_label:
        return []
    return [selected]


def render_kpi_card(
    label: str,
    value: str,
    sub: str = "",
    accent: str = "blue",
    icon: str = "",
) -> None:
    """Render a styled KPI card inside the current column."""
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    icon_prefix = f"{icon} " if icon else ""
    st.html(
        f"""
        <div class="kpi-card kpi-accent-{accent}">
            <div class="kpi-label">{icon_prefix}{label}</div>
            <div class="kpi-value">{value}</div>
            {sub_html}
        </div>
        """
    )


def render_footer(period_str: str) -> None:
    """Render the GeoSiaga dark navy footer."""
    st.html(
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
        """
    )
