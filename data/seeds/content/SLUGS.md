# Canonical knowledge-graph keys

Every `related` entry, `threats_addressed` item and cross-reference in the content files must use a key
from this list. Each file creates exactly the slugs listed under its prefix. Adding a slug means adding
it here first.

## segment: (segments.yaml)
hardware, semiconductors, cloud-computing, software-engineering, digital-infrastructure, databases,
ai-infrastructure, enterprise-architecture

## industry: (taxonomy.yaml, NAICS 2022 codes)
334, 3341, 33411, 334111, 334112, 334118, 3342, 334210, 334220, 334290, 3344, 334413, 334412, 334418,
3345, 3346, 513, 5132, 513210, 518, 5182, 518210, 519, 5192, 519290, 5415, 54151, 541511, 541512,
541513, 541519

## category: (ecosystem.yaml)
semiconductor-design, semiconductor-fabrication, electronics-manufacturing, computer-hardware-makers,
software-publishers, cloud-and-hosting-providers, data-center-operators, internet-infrastructure-operators,
it-services-and-consulting, managed-service-providers, cybersecurity-providers, open-source-communities,
ai-platform-providers, technology-distribution

## component: (components.yaml; `domain` = segment slug)
- hardware: processors-cpus, memory-dram, storage-devices, servers, network-switches-routers,
  firmware-uefi, hardware-security-modules, trusted-platform-modules
- semiconductors: logic-chips, memory-chips, analog-and-power-chips, electronic-design-automation,
  wafer-fabrication, photolithography, advanced-packaging, semiconductor-ip-cores
- cloud-computing: infrastructure-as-a-service, platform-as-a-service, software-as-a-service,
  hypervisors-virtualization, containers, kubernetes, serverless-functions, object-storage
- software-engineering: version-control, ci-cd-pipelines, software-bill-of-materials,
  open-source-dependencies, application-programming-interfaces, microservices, infrastructure-as-code,
  observability-tooling
- digital-infrastructure: domain-name-system, bgp-routing, ip-address-registries, content-delivery-networks,
  submarine-cables, public-key-infrastructure, network-time-synchronization, email-infrastructure
- databases: relational-databases, nosql-databases, data-warehouses, data-lakes, backup-and-replication,
  caching-layers, stream-processing, database-encryption
- ai-infrastructure: gpu-accelerators, ai-training-clusters, model-serving, vector-databases,
  ml-pipelines, high-speed-interconnects, ai-model-supply-chain, ai-evaluation-and-governance-tooling
- enterprise-architecture: architecture-frameworks, business-capability-maps, reference-architectures,
  zero-trust-architecture, enterprise-integration, identity-and-access-management,
  it-service-management, configuration-management-database

## technology: (technologies.yaml; all category "Emerging technologies")
quantum-computing, post-quantum-cryptography, edge-computing, confidential-computing, generative-ai,
ai-agents, chiplets, silicon-photonics, software-defined-networking, secure-access-service-edge,
passkeys, memory-safe-languages, digital-twins, liquid-cooling, sovereign-cloud, neuromorphic-computing

## ontology: (ontologies.yaml)
cloud-computing-concept, essential-characteristic, on-demand-self-service, broad-network-access,
resource-pooling, rapid-elasticity, measured-service, service-model, onto-iaas, onto-paas, onto-saas,
onto-faas, deployment-model, public-cloud, private-cloud, community-cloud, hybrid-cloud, cloud-actor,
cloud-consumer, cloud-provider, cloud-auditor, cloud-broker, cloud-carrier, shared-responsibility,
cloud-resource, compute-resource, storage-resource, network-resource, region, availability-zone,
tenant, workload, cloud-identity, cloud-policy, service-level-agreement, data-residency

## role: (workforce.yaml; soc_code in brackets)
software-developers [15-1252], software-quality-assurance-analysts-and-testers [15-1253],
web-developers [15-1254], web-and-digital-interface-designers [15-1255], computer-programmers [15-1251],
information-security-analysts [15-1212], computer-systems-analysts [15-1211],
computer-and-information-research-scientists [15-1221], computer-network-architects [15-1241],
network-and-computer-systems-administrators [15-1244], database-administrators [15-1242],
database-architects [15-1243], computer-network-support-specialists [15-1231],
computer-user-support-specialists [15-1232], computer-and-information-systems-managers [11-3021],
computer-hardware-engineers [17-2061], data-scientists [15-2051]

## service: (services.yaml; fictional reference architectures)
web-request-path, cloud-native-platform, identity-federation, data-platform-pipeline,
ai-inference-service, email-delivery-path, software-delivery-pipeline, dns-resolution-path

## threat: (threats.yaml)
ransomware, software-supply-chain-compromise, phishing-and-social-engineering, credential-abuse,
cloud-misconfiguration, unpatched-vulnerabilities, denial-of-service, insider-threats, data-breaches,
routing-and-dns-hijacking, firmware-and-hardware-threats, ai-system-threats, advanced-persistent-threats,
business-email-compromise, faulty-updates-and-change-failures, third-party-service-outages

## control: (controls.yaml; csf_function in brackets)
[Govern] cyber-risk-management, executive-accountability, security-policies, supply-chain-risk-management,
roles-and-responsibilities, third-party-risk-management
[Identify] asset-inventory, software-inventory, data-classification, vulnerability-management,
risk-assessment, threat-intelligence
[Protect] multi-factor-authentication, privileged-access-management, least-privilege, zero-trust-access,
network-segmentation, secure-configuration, patch-management, encryption-at-rest, encryption-in-transit,
key-management, secure-software-development, code-signing, dependency-management, secrets-management,
email-security, endpoint-protection, cloud-security-posture-management, immutable-backups,
security-awareness-training, api-security, dns-security, routing-security, change-management-control
[Detect] centralized-logging, security-monitoring, endpoint-detection-and-response, anomaly-detection,
vulnerability-disclosure-program
[Respond] incident-response-plan, incident-communications, forensic-readiness, incident-reporting
[Recover] disaster-recovery, backup-restore-testing, resilience-testing, post-incident-review

## reliability: (reliability.yaml)
service-level-objectives, error-budgets, redundancy-and-failover, staged-rollouts, change-management,
capacity-planning, chaos-engineering, incident-management, blameless-postmortems, observability,
graceful-degradation, dependency-mapping, multi-region-architecture, runbooks-and-automation

## guidance: (guidance.yaml; module in brackets)
[physical-security] data-center-physical-security, physical-access-control, environmental-monitoring,
hardware-chain-of-custody, media-sanitization, visitor-and-contractor-management
[emergency-preparedness] cyber-incident-exercises, crisis-communications, business-continuity-planning,
emergency-power-and-cooling, workforce-continuity, public-private-coordination
[resilience] operational-resilience, concentration-risk, cloud-exit-planning, open-source-sustainability,
geographic-diversity, recovery-objectives
(The loader also creates `guidance:sc-<slug>` for supply-chain strategies in relationships.yaml.)

## facility: (facility_types.yaml)
hyperscale-data-center, colocation-data-center, edge-data-center, enterprise-data-center,
internet-exchange-point, cable-landing-station, semiconductor-fab, assembly-and-test-facility,
electronics-assembly-plant, network-operations-center, security-operations-center, ai-compute-facility

## regulation: (regulations.yaml)
nist-csf-2, nist-sp-800-53r5, nist-sp-800-218, nist-sp-800-161r1, nist-sp-800-207, nist-sp-800-145,
nist-sp-800-61r3, nist-sp-800-171r3, nist-ai-rmf, cisa-cpg, cisa-secure-by-design, cisa-bod-22-01,
circia, fedramp, eo-14028, omb-m-22-18, chips-and-science-act, fisma, sec-cyber-disclosure-rule,
nis2-directive, eu-ai-act, eu-cyber-resilience-act, iso-27001, iso-22301, soc-2, pci-dss, cmmc,
csa-ccm, togaf

## incident: (incidents.yaml)
solarwinds-orion-2020, log4shell-2021, crowdstrike-channel-file-2024, moveit-transfer-2023,
kaseya-vsa-2021, notpetya-2017, heartbleed-2014, xz-utils-backdoor-2024, facebook-outage-2021,
aws-us-east-1-outage-2021, fastly-outage-2021, storm-0558-2023, dyn-ddos-2016, equifax-breach-2017

## org: (organizations.yaml)
nist, cisa, it-isac, icann, ietf, w3c, ieee, iso-iec-jtc1, linux-foundation, openssf, cncf,
apache-software-foundation, cloud-security-alliance, first, mitre, arin, jedec, semi, the-open-group,
oasis-open, dmtf, uptime-institute

## material: (materials.yaml)
silicon-wafers, rare-earth-elements, gallium-and-germanium, helium, neon-and-noble-gases,
high-purity-quartz, specialty-chemicals-and-photoresists, copper, tantalum, electricity,
cooling-water, lithium-ion-batteries

## course: (courses.yaml)
it-sector-foundations, how-the-internet-works, semiconductors-101, cloud-computing-fundamentals,
software-supply-chain-security, databases-and-data-resilience, ai-infrastructure-fundamentals,
enterprise-architecture-essentials, nist-csf-2-for-it, zero-trust-architecture,
site-reliability-engineering, incident-response-for-it, cloud-ontologies-and-knowledge-graphs,
technology-economics, it-workforce-pathways, it-regulatory-landscape

## sector:
chemical, commercial-facilities, communications, critical-manufacturing, dams, defense-industrial-base,
emergency-services, energy, financial-services, food-and-agriculture, government-services-and-facilities,
healthcare-and-public-health, information-technology, nuclear, transportation-systems,
water-and-wastewater

## source:
Source slugs are defined in `../sources.yaml` (or a file's own `sources:` block).
