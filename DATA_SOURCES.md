# Data sources

_Generated from the source registry by `scripts/generate_data_docs.py`; edit `data/seeds/sources.yaml`, not this file._

Every statistic and every content record in the Atlas cites one or more of the sources below. A source being listed does **not** mean all of its data is loaded: the **Datasets** table shows exactly what is in the database, and the status column is the truth about coverage.

## Datasets

| Dataset | Source | Status | Version (retrieved) | Rows | Update frequency | Coverage | Limitations |
|---|---|---|---|---|---|---|---|
| **BLS employment and price series for IT industries** (`bls-it-series`) | Current Employment Statistics | Loaded | 2026-12-20 | 1,189 | Monthly | United States; most recent ten years, monthly | Index values are relative to each series' base period and are not comparable in level across series. Recent months are preliminary and subject to revision. CES employment is a sample-based estimate. |
| **County Business Patterns - IT industries by state** (`census-cbp-it`) | County Business Patterns | Loaded | 2026-12-20 | 6,084 | Annual | United States and states; reference years 2017, 2022 and 2023 | CBP covers establishments with paid employees and excludes most government activity and self-employed people. Since 2017 CBP withholds cells with fewer than three establishments and infuses noise into employment and payroll; noise flags are preserved. Missing state/industry rows are stored as suppressed, never as zero. The 2022 NAICS revision moved software publishers from 511210 to 513210 and redefined 518 and 519, so 2017/2022 and 2023 values for those codes are not a continuous series. |
| **OEWS national estimates for computer and IT occupations** (`bls-oews-it-occupations`) | Occupational Employment and Wage Statistics | Loaded | 2026-12-20 | 51 | Annual | United States, all industries; latest annual estimates available through the API | OEWS estimates are survey based and cover wage and salary workers, not the self-employed. Occupational coding changed in 2018 and 2021; compare years with care. Employment counts people in the occupation in every industry, not only in the IT sector. |
| **OpenAlex research metadata snapshot** (`openalex-it-sector-works`) | OpenAlex | Loaded | 2026-12-20 | 116 | On demand | Global scholarly literature | Search relevance is automated; inclusion does not imply endorsement or quality review. Citation counts change over time. |
| **U.S. state boundaries (generalised 1:10m)** (`us-states-geometry`) | us-atlas (U.S. Census Bureau cartographic boundary files, pre-built TopoJSON) | **Not loaded** | — | — | Static | 50 states and District of Columbia | Generalised boundaries for thematic mapping only. |

## How to refresh a dataset

```bash
uv run atlas ingest <cbp|bls|oews|openalex>   # download, validate, store as a new version (status: validated)
uv run atlas review list                                           # see the review queue
uv run atlas review approve <id>                                   # publish (administrator action; also available at /admin)
```

Snapshots are written to `data/seeds/snapshots/<dataset>/<date>.json` so a clone can be seeded without network access. Raw downloads go to `data/raw/` (git-ignored). Every adapter reads published aggregates (national or state); no source used carries facility-level rows.

## Source registry

| Source | Publisher | Licence or terms | Access | Used for |
|---|---|---|---|---|
| [SOC 2 (System and Organization Controls)](https://www.aicpa-cima.com/topic/audit-assurance/audit-and-assurance-greater-than-soc-2) | AICPA & CIMA | Copyrighted (summarised only) | manual | — |
| [American Registry for Internet Numbers](https://www.arin.net/) | ARIN | Facts summarised; no content reproduced | manual | — |
| [The Apache Software Foundation](https://www.apache.org/) | ASF | Facts summarised; no content reproduced | manual | — |
| [Summary of the AWS Service Event in the Northern Virginia (US-EAST-1) Region](https://aws.amazon.com/message/12721/) | Amazon Web Services | Copyrighted (summarised only) | manual | — |
| Applied Insight editorial content | Applied Insight | Educational content written for this platform | manual | Explanatory text written for the Atlas. Not a statistical source. |
| Applied Insight synthetic data | Applied Insight | Fictional data | generated | Fictional networks, services and parameters used only by the Simulation Laboratory and service blueprints. |
| [Cybersecurity and Infrastructure Security Agency](https://www.cisa.gov/) | CISA | U.S. Government work (public domain) | manual | — |
| [Cloud Native Computing Foundation](https://www.cncf.io/) | CNCF | Facts summarised; no content reproduced | manual | — |
| [Cloud Security Alliance](https://cloudsecurityalliance.org/) | CSA | Facts summarised; no content reproduced | manual | — |
| [CIS Critical Security Controls Version 8](https://www.cisecurity.org/controls/v8) | Center for Internet Security | CC BY-NC-ND 4.0 (summarised only) | manual | — |
| [Cloud Native Computing Foundation](https://www.cncf.io/) | Cloud Native Computing Foundation (Linux Foundation) | Website terms of use | manual | — |
| [Cloud Controls Matrix](https://cloudsecurityalliance.org/research/cloud-controls-matrix) | Cloud Security Alliance | CSA terms of use (summarised only) | manual | — |
| [Confidential Computing Consortium](https://confidentialcomputing.io/) | Confidential Computing Consortium (Linux Foundation) | Website terms of use | manual | — |
| [External Technical Root Cause Analysis, Channel File 291 (6 August 2024)](https://www.crowdstrike.com/wp-content/uploads/2024/08/Channel-File-291-Incident-Root-Cause-Analysis-08.06.2024.pdf) | CrowdStrike | Copyrighted (summarised only) | manual | — |
| [Falcon Content Update Preliminary Post Incident Report](https://www.crowdstrike.com/blog/falcon-content-update-preliminary-post-incident-report/) | CrowdStrike | Copyrighted (summarised only) | manual | — |
| [CSRB Review of the December 2021 Log4j Event](https://www.cisa.gov/resources-tools/resources/csrb-review-december-2021-log4j-event) | Cyber Safety Review Board (CISA) | U.S. Government work (public domain) | manual | — |
| [CSRB Review: December 2021 Log4j Event - Key Findings and Recommendations](https://www.cisa.gov/sites/default/files/publications/CSRB-Log4J-Key-Findings-and-Recommendations-Summary-508c.pdf) | Cyber Safety Review Board (CISA) | U.S. Government work (public domain) | manual | — |
| [Cyber Safety Review Board Report on Summer 2023 Microsoft Online Exchange Incident](https://www.cisa.gov/resources-tools/resources/CSRB-Review-Summer-2023-MEO-Intrusion) | Cyber Safety Review Board (CISA) | U.S. Government work (public domain) | manual | — |
| [AA20-352A: Advanced Persistent Threat Compromise of Government Agencies, Critical Infrastructure, and Private Sector Organizations](https://www.cisa.gov/news-events/cybersecurity-advisories/aa20-352a) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [BOD 22-01: Reducing the Significant Risk of Known Exploited Vulnerabilities](https://www.cisa.gov/binding-operational-directive-22-01) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [CISA Tabletop Exercise Packages](https://www.cisa.gov/resources-tools/services/cisa-tabletop-exercise-packages) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Critical Infrastructure Sectors](https://www.cisa.gov/topics/critical-infrastructure-security-and-resilience/critical-infrastructure-sectors) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Cross-Sector Cybersecurity Performance Goals](https://www.cisa.gov/cross-sector-cybersecurity-performance-goals) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Cyber Incident Reporting for Critical Infrastructure Act (CIRCIA)](https://www.cisa.gov/topics/cyber-threats-and-advisories/information-sharing/cyber-incident-reporting-critical-infrastructure-act-2022-circia) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Cyber Safety Review Board](https://www.cisa.gov/resources-tools/groups/cyber-safety-review-board-csrb) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [ED 21-01: Mitigate SolarWinds Orion Code Compromise](https://www.cisa.gov/news-events/directives/ed-21-01-mitigate-solarwinds-orion-code-compromise) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Information Technology Sector](https://www.cisa.gov/topics/critical-infrastructure-security-and-resilience/critical-infrastructure-sectors/information-technology-sector) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Known Exploited Vulnerabilities Catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Reported Supply Chain Compromise Affecting XZ Utils Data Compression Library, CVE-2024-3094](https://www.cisa.gov/news-events/alerts/2024/03/29/reported-supply-chain-compromise-affecting-xz-utils-data-compression-library-cve-2024-3094) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Secure by Design](https://www.cisa.gov/securebydesign) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Secure by Design Pledge](https://www.cisa.gov/securebydesign/pledge) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [StopRansomware Guide](https://www.cisa.gov/stopransomware) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Zero Trust Maturity Model](https://www.cisa.gov/zero-trust-maturity-model) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Alert TA14-098A: OpenSSL 'Heartbleed' vulnerability (CVE-2014-0160)](https://www.cisa.gov/news-events/alerts/2014/04/08/openssl-heartbleed-vulnerability-cve-2014-0160) | Cybersecurity and Infrastructure Security Agency (US-CERT) | U.S. Government work (public domain) | manual | — |
| [Alert TA16-288A: Heightened DDoS Threat Posed by Mirai and Other Botnets](https://www.cisa.gov/news-events/alerts/2016/10/14/heightened-ddos-threat-posed-mirai-and-other-botnets) | Cybersecurity and Infrastructure Security Agency (US-CERT) | U.S. Government work (public domain) | manual | — |
| [Alert TA17-181A: Petya Ransomware](https://www.cisa.gov/news-events/alerts/2017/07/01/petya-ransomware) | Cybersecurity and Infrastructure Security Agency (US-CERT) | U.S. Government work (public domain) | manual | — |
| [AA23-158A: #StopRansomware: CL0P Ransomware Gang Exploits CVE-2023-34362 MOVEit Vulnerability](https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-158a) | Cybersecurity and Infrastructure Security Agency and FBI | U.S. Government work (public domain) | manual | — |
| [AA23-193A: Enhanced Monitoring to Detect APT Activity Targeting Outlook Online](https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-193a) | Cybersecurity and Infrastructure Security Agency and FBI | U.S. Government work (public domain) | manual | — |
| [Kaseya Ransomware Attack: Guidance for Affected MSPs and their Customers](https://www.cisa.gov/news-events/news/kaseya-ransomware-attack-guidance-affected-msps-and-their-customers) | Cybersecurity and Infrastructure Security Agency and FBI | U.S. Government work (public domain) | manual | — |
| [The Case for Memory Safe Roadmaps](https://www.cisa.gov/resources-tools/resources/case-memory-safe-roadmaps) | Cybersecurity and Infrastructure Security Agency and partners | U.S. Government work (public domain) | manual | — |
| [Phishing Guidance: Stopping the Attack Cycle at Phase One](https://www.cisa.gov/resources-tools/resources/phishing-guidance-stopping-attack-cycle-phase-one) | Cybersecurity and Infrastructure Security Agency, NSA, FBI and MS-ISAC | U.S. Government work (public domain) | manual | — |
| [DMTF](https://www.dmtf.org/) | DMTF | Facts summarised; no content reproduced | manual | — |
| [Commission refers Ireland, Spain, France and the Netherlands to the Court of Justice for failing to transpose NIS2 (8 Jul 2026)](https://digital-strategy.ec.europa.eu/en/news/commission-refers-ireland-spain-france-and-netherlands-court-justice-failing-transpose-rules) | European Commission | European Commission; reuse permitted with attribution | manual | — |
| [Cyber Resilience Act reporting obligations](https://digital-strategy.ec.europa.eu/en/policies/cra-reporting) | European Commission | European Commission; reuse permitted with attribution | manual | — |
| [NIS2 transposition state of play](https://digital-strategy.ec.europa.eu/en/policies/nis-transposition) | European Commission | European Commission; reuse permitted with attribution | manual | — |
| [Multi-access Edge Computing (MEC)](https://www.etsi.org/technologies/multi-access-edge-computing) | European Telecommunications Standards Institute (ETSI) | ETSI terms of use | manual | — |
| [Passkeys (FIDO Alliance)](https://fidoalliance.org/passkeys/) | FIDO Alliance | Website terms of use | manual | — |
| [Summary of June 8 outage](https://www.fastly.com/blog/summary-of-june-8-outage) | Fastly | Copyrighted (summarised only) | manual | — |
| [Internet Crime Complaint Center (IC3)](https://www.ic3.gov/) | Federal Bureau of Investigation | U.S. Government work (public domain) | manual | — |
| [Ready Business](https://www.ready.gov/business) | Federal Emergency Management Agency (Ready.gov) | U.S. Government work (public domain) | manual | — |
| [Executive Order 14028, Improving the Nation's Cybersecurity](https://www.federalregister.gov/documents/2021/05/17/2021-10460/improving-the-nations-cybersecurity) | Federal Register | U.S. Government work (public domain) | manual | — |
| [Executive Order 14144, Strengthening and Promoting Innovation in the Nation's Cybersecurity](https://www.federalregister.gov/documents/2025/01/17/2025-01470/strengthening-and-promoting-innovation-in-the-nations-cybersecurity) | Federal Register | U.S. Government work (public domain) | manual | — |
| [Executive Order 14306, Sustaining Select Efforts To Strengthen the Nation's Cybersecurity and Amending Executive Order 13694 and Executive Order 14144](https://www.federalregister.gov/documents/2025/06/11/2025-10804/sustaining-select-efforts-to-strengthen-the-nations-cybersecurity-and-amending-executive-order-13694) | Federal Register | U.S. Government work (public domain) | manual | — |
| [Cyber Incident Reporting for Critical Infrastructure Act (CIRCIA) Reporting Requirements (proposed rule, 4 Apr 2024)](https://www.federalregister.gov/documents/2024/04/04/2024-06526/cyber-incident-reporting-for-critical-infrastructure-act-circia-reporting-requirements) | Federal Register / Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Cybersecurity Maturity Model Certification (CMMC) Program (32 CFR part 170 final rule, 15 Oct 2024)](https://www.federalregister.gov/documents/2024/10/15/2024-22905/cybersecurity-maturity-model-certification-cmmc-program) | Federal Register / U.S. Department of Defense | U.S. Government work (public domain) | manual | — |
| [DFARS: Assessing Contractor Implementation of Cybersecurity Requirements (DFARS Case 2019-D041, final rule, 10 Sep 2025)](https://www.federalregister.gov/documents/2025/09/10/2025-17359/defense-federal-acquisition-regulation-supplement-assessing-contractor-implementation-of) | Federal Register / U.S. Department of Defense | U.S. Government work (public domain) | manual | — |
| [Cybersecurity Risk Management, Strategy, Governance, and Incident Disclosure (Federal Register, 4 Aug 2023)](https://www.federalregister.gov/documents/2023/08/04/2023-16194/cybersecurity-risk-management-strategy-governance-and-incident-disclosure) | Federal Register / U.S. Securities and Exchange Commission | U.S. Government work (public domain) | manual | — |
| [FIRST: About](https://www.first.org/about/) | Forum of Incident Response and Security Teams, Inc. | Facts summarised; no content reproduced | manual | — |
| [Mutually Agreed Norms for Routing Security (MANRS)](https://manrs.org/) | Global Cyber Alliance | Website terms of use | manual | — |
| [Site Reliability Engineering (book, free online edition)](https://sre.google/sre-book/table-of-contents/) | Google / O'Reilly Media | Copyrighted (summarised only) | manual | — |
| [The Site Reliability Workbook (free online edition)](https://sre.google/workbook/table-of-contents/) | Google / O'Reilly Media | Copyrighted (summarised only) | manual | — |
| [IEEE and IEEE Standards Association](https://www.ieee.org/) | IEEE | Facts summarised; no content reproduced | manual | — |
| [Internet Engineering Task Force](https://www.ietf.org/) | IETF | Facts summarised; no content reproduced | manual | — |
| [ISO 22301](https://www.iso.org/standard/75106.html) | ISO | Copyrighted standard (summarised only) | manual | — |
| [ISO/IEC 27001](https://www.iso.org/standard/27001) | ISO/IEC | Copyrighted standard (summarised only) | manual | — |
| [ISO/IEC JTC 1, Information technology](https://jtc1info.org/) | ISO/IEC JTC 1 | Facts summarised; no content reproduced | manual | — |
| [IT-ISAC: About](https://www.it-isac.org/about) | Information Technology Information Sharing and Analysis Center | Facts summarised; no content reproduced | manual | — |
| [ICANN](https://www.icann.org/) | Internet Corporation for Assigned Names and Numbers | Website terms of use | manual | — |
| [IETF RFC series](https://www.rfc-editor.org/) | Internet Engineering Task Force | IETF Trust legal provisions | manual | — |
| [JEDEC Solid State Technology Association](https://www.jedec.org/) | JEDEC | Facts summarised; no content reproduced | manual | — |
| [Congress.gov](https://www.congress.gov/) | Library of Congress | U.S. Government work (public domain) | manual | — |
| [SPDX specification](https://spdx.dev/) | Linux Foundation (ISO/IEC 5962) | Community Specification License 1.0 | manual | — |
| [More details about the October 4 outage](https://engineering.fb.com/2021/10/05/networking-traffic/outage-details/) | Meta (Engineering at Meta) | Copyrighted (summarised only) | manual | — |
| [Helping our customers through the CrowdStrike outage (20 July 2024)](https://blogs.microsoft.com/blog/2024/07/20/helping-our-customers-through-the-crowdstrike-outage/) | Microsoft | Copyrighted (summarised only) | manual | — |
| [us-atlas (U.S. Census Bureau cartographic boundary files, pre-built TopoJSON)](https://github.com/topojson/us-atlas) | Mike Bostock / U.S. Census Bureau | ISC (data public domain) | bulk_download | — |
| [National Institute of Standards and Technology](https://www.nist.gov/) | NIST | U.S. Government work (public domain) | manual | — |
| [NVD record CVE-2014-0160 (OpenSSL Heartbleed)](https://nvd.nist.gov/vuln/detail/CVE-2014-0160) | NIST National Vulnerability Database | U.S. Government work (public domain) | manual | — |
| [NVD record CVE-2021-30116 (Kaseya VSA)](https://nvd.nist.gov/vuln/detail/CVE-2021-30116) | NIST National Vulnerability Database | U.S. Government work (public domain) | manual | — |
| [NVD record CVE-2021-44228 (Apache Log4j2)](https://nvd.nist.gov/vuln/detail/CVE-2021-44228) | NIST National Vulnerability Database | U.S. Government work (public domain) | manual | — |
| [NVD record CVE-2023-34362 (Progress MOVEit Transfer)](https://nvd.nist.gov/vuln/detail/CVE-2023-34362) | NIST National Vulnerability Database | U.S. Government work (public domain) | manual | — |
| [NVD record CVE-2024-3094 (xz / liblzma)](https://nvd.nist.gov/vuln/detail/CVE-2024-3094) | NIST National Vulnerability Database | U.S. Government work (public domain) | manual | — |
| [AI Risk Management Framework (NIST page, including the December 2026 draft update)](https://www.nist.gov/itl/ai-risk-management-framework) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [AI Risk Management Framework 1.0](https://www.nist.gov/itl/ai-risk-management-framework) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [CHIPS for America](https://www.nist.gov/chips) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [FIPS 140-3, Security Requirements for Cryptographic Modules](https://csrc.nist.gov/pubs/fips/140-3/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [FIPS 203, Module-Lattice-Based Key-Encapsulation Mechanism Standard](https://csrc.nist.gov/pubs/fips/203/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [FIPS 204, Module-Lattice-Based Digital Signature Standard](https://csrc.nist.gov/pubs/fips/204/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [FIPS 205, Stateless Hash-Based Digital Signature Standard](https://csrc.nist.gov/pubs/fips/205/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [NICE Framework Components v2.2.0 (JSON)](https://csrc.nist.gov/csrc/media/Projects/cprt/documents/nice/v2-2-0_nf_components.json) | National Institute of Standards and Technology | U.S. Government work (public domain) | bulk_download | Work role names and identifiers (for example DD-WRL-003) taken from this file on 2026-12-20. |
| [NICE Workforce Framework for Cybersecurity](https://www.nist.gov/itl/applied-cybersecurity/nice/nice-framework-resource-center) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [NIST AI 100-2 E2025, Adversarial Machine Learning: A Taxonomy and Terminology of Attacks and Mitigations](https://csrc.nist.gov/pubs/ai/100/2/e2025/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [NIST AI 600-1, AI Risk Management Framework: Generative Artificial Intelligence Profile](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [NIST IR 8356, Security and Trust Considerations for Digital Twin Technology](https://csrc.nist.gov/pubs/ir/8356/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [NIST IR 8545, Status Report on the Fourth Round of the NIST Post-Quantum Cryptography Standardization Process](https://csrc.nist.gov/pubs/ir/8545/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [Post-Quantum Cryptography project](https://csrc.nist.gov/projects/post-quantum-cryptography) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 500-292, NIST Cloud Computing Reference Architecture](https://www.nist.gov/publications/nist-cloud-computing-reference-architecture) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-125, Guide to Security for Full Virtualization Technologies](https://csrc.nist.gov/pubs/sp/800/125/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-145, The NIST Definition of Cloud Computing](https://csrc.nist.gov/pubs/sp/800/145/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-147, BIOS Protection Guidelines](https://csrc.nist.gov/pubs/sp/800/147/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-150, Guide to Cyber Threat Information Sharing](https://csrc.nist.gov/pubs/sp/800/150/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-160 Vol. 2 Rev. 1, Developing Cyber-Resilient Systems: A Systems Security Engineering Approach](https://csrc.nist.gov/pubs/sp/800/160/v2/r1/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-161 Rev. 1, Cybersecurity Supply Chain Risk Management Practices](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-171 Rev. 3, Protecting Controlled Unclassified Information](https://csrc.nist.gov/pubs/sp/800/171/r3/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-177 Rev. 1, Trustworthy Email](https://csrc.nist.gov/pubs/sp/800/177/r1/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-189, Resilient Interdomain Traffic Exchange (BGP Security and DDoS Mitigation)](https://csrc.nist.gov/pubs/sp/800/189/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-190, Application Container Security Guide](https://csrc.nist.gov/pubs/sp/800/190/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-193, Platform Firmware Resiliency Guidelines](https://csrc.nist.gov/pubs/sp/800/193/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-204, Security Strategies for Microservices-based Application Systems](https://csrc.nist.gov/pubs/sp/800/204/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-207, Zero Trust Architecture](https://csrc.nist.gov/pubs/sp/800/207/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-209, Security Guidelines for Storage Infrastructure](https://csrc.nist.gov/pubs/sp/800/209/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-215, Guide to a Secure Enterprise Network Landscape](https://csrc.nist.gov/pubs/sp/800/215/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-218 Rev. 1 (initial public draft), SSDF Version 1.2](https://csrc.nist.gov/pubs/sp/800/218/r1/ipd) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-218, Secure Software Development Framework](https://csrc.nist.gov/pubs/sp/800/218/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-218A, Secure Software Development Practices for Generative AI and Dual-Use Foundation Models](https://csrc.nist.gov/pubs/sp/800/218/a/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-227, Recommendations for Key-Encapsulation Mechanisms](https://csrc.nist.gov/pubs/sp/800/227/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-30 Rev. 1, Guide for Conducting Risk Assessments](https://csrc.nist.gov/pubs/sp/800/30/r1/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-34 Rev. 1, Contingency Planning Guide for Federal Information Systems](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-40 Rev. 4, Guide to Enterprise Patch Management Planning](https://csrc.nist.gov/pubs/sp/800/40/r4/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-53 Rev. 5, Security and Privacy Controls for Information Systems and Organizations](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-57 Part 1 Rev. 5, Recommendation for Key Management](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-61 Rev. 3, Incident Response Recommendations and Considerations](https://csrc.nist.gov/pubs/sp/800/61/r3/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-63-4, Digital Identity Guidelines](https://csrc.nist.gov/pubs/sp/800/63/4/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-63B, Digital Identity Guidelines: Authentication and Lifecycle Management](https://csrc.nist.gov/pubs/sp/800/63/b/upd2/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-81 Rev. 3, Secure Domain Name System (DNS) Deployment Guide](https://csrc.nist.gov/pubs/sp/800/81/r3/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-84, Guide to Test, Training, and Exercise Programs for IT Plans and Capabilities](https://csrc.nist.gov/pubs/sp/800/84/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-86, Guide to Integrating Forensic Techniques into Incident Response](https://csrc.nist.gov/pubs/sp/800/86/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-88 Rev. 1, Guidelines for Media Sanitization](https://csrc.nist.gov/pubs/sp/800/88/r1/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-88 Rev. 2, Guidelines for Media Sanitization](https://csrc.nist.gov/pubs/sp/800/88/r2/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-92, Guide to Computer Security Log Management](https://csrc.nist.gov/pubs/sp/800/92/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [OASIS Open: About](https://www.oasis-open.org/org/) | OASIS Open | Facts summarised; no content reproduced | manual | — |
| [OWASP Foundation projects](https://owasp.org/) | OWASP Foundation | CC BY-SA (varies by project) | manual | — |
| [OWASP Gen AI Security Project (Top 10 for LLM Applications)](https://genai.owasp.org/) | OWASP Foundation | CC BY-SA 4.0 | manual | — |
| [CycloneDX specification](https://cyclonedx.org/) | OWASP Foundation / Ecma International (ECMA-424) | Apache-2.0 | manual | — |
| [OMB M-22-18, Enhancing the Security of the Software Supply Chain through Secure Software Development Practices](https://www.whitehouse.gov/wp-content/uploads/2022/09/M-22-18.pdf) | Office of Management and Budget | U.S. Government work (public domain) | manual | — |
| [OMB M-26-05, Adopting a Risk-based Approach to Software and Hardware Security](https://www.whitehouse.gov/wp-content/uploads/2026/01/M-26-05-Adopting-a-Risk-based-Approach-to-Software-and-Hardware-Security.pdf) | Office of Management and Budget | U.S. Government work (public domain) | manual | — |
| [Federal Register API (document metadata)](https://www.federalregister.gov/developers/documentation/api/v1) | Office of the Federal Register | U.S. Government work (public domain) | api | Used on 2026-12-20 to confirm publication and effective dates of the CMMC, DFARS, SEC, CIRCIA and executive order documents cited here, and to search for later actions. |
| [32 CFR part 170, CMMC Program (current eCFR text)](https://www.ecfr.gov/current/title-32/subtitle-A/chapter-I/subchapter-G/part-170) | Office of the Federal Register / GPO | U.S. Government work (public domain) | manual | — |
| [Supply-chain Levels for Software Artifacts (SLSA)](https://slsa.dev/) | OpenSSF | Community Specification License 1.0 | manual | — |
| [Open Source Security Foundation resources](https://openssf.org/) | OpenSSF (Linux Foundation) | Varies by resource | manual | — |
| [OpenAlex](https://openalex.org/) | OurResearch | CC0 | api | Keyless requests share a small daily budget per IP address; set ATLAS_OPENALEX_API_KEY for reliable use. |
| [PCI Data Security Standard](https://www.pcisecuritystandards.org/) | PCI Security Standards Council | Copyrighted standard (summarised only) | manual | — |
| [Directive (EU) 2022/2555 (NIS2 Directive)](https://eur-lex.europa.eu/eli/dir/2022/2555/oj) | Publications Office of the European Union | EU legal texts; reuse permitted with attribution | manual | — |
| [EUR-Lex](https://eur-lex.europa.eu/) | Publications Office of the European Union | EU legal texts; reuse permitted with attribution | manual | — |
| [Regulation (EU) 2024/1689 (Artificial Intelligence Act)](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) | Publications Office of the European Union | EU legal texts; reuse permitted with attribution | manual | — |
| [Regulation (EU) 2024/2847 (Cyber Resilience Act)](https://eur-lex.europa.eu/eli/reg/2024/2847/oj) | Publications Office of the European Union | EU legal texts; reuse permitted with attribution | manual | — |
| [Regulation (EU) 2026/1744 (Digital Omnibus on AI, amending the AI Act)](https://eur-lex.europa.eu/eli/reg/2026/1744/oj) | Publications Office of the European Union | EU legal texts; reuse permitted with attribution | manual | — |
| [SEMI (industry association)](https://www.semi.org/) | SEMI | Website terms of use | manual | — |
| [Kubernetes documentation](https://kubernetes.io/docs/home/) | The Kubernetes Authors (CNCF) | CC BY 4.0 | manual | — |
| [The Linux Foundation](https://www.linuxfoundation.org/) | The Linux Foundation | Facts summarised; no content reproduced | manual | — |
| [Common Weakness Enumeration](https://cwe.mitre.org/) | The MITRE Corporation | CWE terms of use | manual | — |
| [MITRE](https://www.mitre.org/) | The MITRE Corporation | Facts summarised; no content reproduced | manual | — |
| [MITRE ATT&CK (defensive knowledge base)](https://attack.mitre.org/) | The MITRE Corporation | MITRE ATT&CK terms of use | manual | — |
| [TOGAF Standard](https://www.opengroup.org/togaf) | The Open Group | Copyrighted standard (summarised only) | manual | — |
| [The Open Group: About us](https://www.opengroup.org/about-us) | The Open Group | Facts summarised; no content reproduced | manual | — |
| [TPM 2.0 Library Specification](https://trustedcomputinggroup.org/resource/tpm-library-specification/) | Trusted Computing Group | TCG specification license (summarised only) | manual | — |
| [Input-Output Accounts](https://www.bea.gov/data/industries/input-output-accounts-data) | U.S. Bureau of Economic Analysis | U.S. Government work (public domain) | api_key_required | — |
| [U.S. Digital Economy satellite account](https://www.bea.gov/data/special-topics/digital-economy) | U.S. Bureau of Economic Analysis | U.S. Government work (public domain) | manual | — |
| [Current Employment Statistics](https://www.bls.gov/ces/) | U.S. Bureau of Labor Statistics | U.S. Government work (public domain) | api | — |
| [Occupational Employment and Wage Statistics](https://www.bls.gov/oes/) | U.S. Bureau of Labor Statistics | U.S. Government work (public domain) | api | National cross-industry OEWS series (prefix OEUN) retrieved through the BLS Public Data API v1. |
| [Occupational Outlook Handbook](https://www.bls.gov/ooh/) | U.S. Bureau of Labor Statistics | U.S. Government work (public domain) | manual | — |
| [Producer Price Index](https://www.bls.gov/ppi/) | U.S. Bureau of Labor Statistics | U.S. Government work (public domain) | api | BLS Public Data API v1 (no key; 10-year window, 25 series per query, small daily query budget per address). |
| [Standard Occupational Classification (2018)](https://www.bls.gov/soc/) | U.S. Bureau of Labor Statistics | U.S. Government work (public domain) | manual | — |
| [Census Data API](https://www.census.gov/data/developers.html) | U.S. Census Bureau | U.S. Government work (public domain) | api_key_required | Keyless requests are redirected to a missing-key page (verified 2026-12-20). Not used by the default pipeline. |
| [County Business Patterns](https://www.census.gov/programs-surveys/cbp.html) | U.S. Census Bureau | U.S. Government work (public domain) | bulk_download | State and U.S. complete files downloaded from www2.census.gov/programs-surveys/cbp/datasets/ (verified reachable without a key on 2026-12-20). |
| [North American Industry Classification System (2022)](https://www.census.gov/naics/) | U.S. Census Bureau | U.S. Government work (public domain) | manual | — |
| [U.S. International Trade Data](https://www.census.gov/foreign-trade/index.html) | U.S. Census Bureau | U.S. Government work (public domain) | api_key_required | — |
| [Cybersecurity Maturity Model Certification (CMMC)](https://dodcio.defense.gov/CMMC/) | U.S. Department of Defense | U.S. Government work (public domain) | manual | — |
| [Implementing Suspension of CMMC Phase II (memorandum, July 2026)](https://dodcio.defense.gov/Portals/0/Documents/Library/ImplementingSuspensionCMMC-PhaseII.pdf) | U.S. Department of Defense (Department of War) CIO | U.S. Government work (public domain) | manual | The host refuses automated requests; contents confirmed through several law-firm summaries published July 2026. |
| [Data center energy resources](https://www.energy.gov/eere/buildings/data-centers-and-servers) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Cyber Safety Review Board Releases Report on Microsoft Online Exchange Incident from Summer 2023 (2 April 2024)](https://www.dhs.gov/news/2024/04/02/cyber-safety-review-board-releases-report-microsoft-online-exchange-incident-summer) | U.S. Department of Homeland Security | U.S. Government work (public domain) | manual | — |
| [Statement by Secretary Johnson on the Recent Cyber Incident (24 October 2016)](https://www.dhs.gov/news/2016/10/24/statement-secretary-johnson-recent-cyber-incident) | U.S. Department of Homeland Security | U.S. Government work (public domain) | manual | — |
| [FedRAMP](https://www.fedramp.gov/) | U.S. General Services Administration | U.S. Government work (public domain) | manual | — |
| [FedRAMP 20x](https://www.fedramp.gov/20x/) | U.S. General Services Administration | U.S. Government work (public domain) | manual | — |
| [National Minerals Information Center (Mineral Commodity Summaries)](https://www.usgs.gov/centers/national-minerals-information-center) | U.S. Geological Survey | U.S. Government work (public domain) | manual | — |
| [GAO-18-559, Data Protection: Actions Taken by Equifax and Federal Agencies in Response to the 2017 Breach](https://www.gao.gov/products/gao-18-559) | U.S. Government Accountability Office | U.S. Government work (public domain) | manual | — |
| [U.S. Government Accountability Office reports](https://www.gao.gov/) | U.S. Government Accountability Office | U.S. Government work (public domain) | manual | — |
| [Electronic Code of Federal Regulations](https://www.ecfr.gov/) | U.S. Government Publishing Office / Office of the Federal Register | U.S. Government work (public domain) | manual | — |
| [Cybersecurity Risk Management, Strategy, Governance, and Incident Disclosure (final rule)](https://www.sec.gov/rules-regulations/2023/07/s7-09-22) | U.S. Securities and Exchange Commission | U.S. Government work (public domain) | manual | — |
| [Universal Chiplet Interconnect Express (UCIe) specifications](https://www.uciexpress.org/specifications) | UCIe Consortium | UCIe specification license (summarised only) | manual | — |
| [Uptime Institute Tier Standard](https://uptimeinstitute.com/tiers) | Uptime Institute | Copyrighted standard (summarised only) | manual | — |
| [World Wide Web Consortium](https://www.w3.org/) | W3C | Facts summarised; no content reproduced | manual | — |
| [Web Authentication: An API for accessing Public Key Credentials](https://www.w3.org/TR/webauthn/) | World Wide Web Consortium (W3C) | W3C Document License | manual | — |
