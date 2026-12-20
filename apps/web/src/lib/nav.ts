// The 39 modules, organised into eight navigation groups. Mirrors packages/sector-core/sector_core/modules.py;
// `n` is the module's position in that list.
export type Module = { n: number; href: string; title: string; purpose: string; icon: string };
export type NavGroup = { key: string; title: string; blurb: string; modules: Module[] };

export const NAV: NavGroup[] = [
  { key: "explore", title: "Explore", blurb: "Start here: the IT Sector at a glance, on the map and as a network of ideas.", modules: [
    { n: 1, href: "/overview", title: "National Overview", purpose: "Executive IT Sector dashboard", icon: "LayoutDashboard" },
    { n: 2, href: "/ecosystem", title: "Technology Ecosystem", purpose: "How the IT industries fit together", icon: "Network" },
    { n: 3, href: "/atlas", title: "Geographic Atlas", purpose: "State-level IT industry statistics", icon: "Map" },
    { n: 4, href: "/graph", title: "Knowledge Graph", purpose: "Interactive semantic relationships", icon: "Share2" },
    { n: 5, href: "/cross-sector", title: "Cross-Sector Dependencies", purpose: "How other infrastructure sectors rely on IT", icon: "Waypoints" },
  ]},
  { key: "industry", title: "Industry", blurb: "What the sector builds and runs, and who takes part.", modules: [
    { n: 6, href: "/industries", title: "Industries (NAICS)", purpose: "IT industry classification and statistics", icon: "Factory" },
    { n: 7, href: "/segments/hardware", title: "Computer Hardware", purpose: "Computers, servers, storage and networking equipment", icon: "HardDrive" },
    { n: 8, href: "/segments/semiconductors", title: "Semiconductors", purpose: "Chip design, fabrication and packaging", icon: "Cpu" },
    { n: 9, href: "/segments/cloud-computing", title: "Cloud Computing", purpose: "Infrastructure, platform and software as a service", icon: "Cloud" },
    { n: 10, href: "/segments/software-engineering", title: "Software Engineering", purpose: "How software is built, shipped and maintained", icon: "Code" },
    { n: 11, href: "/segments/digital-infrastructure", title: "Digital Infrastructure", purpose: "Data centers, naming, routing and trust services", icon: "Server" },
    { n: 12, href: "/segments/databases", title: "Databases and Data Platforms", purpose: "Storing, querying and governing data", icon: "Database" },
    { n: 13, href: "/segments/ai-infrastructure", title: "AI Infrastructure", purpose: "Accelerators, training and inference platforms", icon: "Brain" },
    { n: 14, href: "/segments/enterprise-architecture", title: "Enterprise Architecture", purpose: "Identity, integration and business systems", icon: "Layers" },
    { n: 15, href: "/catalog", title: "Technology Catalog", purpose: "Educational profiles of IT components", icon: "Boxes" },
    { n: 16, href: "/facilities", title: "Facility Taxonomy", purpose: "Educational profiles of IT facility types", icon: "Building2" },
    { n: 17, href: "/organizations", title: "Organizations", purpose: "Public agencies, standards bodies and companies", icon: "Landmark" },
  ]},
  { key: "intelligence", title: "Intelligence", blurb: "Statistics, supply chains, the economy and the workforce - each number with its source.", modules: [
    { n: 18, href: "/supply-chain", title: "Supply Chain", purpose: "Industry-level value chain relationships", icon: "GitBranch" },
    { n: 19, href: "/critical-inputs", title: "Critical Inputs", purpose: "Materials and resources IT depends on", icon: "Mountain" },
    { n: 20, href: "/statistics", title: "Statistics Explorer", purpose: "Every loaded statistic, with provenance", icon: "BarChart3" },
    { n: 21, href: "/economy", title: "Technology Economics", purpose: "Establishments, employment, payroll and prices", icon: "TrendingUp" },
    { n: 22, href: "/workforce", title: "Workforce Intelligence", purpose: "IT occupations, skills and official statistics", icon: "Users" },
  ]},
  { key: "architecture", title: "Architecture", blurb: "How IT services are put together, and the vocabularies used to describe them.", modules: [
    { n: 23, href: "/services", title: "Service Visualizations", purpose: "Fictional reference architectures of common services", icon: "Workflow" },
    { n: 24, href: "/ontologies", title: "Cloud Ontologies", purpose: "Classes and hierarchies for describing cloud systems", icon: "ListTree" },
  ]},
  { key: "security", title: "Security and Reliability", blurb: "How organisations defend, operate and recover the systems everyone relies on.", modules: [
    { n: 25, href: "/cyber", title: "Threat Intelligence", purpose: "Threat categories and defensive principles", icon: "ShieldAlert" },
    { n: 26, href: "/cyber-defense", title: "Cyber Defense Center", purpose: "Defensive controls and implementation guidance", icon: "ShieldCheck" },
    { n: 27, href: "/physical-security", title: "Physical Security", purpose: "Protective security principles", icon: "Lock" },
    { n: 28, href: "/reliability", title: "Reliability Engineering", purpose: "Practices that keep services available", icon: "Gauge" },
    { n: 29, href: "/incidents", title: "Incident Intelligence", purpose: "Lessons from documented outages and cyber incidents", icon: "History" },
    { n: 30, href: "/regulations", title: "Regulatory Intelligence", purpose: "Laws, standards and guidance", icon: "Scale" },
    { n: 31, href: "/emergency", title: "Emergency Preparedness", purpose: "Preparedness and recovery education", icon: "Siren" },
    { n: 32, href: "/resilience", title: "Resilience Intelligence", purpose: "Business and operational resilience", icon: "LifeBuoy" },
  ]},
  { key: "research", title: "Research and Simulation", blurb: "Experiment with fictional systems and follow the research.", modules: [
    { n: 33, href: "/simulation", title: "Simulation Laboratory", purpose: "Synthetic educational simulations", icon: "Activity" },
    { n: 34, href: "/research", title: "Research Intelligence", purpose: "Papers, reports and scientific developments", icon: "BookOpen" },
    { n: 35, href: "/emerging-tech", title: "Emerging Technologies", purpose: "Quantum, post-quantum cryptography, edge and more", icon: "Rocket" },
  ]},
  { key: "learn", title: "Learn", blurb: "Courses, quizzes and things to share.", modules: [
    { n: 36, href: "/academy", title: "Learning Academy", purpose: "Interactive educational courses", icon: "GraduationCap" },
    { n: 37, href: "/reports", title: "Reports and Sharing", purpose: "Publish and export educational insights", icon: "FileText" },
  ]},
  { key: "data", title: "Data and Administration", blurb: "Where every number comes from, how it is reviewed and how other systems can use it.", modules: [
    { n: 38, href: "/integrations", title: "Integrations and Contracts", purpose: "Versioned data contracts and downloads", icon: "Plug" },
    { n: 39, href: "/data", title: "Data and Methodology", purpose: "Dataset sources, definitions and limitations", icon: "Database" },
  ]},
];

export const EXTRA_LINKS = [
  { href: "/assistant", title: "IT Intelligence Assistant", purpose: "Ask questions answered from Atlas content", icon: "MessagesSquare" },
  { href: "/assessment", title: "Security Maturity Self-Assessment", purpose: "Private, voluntary organisational self-assessment", icon: "ClipboardCheck" },
];

export const ALL_MODULES: Module[] = NAV.flatMap((g) => g.modules);

export function findModule(pathname: string): { group: NavGroup; module: Module } | null {
  let best: { group: NavGroup; module: Module } | null = null;
  for (const group of NAV) for (const module of group.modules) {
    if (pathname === module.href || pathname.startsWith(module.href + "/")) {
      if (!best || module.href.length > best.module.href.length) best = { group, module };
    }
  }
  return best;
}
