"""Lightweight Lucide-style inline SVG icons and custom SaaS illustrations."""

from __future__ import annotations

_ICON_PATHS: dict[str, str] = {
    "briefcase": (
        '<rect width="20" height="14" x="2" y="7" rx="2" ry="2"/>'
        '<path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>'
    ),
    "home": (
        '<path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>'
        '<polyline points="9 22 9 12 15 12 15 22"/>'
    ),
    "search": (
        '<circle cx="11" cy="11" r="8"/>'
        '<path d="m21 21-4.3-4.3"/>'
    ),
    "bookmark": '<path d="m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16z"/>',
    "file-text": (
        '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/>'
        '<path d="M14 2v4a2 2 0 0 0 2 2h4"/>'
        '<path d="M10 9H8"/>'
        '<path d="M16 13H8"/>'
        '<path d="M16 17H8"/>'
    ),
    "upload": (
        '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>'
        '<polyline points="17 8 12 3 7 8"/>'
        '<line x1="12" x2="12" y1="3" y2="15"/>'
    ),
    "upload-cloud": (
        '<path d="M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242"/>'
        '<path d="M12 12v9"/>'
        '<path d="m16 16-4-4-4 4"/>'
    ),
    "sliders": (
        '<line x1="4" x2="4" y1="21" y2="14"/>'
        '<line x1="4" x2="4" y1="10" y2="3"/>'
        '<line x1="12" x2="12" y1="21" y2="12"/>'
        '<line x1="12" x2="12" y1="8" y2="3"/>'
        '<line x1="20" x2="20" y1="21" y2="16"/>'
        '<line x1="20" x2="20" y1="12" y2="3"/>'
        '<line x1="2" x2="6" y1="14" y2="14"/>'
        '<line x1="10" x2="14" y1="8" y2="8"/>'
        '<line x1="18" x2="22" y1="16" y2="16"/>'
    ),
    "sparkles": (
        '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>'
    ),
    "map-pin": (
        '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/>'
        '<circle cx="12" cy="10" r="3"/>'
    ),
    "user": (
        '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/>'
        '<circle cx="12" cy="7" r="4"/>'
    ),
    "bar-chart": (
        '<line x1="12" x2="12" y1="20" y2="10"/>'
        '<line x1="18" x2="18" y1="20" y2="4"/>'
        '<line x1="6" x2="6" y1="20" y2="16"/>'
    ),
    "clock": (
        '<circle cx="12" cy="12" r="10"/>'
        '<polyline points="12 6 12 12 16 14"/>'
    ),
    "info": (
        '<circle cx="12" cy="12" r="10"/>'
        '<path d="M12 16v-4"/>'
        '<path d="M12 8h.01"/>'
    ),
    "alert-circle": (
        '<circle cx="12" cy="12" r="10"/>'
        '<line x1="12" x2="12" y1="8" y2="12"/>'
        '<line x1="12" x2="12.01" y1="16" y2="16"/>'
    ),
    "check-circle": (
        '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>'
        '<path d="m9 11 3 3L22 4"/>'
    ),
    "inbox": (
        '<polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/>'
        '<path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>'
    ),
}


def lucide_svg(name: str, size: int = 18) -> str:
    """Return an inline Lucide-compatible SVG icon string."""
    paths = _ICON_PATHS.get(name, _ICON_PATHS["info"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        f"{paths}</svg>"
    )


def hero_laptop_svg() -> str:
    """Return a clean lavender/purple laptop job-search SVG illustration."""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="210" height="128" viewBox="0 0 210 128" fill="none" aria-hidden="true">'
        '<rect x="28" y="12" width="144" height="92" rx="10" fill="#FFFFFF" stroke="#6C3CF0" stroke-width="2.5"/>'
        '<rect x="38" y="22" width="124" height="72" rx="6" fill="#F5F2FE"/>'
        '<rect x="74" y="42" width="52" height="36" rx="6" fill="#6C3CF0"/>'
        '<path d="M90 42V37a4 4 0 0 1 4-4h12a4 4 0 0 1 4 4v5" stroke="#6C3CF0" stroke-width="2.5"/>'
        '<rect x="95" y="54" width="10" height="6" rx="2" fill="#FFFFFF"/>'
        '<circle cx="164" cy="36" r="18" fill="#EFE9FD" stroke="#6C3CF0" stroke-width="2.5"/>'
        '<line x1="177" y1="49" x2="192" y2="64" stroke="#6C3CF0" stroke-width="4" stroke-linecap="round"/>'
        '<path d="M12 108h176l8 10H4l8-10Z" fill="#DDD5FA" stroke="#6C3CF0" stroke-width="2"/>'
        '</svg>'
    )


def about_target_svg() -> str:
    """Return a compact purple target & briefcase SVG for the About section."""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="88" height="72" viewBox="0 0 88 72" fill="none" aria-hidden="true">'
        '<circle cx="52" cy="32" r="24" fill="#EFE9FD" stroke="#A78BFA" stroke-width="2"/>'
        '<circle cx="52" cy="32" r="15" fill="#FFFFFF" stroke="#6C3CF0" stroke-width="2"/>'
        '<circle cx="52" cy="32" r="6" fill="#6C3CF0"/>'
        '<rect x="12" y="34" width="38" height="28" rx="6" fill="#3B2F6B"/>'
        '<path d="M24 34v-4a3 3 0 0 1 3-3h8a3 3 0 0 1 3 3v4" stroke="#3B2F6B" stroke-width="2.5"/>'
        '<rect x="28" y="44" width="6" height="4" rx="1" fill="#EFE9FD"/>'
        '</svg>'
    )
