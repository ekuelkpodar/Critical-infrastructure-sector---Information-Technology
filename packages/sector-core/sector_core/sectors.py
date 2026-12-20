"""The 16 U.S. critical infrastructure sectors and the per-sector configuration object.

Adding a sector to the platform means: add a SectorConfig, add seed files under data/seeds/<sector>/,
and (optionally) sector-specific adapters. Models, API routers and UI shells are shared.
"""
from __future__ import annotations

from dataclasses import dataclass

# (slug, name, Sector Risk Management Agency) as listed by CISA.
SECTORS: list[tuple[str, str, str]] = [
    ("chemical", "Chemical", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("commercial-facilities", "Commercial Facilities", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("communications", "Communications", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("critical-manufacturing", "Critical Manufacturing", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("dams", "Dams", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("defense-industrial-base", "Defense Industrial Base", "Department of Defense"),
    ("emergency-services", "Emergency Services", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("energy", "Energy", "Department of Energy"),
    ("financial-services", "Financial Services", "Department of the Treasury"),
    ("food-and-agriculture", "Food and Agriculture", "Department of Agriculture and Department of Health and Human Services"),
    ("government-services-and-facilities", "Government Services and Facilities", "General Services Administration and Federal Protective Service (DHS)"),
    ("healthcare-and-public-health", "Healthcare and Public Health", "Department of Health and Human Services"),
    ("information-technology", "Information Technology", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("nuclear", "Nuclear Reactors, Materials, and Waste", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("transportation-systems", "Transportation Systems", "Department of Homeland Security and Department of Transportation"),
    ("water-and-wastewater", "Water and Wastewater Systems", "Environmental Protection Agency"),
]


@dataclass(frozen=True)
class SectorConfig:
    slug: str
    name: str
    number: int
    classification_roots: tuple[str, ...]   # roots in the statistical classification (NAICS)
    description: str


INFORMATION_TECHNOLOGY = SectorConfig(
    slug="information-technology",
    name="Information Technology",
    number=13,
    classification_roots=("334", "513", "518", "519", "5415"),
    description=(
        "The Information Technology Sector produces and provides the hardware, software, services and systems "
        "that the economy, government and every other critical infrastructure sector depend on, and the "
        "Internet-based functions (naming, routing, identity, hosting, content delivery) that connect them. "
        "Computer and electronic product manufacturing (NAICS 334), software publishers (513210), computing "
        "infrastructure and data processing (518), other information services (519) and computer systems design "
        "(5415) are its main statistical footprint, but the critical infrastructure sector is a set of functions "
        "and is broader than any group of industry codes."
    ),
)

SECTOR_CONFIGS: dict[str, SectorConfig] = {INFORMATION_TECHNOLOGY.slug: INFORMATION_TECHNOLOGY}

# Sector numbers used by the Applied Insight 16-sector programme (alphabetical CISA order). Every sector atlas
# uses these numbers in its platform manifest so a unified platform can federate them.
SECTOR_NUMBERS: dict[str, int] = {slug: i for i, (slug, _, _) in enumerate(SECTORS, start=1)}
