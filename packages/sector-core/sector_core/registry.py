"""Registry describing each content table: its model, knowledge-graph prefix/type and public route.

A new sector reuses this registry unchanged; a new *kind* of content is one entry here plus one YAML file.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from . import models as m


@dataclass(frozen=True)
class ContentType:
    table: str
    model: type
    prefix: str
    node_type: str          # knowledge-graph entity type
    label: str              # human label (singular)
    route: str              # public route template, {slug} substituted
    columns: tuple[str, ...] = ()        # top-level YAML fields stored as real columns
    extras: tuple[str, ...] = ()         # top-level YAML fields stored in `extra`
    children: tuple[str, ...] = field(default=())  # nested collections handled by the loader

    def route_for(self, record: Any) -> str:
        if self.table == "guidance_topics":
            base = {"physical-security": "/physical-security", "emergency-preparedness": "/emergency", "resilience": "/resilience"}
            return f"{base.get(record.module, '/resilience')}/{record.slug}"
        return self.route.format(slug=record.slug)


CONTENT_TYPES: dict[str, ContentType] = {c.table: c for c in [
    ContentType("segments", m.Segment, "segment", "IndustrySubsector", "Technology segment", "/segments/{slug}", extras=("naics",)),
    ContentType("it_components", m.ItComponent, "component", "Technology", "Catalog component", "/catalog/{slug}", columns=("domain",)),
    ContentType("technologies", m.Technology, "technology", "EmergingTechnology", "Emerging technology", "/emerging-tech/{slug}"),
    ContentType("ontology_classes", m.OntologyClass, "ontology", "OntologyClass", "Ontology class", "/ontologies/{slug}",
                columns=("iri", "ontology"), extras=("parent",)),
    ContentType("workforce_roles", m.WorkforceRole, "role", "Occupation", "Occupation", "/workforce/{slug}", columns=("soc_code", "soc_title")),
    ContentType("service_blueprints", m.ServiceBlueprint, "service", "ServiceBlueprint", "Service blueprint", "/services/{slug}", columns=("diagram",)),
    ContentType("threat_categories", m.ThreatCategory, "threat", "ThreatCategory", "Threat category", "/cyber/{slug}"),
    ContentType("security_controls", m.SecurityControl, "control", "SecurityControl", "Security control", "/cyber-defense/{slug}"),
    ContentType("reliability_practices", m.ReliabilityPractice, "reliability", "ReliabilityPractice", "Reliability practice", "/reliability/{slug}"),
    ContentType("guidance_topics", m.GuidanceTopic, "guidance", "ResilienceGuidance", "Guidance topic", "/resilience/{slug}", columns=("module",)),
    ContentType("facility_types", m.FacilityType, "facility", "FacilityType", "Facility type", "/facilities/{slug}"),
    ContentType("regulatory_documents", m.RegulatoryDocument, "regulation", "Regulation", "Regulation or standard", "/regulations/{slug}",
                columns=("issuing_authority", "jurisdiction", "doc_type", "publication_date", "revision_date", "effective_date", "legal_status", "official_url"),
                children=("versions",)),
    ContentType("incidents", m.Incident, "incident", "Incident", "Incident", "/incidents/{slug}",
                columns=("date", "incident_category", "investigation_status", "official_url"), children=("lessons",)),
    ContentType("materials", m.Material, "material", "CriticalInput", "Critical input", "/critical-inputs/{slug}"),
    ContentType("organizations", m.Organization, "org", "Organization", "Organization", "/organizations/{slug}",
                columns=("website", "hq_country", "org_type"), extras=("parent",)),
    ContentType("industry_categories", m.IndustryCategory, "category", "Industry", "Ecosystem category", "/ecosystem/{slug}", children=("crosswalk",)),
    ContentType("learning_courses", m.LearningCourse, "course", "LearningModule", "Course", "/academy/{slug}",
                columns=("level",), children=("modules", "quiz")),
    ContentType("simulation_models", m.SimulationModel, "simulation", "LearningModule", "Simulation model", "/simulation?model={slug}"),
    ContentType("assessment_templates", m.AssessmentTemplate, "assessment", "LearningModule", "Assessment template", "/assessment"),
    ContentType("organization_categories", m.OrganizationCategory, "orgcat", "Organization", "Organization category", "/organizations?type={slug}"),
]}

PREFIX_TO_TYPE: dict[str, ContentType] = {c.prefix: c for c in CONTENT_TYPES.values()}

REL_TYPES = (
    "BELONGS_TO", "CLASSIFIED_AS", "USED_IN", "PRODUCES_CATEGORY", "DEPENDS_ON_CATEGORY", "SUPPLIES_CATEGORY",
    "RELATED_TO", "REGULATED_BY", "GUIDED_BY", "PROTECTED_BY", "MITIGATED_BY", "ASSOCIATED_WITH", "REPORTED_BY",
    "STUDIED_IN", "DOCUMENTED_IN", "LOCATED_IN_REGION",
)

ENTITY_TYPES = (
    "CriticalInfrastructureSector", "Industry", "IndustrySubsector", "Technology", "EmergingTechnology", "OntologyClass",
    "Occupation", "ServiceBlueprint", "CriticalInput", "FacilityType", "Organization", "GeographicRegion",
    "EconomicIndicator", "Dataset", "Regulation", "Standard", "ThreatCategory", "SecurityControl", "ReliabilityPractice",
    "ResilienceGuidance",
    "Incident", "ResearchPaper", "LearningModule", "Source", "Observation",
)


def parse_related(entry: str) -> tuple[str, str]:
    """'GUIDED_BY regulation:nist-csf-2' -> ('GUIDED_BY', 'regulation:nist-csf-2')."""
    parts = entry.strip().split(None, 1)
    if len(parts) == 2 and parts[0] in REL_TYPES:
        return parts[0], parts[1].strip()
    return "RELATED_TO", entry.strip()
