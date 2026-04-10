"""Static configuration for tracked portfolios and profile handles."""

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class Portfolio:
    name: str
    handles: Dict[str, str]


PORTFOLIOS: List[Portfolio] = [
    Portfolio(
        name="DOTTEQ Communications",
        handles={
            "linkedin": "dotteq-communications-ltd",
            "instagram": "dotteqcommunications",
            "tiktok": "dotteqcommunications",
            "x": "dotteqcommunications",
            "facebook": "dotteqcommunications",
        },
    ),
    Portfolio(
        name="JEC (Jet Exclusive Concierge)",
        handles={
            "linkedin": "jetexclusiveltd",
            "instagram": "jetexclusiveconcierge",
            "tiktok": "jetexclusiveconcierge",
            "x": "jetexclusiveltd",
            "facebook": "jetexclusiveltd",
        },
    ),
    Portfolio(
        name="Unedited Plug",
        handles={
            "linkedin": "UneditedPlug",
            "instagram": "uneditedplug",
            "x": "UneditedPlug",
            "facebook": "UneditedPlug",
        },
    ),
    Portfolio(
        name="WayGenie",
        handles={
            "linkedin": "waygenie-app",
            "instagram": "Waygenie.app",
            "x": "Waygenie.app",
            "facebook": "Waygenie.app",
        },
    ),
    Portfolio(
        name="Unedited Daily",
        handles={
            "instagram": "Unedited_daily",
            "x": "Unedited_daily",
        },
    ),
    Portfolio(
        name="Quadri Aminu",
        handles={
            "instagram": "quadamin",
            "linkedin": "aminu-quadri",
        },
    ),
]


PLATFORM_BASE_URLS: Dict[str, str] = {
    "linkedin": "https://www.linkedin.com/company/{handle}/",
    "instagram": "https://www.instagram.com/{handle}/",
    "tiktok": "https://www.tiktok.com/@{handle}",
    "x": "https://x.com/{handle}",
    "facebook": "https://www.facebook.com/{handle}",
}


def profile_url(platform: str, handle: str) -> str:
    return PLATFORM_BASE_URLS[platform].format(handle=handle)
