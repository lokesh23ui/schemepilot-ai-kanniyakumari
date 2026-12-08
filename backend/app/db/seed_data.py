"""
Verified Central Government and Tamil Nadu Government Schemes Dataset.
Every scheme retains its original official source URL and verification status.
Uncertain or evolving circulars are explicitly tagged 'Verification Required'.
"""

VERIFIED_SCHEMES = [
    {
        "code": "XV-FC-RLB",
        "name": "15th Finance Commission Grants to Rural Local Bodies (RLBs)",
        "government_level": "Central",
        "ministry_or_department": "Ministry of Finance / Ministry of Panchayati Raj / DDWS",
        "sector": "Rural Infrastructure & Governance",
        "category": "Local Body Grants",
        "objective": "Empower Gram Panchayats, Block Panchayats, and District Panchayats with untied and tied grants for basic public services, drinking water, sanitation, and local infrastructure.",
        "description": "Under the 15th Finance Commission award period (2021-22 to 2025-26), grants to Rural Local Bodies are split into 40% Basic Untied Grants (for Eleventh Schedule subjects excluding salaries) and 60% Tied Grants earmarked equally for drinking water/rainwater harvesting and sanitation/ODF Plus maintenance.",
        "beneficiaries": "Village Panchayats (Gram Panchayats), Panchayat Unions, and District Panchayats across rural India.",
        "application_process": "Gram Panchayats prepare and upload the annual Gram Panchayat Development Plan (GPDP) on eGramSwaraj portal, approved by Gram Sabha, and submit PFMS-linked utilization certificates for installment release.",
        "application_url": "https://egramswaraj.gov.in",
        "official_source_url": "https://panchayat.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["village panchayat", "untied grant", "tied grant", "drinking water", "sanitation", "public buildings", "solar", "eleventh schedule"],
        "eligibility_rules": [
            {
                "rule_title": "Constitutional Rural Local Body Status",
                "rule_type": "applicant",
                "condition_text": "Only duly constituted Rural Local Bodies / Panchayati Raj Institutions (Village, Block, District Panchayats) with active eGramSwaraj & PFMS onboarding are eligible.",
                "location_scope": "Rural Gram Panchayats across Tamil Nadu & India",
                "applicant_type": "Village Panchayat / Rural Local Body",
                "is_mandatory": True,
                "source_reference": "XV-FC Operational Guidelines, MoF / MoPR",
            },
            {
                "rule_title": "Salary & Establishment Exclusion",
                "rule_type": "technical",
                "condition_text": "Basic Untied Grants (40%) can fund any of the 29 subjects in the Eleventh Schedule (including rural electrification and community asset upgrades) EXCEPT salaries and other establishment costs.",
                "location_scope": "All Rural Local Bodies",
                "applicant_type": "Village Panchayat / Rural Local Body",
                "is_mandatory": True,
                "source_reference": "XV-FC Guidelines Section 3 (Untied Grants)",
            },
        ],
        "funding_details": [
            {
                "assistance_type": "Tied & Untied Formula Grant",
                "funding_pattern": "100% Central Devolution Grant (60% Tied Water & Sanitation / 40% Untied)",
                "central_share_pct": 100.0,
                "state_share_pct": 0.0,
                "beneficiary_share_pct": 0.0,
                "financial_ceiling_inr": 2500000.0,
                "ceiling_description": "Population-based annual allocation per Gram Panchayat (indicative typical VP envelope INR 15–35 Lakh/year; subject to State Finance Dept release).",
                "eligible_components": [
                    "Panchayat public building upgrades & energy efficiency (Untied 40%)",
                    "Solar lighting & renewable energy for community buildings (Untied 40%)",
                    "Drinking water supply & rainwater harvesting (Tied 30%)",
                    "Sanitation, SLWM & greywater management (Tied 30%)",
                ],
                "prohibited_components": ["Staff salaries", "Recurring establishment expenses", "Private individual assets"],
                "convergence_notes": "Explicitly designed to converge with Jal Jeevan Mission (JJM), SBM(G) Phase II, MGNREGS, and State Panchayat grants like AGAMT-II.",
            }
        ],
        "documents": [
            {"title": "Approved Gram Panchayat Development Plan (GPDP)", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://egramswaraj.gov.in"},
            {"title": "Gram Sabha Resolution Copy", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://panchayat.gov.in"},
            {"title": "Previous Installment Utilization Certificate (UC) & Audited Accounts", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://egramswaraj.gov.in"},
        ],
        "sources": [
            {"source_name": "Ministry of Panchayati Raj / PIB XV-FC Guidelines", "source_url": "https://panchayat.gov.in", "circular_number": "XV-FC-RLB-2021-26", "published_date": "2021-07-14"}
        ],
    },
    {
        "code": "NNT-TN",
        "name": "Namakku Naame Thittam (NNT)",
        "government_level": "Tamil Nadu",
        "ministry_or_department": "Rural Development & Panchayat Raj Department, Govt of Tamil Nadu",
        "sector": "Rural Infrastructure & Governance",
        "category": "Community Participatory Infrastructure",
        "objective": "Enable creation, upgradation, and repair of durable public community assets and public buildings in Village Panchayats through community participation and matching State Government grants.",
        "description": "Under Tamil Nadu's Namakku Naame Thittam, the public/community contributes a minimum of 1/3rd (33.33%) of the estimated project cost (relaxed to 20% in SC/ST habitations) and the State Government provides the remaining 2/3rd (or 80%) grant. Eligible works include Government schools, PHCs, Anganwadis, libraries, streetlights, and civic infrastructure.",
        "beneficiaries": "Rural communities, Village Panchayats, Government Schools, PHCs, Anganwadi Centres, and Public Libraries in Tamil Nadu.",
        "application_process": "Public/community contributors submit a proposal with contribution commitment to the Block Development Officer / District Collector. Administrative sanction is issued by the District Collector after technical estimate vetting.",
        "application_url": "https://www.tnrd.tn.gov.in",
        "official_source_url": "https://www.tnrd.tn.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["tamil nadu", "public buildings", "school", "phc", "anganwadi", "library", "street lights", "solar", "community contribution"],
        "eligibility_rules": [
            {
                "rule_title": "Mandatory Public Contribution Ratio",
                "rule_type": "technical",
                "condition_text": "Minimum 33.33% (1/3rd) public contribution required in general areas, relaxed to 20% (1/5th) in predominantly SC/ST habitations. Local bodies, universities, and State PSU CSR funds cannot be counted toward the mandatory public contribution.",
                "location_scope": "Rural Areas across Tamil Nadu",
                "applicant_type": "Community / Beneficiaries Association / Public Institution",
                "is_mandatory": True,
                "source_reference": "TNRD Namakku Naame Thittam Guidelines",
            },
            {
                "rule_title": "Public Asset Ownership",
                "rule_type": "asset",
                "condition_text": "Works must be on government/local body public assets such as Govt Schools, PHCs, Anganwadis, public libraries, roads, or streetlights.",
                "location_scope": "Tamil Nadu Village Panchayats",
                "applicant_type": "Public Institution / Village Community",
                "is_mandatory": True,
                "source_reference": "TNRD NNT Eligible Works List",
            },
        ],
        "funding_details": [
            {
                "assistance_type": "Matching State Grant",
                "funding_pattern": "State Grant 66.67% : Public Contribution 33.33% (80:20 for SC/ST habitations)",
                "central_share_pct": 0.0,
                "state_share_pct": 66.67,
                "beneficiary_share_pct": 33.33,
                "financial_ceiling_inr": 3000000.0,
                "ceiling_description": "Subject to District Collectorate administrative sanction and annual district allocation.",
                "eligible_components": [
                    "Government & Panchayat Union School infrastructure & energy upgrades",
                    "PHC, sub-centre & Anganwadi building upgrades",
                    "Public libraries & noon-meal kitchen sheds",
                    "Street lighting & civic amenities",
                ],
                "prohibited_components": [
                    "Counting local body / university / State PSU CSR funds as public contribution",
                    "Private buildings or commercial assets",
                ],
                "convergence_notes": "Can complement XV-FC or AGAMT-II on distinct public buildings within the same Village Panchayat, provided the 1/3rd contribution comes from eligible public/community sources.",
            }
        ],
        "documents": [
            {"title": "Demand Draft / Proof of 1/3rd Public Contribution", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://www.tnrd.tn.gov.in"},
            {"title": "Technical Estimate from Block Engineer (RD&PR)", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://www.tnrd.tn.gov.in"},
            {"title": "Public Land / Building Ownership & NOC Certificate", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://www.tnrd.tn.gov.in"},
        ],
        "sources": [
            {"source_name": "Rural Development & Panchayat Raj Dept, Govt of Tamil Nadu", "source_url": "https://www.tnrd.tn.gov.in", "circular_number": "RDPR-NNT-TN", "published_date": "2023-06-15"}
        ],
    },
    {
        "code": "AGAMT-II",
        "name": "Anaithu Grama Anna Marumalarchi Thittam - II (AGAMT-II)",
        "government_level": "Tamil Nadu",
        "ministry_or_department": "Rural Development & Panchayat Raj Department, Govt of Tamil Nadu",
        "sector": "Rural Infrastructure & Governance",
        "category": "Holistic Village Panchayat Development",
        "objective": "Achieve holistic and equitable development across all Village Panchayats in Tamil Nadu by bridging critical infrastructure gaps and converging line-department resources.",
        "description": "AGAMT-II selects 20% of Village Panchayats annually over a multi-year cycle to address core village infrastructure needs including Panchayat buildings, rural libraries, water body rejuvenation, burial grounds, streetlights, and gap-filling civic assets through Basic, Performance, Population, and Habitation grants.",
        "beneficiaries": "Selected Village Panchayats and rural habitations across Tamil Nadu.",
        "application_process": "District Administration selects Village Panchayats under the 20% annual selection matrix; Village Panchayats formulate gap-filling action plans converged with MGNREGS and XV-FC via TNRD MIS.",
        "application_url": "https://www.tnrd.tn.gov.in",
        "official_source_url": "https://www.tnrd.tn.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["tamil nadu", "village panchayat", "agamt", "rural infrastructure", "libraries", "convergence", "public buildings"],
        "eligibility_rules": [
            {
                "rule_title": "Annual Village Panchayat Selection Matrix",
                "rule_type": "location",
                "condition_text": "Village Panchayat must be selected in the current year's 20% District AGAMT-II cohort notified by the RD&PR Department.",
                "location_scope": "Village Panchayats in Tamil Nadu",
                "applicant_type": "Village Panchayat",
                "is_mandatory": True,
                "source_reference": "TNRD AGAMT-II Guidelines",
            },
            {
                "rule_title": "Line-Department Convergence Mandate",
                "rule_type": "technical",
                "condition_text": "AGAMT-II grants must be used for critical gap-filling and converged with XV-FC, MGNREGS, and SBM(G) without duplicating funded items.",
                "location_scope": "Selected Tamil Nadu Village Panchayats",
                "applicant_type": "Village Panchayat",
                "is_mandatory": True,
                "source_reference": "TNRD AGAMT-II Convergence Framework",
            },
        ],
        "funding_details": [
            {
                "assistance_type": "State Holistic Infrastructure Grant",
                "funding_pattern": "100% State Grant (Basic + Population + Habitation + Performance components)",
                "central_share_pct": 0.0,
                "state_share_pct": 100.0,
                "beneficiary_share_pct": 0.0,
                "financial_ceiling_inr": 3500000.0,
                "ceiling_description": "Typically INR 25–40 Lakh per selected Village Panchayat depending on population and habitation count.",
                "eligible_components": [
                    "Panchayat office & rural library infrastructure",
                    "Community lighting & public building gap-filling",
                    "Water body rejuvenation & burial ground facilities",
                    "Internal village streets & civic amenities",
                ],
                "prohibited_components": ["Private assets", "Works already funded 100% by another scheme"],
                "convergence_notes": "Explicitly designed for convergence with 15th Finance Commission grants and MGNREGS.",
            }
        ],
        "documents": [
            {"title": "AGAMT-II District Selection Notification", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://www.tnrd.tn.gov.in"},
            {"title": "Village Infrastructure Gap Survey & Gram Sabha Approval", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://www.tnrd.tn.gov.in"},
        ],
        "sources": [
            {"source_name": "TNRD AGAMT-II Official Guidelines", "source_url": "https://www.tnrd.tn.gov.in", "circular_number": "G.O. AGAMT-II", "published_date": "2022-04-01"}
        ],
    },
    {
        "code": "MPLADS",
        "name": "Members of Parliament Local Area Development Scheme (MPLADS)",
        "government_level": "Central",
        "ministry_or_department": "Ministry of Statistics and Programme Implementation (MoSPI)",
        "sector": "Renewable Energy",
        "category": "MP Constituency Asset Creation",
        "objective": "Enable Members of Parliament to recommend durable community assets of local felt needs, including public buildings, solar street lights, and non-conventional energy systems for community use.",
        "description": "Under MPLADS Guidelines 2023 (effective April 1, 2023), each MP has an annual entitlement of INR 5.00 Crore managed via the e-SAKSHI portal. Guidelines explicitly permit funding for solar street lights, lighting of public spaces, and non-conventional energy systems for community/public buildings owned by Government or local bodies.",
        "beneficiaries": "Rural and urban communities via Government / Local Body / Panchayat-owned public assets.",
        "application_process": "Village Panchayat or District Authority submits a proposal to the Lok Sabha / Rajya Sabha MP; MP recommends the work on e-SAKSHI portal; District Authority issues sanction and executes through government agencies.",
        "application_url": "https://mplads.gov.in",
        "official_source_url": "https://mplads.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["mplads", "solar street lights", "non-conventional energy", "public buildings", "community assets", "panchayat", "renewable energy"],
        "eligibility_rules": [
            {
                "rule_title": "Public / Government Asset Ownership",
                "rule_type": "asset",
                "condition_text": "All durable assets and non-conventional energy installations must be in public places and owned by the Government or local self-government bodies (Panchayats/Municipalities).",
                "location_scope": "MP Constituency (Lok Sabha / Rajya Sabha)",
                "applicant_type": "Recommended by MP for Government / Local Body Asset",
                "is_mandatory": True,
                "source_reference": "MPLADS Guidelines 2023, MoSPI",
            },
            {
                "rule_title": "Operation & Maintenance Assurance",
                "rule_type": "technical",
                "condition_text": "MPLADS funds cannot be used for recurring maintenance; the local body (Village Panchayat) must provide written O&M assurance.",
                "location_scope": "All India",
                "applicant_type": "Village Panchayat / Local Body",
                "is_mandatory": True,
                "source_reference": "MPLADS Guidelines 2023 Section on Non-Conventional Energy",
            },
        ],
        "funding_details": [
            {
                "assistance_type": "100% Central Capital Grant",
                "funding_pattern": "100% Central Funding from MP Annual Entitlement (INR 5.00 Crore/year/MP)",
                "central_share_pct": 100.0,
                "state_share_pct": 0.0,
                "beneficiary_share_pct": 0.0,
                "financial_ceiling_inr": 2500000.0,
                "ceiling_description": "Individual works generally >= INR 2.5 Lakh (with exceptions); practical per-panchayat recommendation typically INR 10–25 Lakh subject to MP priority.",
                "eligible_components": [
                    "Solar street lights & lighting of public spaces",
                    "Non-conventional / solar energy systems on public buildings",
                    "Community halls, public libraries & school infrastructure",
                ],
                "prohibited_components": [
                    "Private/individual installations",
                    "Recurring operation & maintenance (O&M) costs",
                    "Works below INR 2.5 lakh without recorded justification",
                ],
                "convergence_notes": "Compatible with XV-FC or AGAMT-II if distinct buildings or solar street lighting corridors are demarcated without duplicate billing.",
            }
        ],
        "documents": [
            {"title": "MP Recommendation Letter via e-SAKSHI Portal", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://mplads.gov.in"},
            {"title": "Panchayat O&M Undertaking & Public Land Certificate", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://mplads.gov.in"},
        ],
        "sources": [
            {"source_name": "MoSPI MPLADS Guidelines 2023 (PIB)", "source_url": "https://mplads.gov.in", "circular_number": "MPLADS-2023", "published_date": "2023-04-01"}
        ],
    },
    {
        "code": "PM-SHRI",
        "name": "PM SHRI (Pradhan Mantri Schools for Rising India)",
        "government_level": "Central",
        "ministry_or_department": "Ministry of Education, Government of India",
        "sector": "Education & Social Infrastructure",
        "category": "Green School Solarisation & Upgrade",
        "objective": "Upgrade over 14,500 existing Government/local-body schools as exemplary NEP 2020 Green Schools incorporating rooftop solar panels, LED lighting, and sustainable campuses.",
        "description": "Centrally Sponsored Scheme (2022–23 to 2026–27, total outlay INR 27,360 Crore) that transforms selected Central, State, and Local Body schools into Green Schools. Guidelines explicitly mandate/support rooftop solar panels, LED lighting, rainwater harvesting, and waste management.",
        "beneficiaries": "Selected Government, State, and Local Body (Panchayat Union / Municipal) Schools.",
        "application_process": "Schools apply via Challenge Mode on the PM SHRI portal based on UDISE+ benchmarks and sign an MoU with the State/Central Government to implement NEP 2020.",
        "application_url": "https://pmshrischools.education.gov.in",
        "official_source_url": "https://www.education.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["school", "solar", "rooftop solar", "led lighting", "green school", "education", "renewable energy"],
        "eligibility_rules": [
            {
                "rule_title": "Challenge Mode Selection & UDISE+ Registration",
                "rule_type": "applicant",
                "condition_text": "Only existing Government/State/Local Body schools selected via PM SHRI Challenge Mode with a valid UDISE+ code and signed NEP 2020 MoU are eligible.",
                "location_scope": "All States & UTs (including Tamil Nadu)",
                "applicant_type": "Government / Local Body School",
                "is_mandatory": True,
                "source_reference": "PM SHRI Scheme Guidelines, Ministry of Education",
            }
        ],
        "funding_details": [
            {
                "assistance_type": "Centrally Sponsored Grant",
                "funding_pattern": "60:40 (Central : State) for Tamil Nadu & General States",
                "central_share_pct": 60.0,
                "state_share_pct": 40.0,
                "beneficiary_share_pct": 0.0,
                "financial_ceiling_inr": 2000000.0,
                "ceiling_description": "Annual school-specific AWP&B sanction; rooftop solar & green school components budgeted within school grant ceiling.",
                "eligible_components": [
                    "Rooftop solar panel installation for Green School",
                    "Energy-efficient LED lighting",
                    "Rainwater harvesting & waste management",
                    "Smart classrooms & lab upgrades",
                ],
                "prohibited_components": ["Non-school Panchayat buildings (offices, PHCs)", "Private schools"],
                "convergence_notes": "Can cover selected Panchayat/Govt schools while NNT or XV-FC covers non-PM-SHRI buildings in the village.",
            }
        ],
        "documents": [
            {"title": "PM SHRI School Selection Approval & UDISE+ Code", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://pmshrischools.education.gov.in"},
            {"title": "NEP 2020 Implementation MoU", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://www.education.gov.in"},
        ],
        "sources": [
            {"source_name": "Ministry of Education / PIB PM SHRI Guidelines", "source_url": "https://www.education.gov.in", "circular_number": "PM-SHRI-2022-27", "published_date": "2022-09-07"}
        ],
    },
    {
        "code": "PM-SURYA-GHAR",
        "name": "PM Surya Ghar: Muft Bijli Yojana",
        "government_level": "Central",
        "ministry_or_department": "Ministry of New and Renewable Energy (MNRE)",
        "sector": "Renewable Energy",
        "category": "Residential Rooftop Solar & Model Solar Village",
        "objective": "Provide rooftop solar systems to 1 crore residential households with Central Financial Assistance (CFA) and develop one Model Solar Village per district.",
        "description": "Approved with INR 75,021 Crore outlay through FY 2026–27. Provides DBT residential subsidies (INR 30,000 for 1 kW, INR 60,000 for 2 kW, capped at INR 78,000 for 3 kW+). Also includes an INR 800 Crore component for Model Solar Villages (1 per district).",
        "beneficiaries": "Residential homeowners with valid DISCOM electricity connection; plus 1 Model Solar Village per district via challenge competition.",
        "application_process": "Residential applicants register on pmsuryaghar.gov.in via DISCOM portal (TANGEDCO in Tamil Nadu), install through empanelled vendor, complete net-metering inspection, and receive DBT.",
        "application_url": "https://pmsuryaghar.gov.in",
        "official_source_url": "https://mnre.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["solar", "rooftop solar", "residential", "mnre", "model solar village", "renewable energy"],
        "eligibility_rules": [
            {
                "rule_title": "Residential Homeowner Restriction for CFA",
                "rule_type": "applicant",
                "condition_text": "Standard CFA (INR 30k–78k) is strictly for Indian citizens owning residential houses with a valid residential DISCOM connection. Government offices and commercial buildings are NOT eligible for residential CFA.",
                "location_scope": "All India",
                "applicant_type": "Residential Household (Individual)",
                "is_mandatory": True,
                "source_reference": "MNRE PM Surya Ghar Operational Guidelines",
            },
            {
                "rule_title": "Model Solar Village Component",
                "rule_type": "location",
                "condition_text": "Only one revenue village per district is selected through district-level competition for Model Solar Village INR 1 Crore grant.",
                "location_scope": "1 Selected Revenue Village per District",
                "applicant_type": "District Level Committee / Village",
                "is_mandatory": False,
                "source_reference": "MNRE Model Solar Village Guidelines (INR 800 Cr allocation)",
            },
        ],
        "funding_details": [
            {
                "assistance_type": "Residential DBT Subsidy (CFA)",
                "funding_pattern": "INR 30,000/kW up to 2 kW + INR 18,000 for 3rd kW (Max INR 78,000)",
                "central_share_pct": 45.0,
                "state_share_pct": 0.0,
                "beneficiary_share_pct": 55.0,
                "financial_ceiling_inr": 78000.0,
                "ceiling_description": "Maximum residential CFA capped at INR 78,000 per household (3 kW and above).",
                "eligible_components": ["Residential rooftop solar PV panels", "Grid-tied inverter & net metering"],
                "prohibited_components": ["Standard government office buildings (under residential CFA)", "Prior central solar subsidy recipients"],
                "convergence_notes": "Cannot be claimed for public buildings under residential CFA; only relevant to a Village Panchayat if shortlisted as the district's Model Solar Village.",
            }
        ],
        "documents": [
            {"title": "Residential Electricity Bill & Ownership Proof", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://pmsuryaghar.gov.in"},
            {"title": "DISCOM Net-Metering Commissioning Certificate", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://pmsuryaghar.gov.in"},
        ],
        "sources": [
            {"source_name": "MNRE PM Surya Ghar Official Portal", "source_url": "https://pmsuryaghar.gov.in", "circular_number": "MNRE-PMSG-2024", "published_date": "2024-02-29"}
        ],
    },
    {
        "code": "PM-KUSUM",
        "name": "PM-KUSUM (Pradhan Mantri Kisan Urja Suraksha evam Utthaan Mahabhiyaan)",
        "government_level": "Central",
        "ministry_or_department": "Ministry of New and Renewable Energy (MNRE)",
        "sector": "Renewable Energy",
        "category": "Agricultural & Decentralized Solar",
        "objective": "Provide energy security to farmers and promote decentralized solar power through 500 kW–2 MW grid plants (Component A), standalone solar pumps (Component B), and grid pump solarisation (Component C).",
        "description": "Administered by MNRE across three components: Component-A enables farmers, cooperatives, and Panchayats to set up 500 kW–2 MW solar plants on barren/fallow land; Component-B & C offer 30% Central + 30% State subsidy (40% farmer share) for standalone and grid-connected agricultural pumps.",
        "beneficiaries": "Farmers, Farmer Producer Organizations (FPOs), Cooperatives, and Panchayats (Component-A land lease).",
        "application_process": "Applications submitted via State Nodal Agency (TNGECL / AED in Tamil Nadu) and DISCOM (TANGEDCO) under PM-KUSUM portal.",
        "application_url": "https://pmkusum.mnre.gov.in",
        "official_source_url": "https://mnre.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["solar", "kusum", "agriculture", "pumps", "panchayat land", "renewable energy"],
        "eligibility_rules": [
            {
                "rule_title": "Agricultural / Decentralized Plant Scope",
                "rule_type": "technical",
                "condition_text": "Component-A requires 500 kW to 2 MW ground/stilt-mounted capacity on barren/fallow/agricultural land within 5 km of sub-station; Components B & C apply exclusively to agricultural irrigation pumps.",
                "location_scope": "Rural / Agricultural Land",
                "applicant_type": "Farmers / FPOs / Panchayats (Component A)",
                "is_mandatory": True,
                "source_reference": "MNRE PM-KUSUM Operational Guidelines",
            }
        ],
        "funding_details": [
            {
                "assistance_type": "Subsidy / PPA Tariff",
                "funding_pattern": "Comp A: 25-yr PPA Tariff (No CFA); Comp B/C: 30% Central : 30% State : 40% Farmer",
                "central_share_pct": 30.0,
                "state_share_pct": 30.0,
                "beneficiary_share_pct": 40.0,
                "financial_ceiling_inr": 450000.0,
                "ceiling_description": "Pump benchmark cost up to 7.5 HP under Component B/C; Component A receives SERC feed-in tariff.",
                "eligible_components": ["Ground-mounted solar plant 500 kW-2 MW (Comp A)", "Standalone solar agricultural pump (Comp B)", "Grid agricultural pump solarisation (Comp C)"],
                "prohibited_components": ["Small public building rooftop installations"],
                "convergence_notes": "Relevant to Panchayats only if leasing Panchayat barren land under Component A, not for Panchayat office rooftops.",
            }
        ],
        "documents": [
            {"title": "Land Ownership / Panchayat Lease Record (Comp A)", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://pmkusum.mnre.gov.in"},
            {"title": "Sub-station Proximity & Feeder Feasibility Certificate", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://mnre.gov.in"},
        ],
        "sources": [
            {"source_name": "MNRE PM-KUSUM Official Guidelines", "source_url": "https://mnre.gov.in", "circular_number": "MNRE-KUSUM-2024", "published_date": "2024-01-17"}
        ],
    },
    {
        "code": "TNGECL-SOLAR",
        "name": "TNGECL (formerly TEDA) Green Energy & Public Sector Solar Facilitation",
        "government_level": "Tamil Nadu",
        "ministry_or_department": "Energy Department / Tamil Nadu Green Energy Corporation Ltd (TNGECL)",
        "sector": "Renewable Energy",
        "category": "State Renewable Facilitation",
        "objective": "Facilitate rooftop solar, energy conservation, and renewable deployment across Tamil Nadu public institutions and residential consumers.",
        "description": "TEDA was merged into Tamil Nadu Green Energy Corporation Limited (TNGECL) alongside TANGEDCO's renewable wing. TNGECL acts as State Nodal Agency for solar rooftop policy, RESCO empanelment, and state synchronization with MNRE programs. Specific state capital subsidy allocations for non-residential public buildings require verification of the latest Energy Department G.O.",
        "beneficiaries": "Tamil Nadu government departments, local bodies, public institutions, and residential consumers.",
        "application_process": "Technical facilitation, RESCO/CAPEX vendor empanelment, and TANGEDCO net-metering coordination via TNGECL / TNEB portals.",
        "application_url": "https://www.tnebltd.gov.in",
        "official_source_url": "https://www.tnebltd.gov.in",
        "status": "Verification Required",
        "is_illustrative": False,
        "tags": ["tamil nadu", "tngecl", "teda", "solar", "public buildings", "net metering", "renewable energy"],
        "eligibility_rules": [
            {
                "rule_title": "Institutional Reorganization Verification",
                "rule_type": "technical",
                "condition_text": "Following TEDA's merger into TNGECL, active state-funded capital subsidy windows for Village Panchayat public building rooftops must be verified against current FY Energy Department G.O.s.",
                "location_scope": "Tamil Nadu",
                "applicant_type": "Government Institutions / Local Bodies",
                "is_mandatory": True,
                "source_reference": "Tamil Nadu Energy Department / TNGECL Notification",
            }
        ],
        "funding_details": [
            {
                "assistance_type": "Technical Facilitation / RESCO / State Top-up (Verify G.O.)",
                "funding_pattern": "RESCO / Department Budget / State Top-up where notified (Verification Required)",
                "central_share_pct": 0.0,
                "state_share_pct": 100.0,
                "beneficiary_share_pct": 0.0,
                "financial_ceiling_inr": None,
                "ceiling_description": "Ceiling unverified post-TEDA merger into TNGECL; confirm via current TNGECL tender/circular.",
                "eligible_components": ["Technical feasibility & RESCO solar rooftop facilitation", "TANGEDCO net metering coordination"],
                "prohibited_components": ["Unapproved off-grid proprietary equipment"],
                "convergence_notes": "Use TNGECL for technical empanelment and net-metering clearances while funding capital costs via XV-FC, MPLADS, or NNT.",
            }
        ],
        "documents": [
            {"title": "TANGEDCO Service Connection & Sanctioned Load Details", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://www.tnebltd.gov.in"}
        ],
        "sources": [
            {"source_name": "TNEB / TNGECL Official Portal", "source_url": "https://www.tnebltd.gov.in", "circular_number": "TNGECL-MERGER-2024", "published_date": "2024-03-01"}
        ],
    },
    {
        "code": "JJM",
        "name": "Jal Jeevan Mission (JJM) — Har Ghar Jal",
        "government_level": "Central",
        "ministry_or_department": "Ministry of Jal Shakti (Department of Drinking Water & Sanitation)",
        "sector": "Drinking Water & Sanitation",
        "category": "Rural Water Supply",
        "objective": "Provide Functional Household Tap Connections (FHTCs) ensuring 55 LPCD potable water supply to every rural household through decentralized Gram Panchayat / Paani Samiti planning.",
        "description": "Centrally Sponsored Mission shared 50:50 between Centre and general States (like Tamil Nadu) for core infrastructure, and 60:40 for support/water quality monitoring. Implemented via Village Action Plans (VAPs) by Gram Panchayats and Village Water & Sanitation Committees (VWSC/Paani Samiti).",
        "beneficiaries": "Rural households, Village Panchayats, Schools, Anganwadi Centres, and Gram Panchayat buildings.",
        "application_process": "VWSC / Paani Samiti prepares Village Action Plan approved by Gram Sabha; integrated into District & State Action Plan on JJM-IMIS portal (TWAD Board in Tamil Nadu).",
        "application_url": "https://jaljeevanmission.gov.in",
        "official_source_url": "https://jaljeevanmission.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["drinking water", "fhtc", "village panchayat", "paani samiti", "rural water", "solar pumping"],
        "eligibility_rules": [
            {
                "rule_title": "Village Action Plan & Paani Samiti",
                "rule_type": "applicant",
                "condition_text": "Gram Panchayat must constitute a Village Water & Sanitation Committee (Paani Samiti) with minimum 50% women representation and approve a Village Action Plan in Gram Sabha.",
                "location_scope": "Rural Habitations",
                "applicant_type": "Village Panchayat / VWSC",
                "is_mandatory": True,
                "source_reference": "JJM Operational Guidelines",
            }
        ],
        "funding_details": [
            {
                "assistance_type": "Centrally Sponsored Infrastructure Grant",
                "funding_pattern": "50:50 (Centre : State) for core FHTC infrastructure in Tamil Nadu; 60:40 for WQMS/Support",
                "central_share_pct": 50.0,
                "state_share_pct": 50.0,
                "beneficiary_share_pct": 0.0,
                "financial_ceiling_inr": 5000000.0,
                "ceiling_description": "Based on approved District/State Action Plan DPR norms per village water scheme.",
                "eligible_components": ["In-village piped water supply", "School & Anganwadi tap connections", "Greywater management & source sustainability", "Water quality testing"],
                "prohibited_components": ["Non-water-supply general building electrification"],
                "convergence_notes": "Explicitly converges with 15th FC Tied Grants (drinking water) and MGNREGS (source sustainability & greywater).",
            }
        ],
        "documents": [
            {"title": "Gram Sabha Approved Village Action Plan (VAP)", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://jaljeevanmission.gov.in"},
            {"title": "VWSC / Paani Samiti Resolution", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://jaljeevanmission.gov.in"},
        ],
        "sources": [
            {"source_name": "Jal Jeevan Mission Official Guidelines (DDWS)", "source_url": "https://jaljeevanmission.gov.in", "circular_number": "JJM-OG-2019", "published_date": "2019-12-25"}
        ],
    },
    {
        "code": "SBM-G-II",
        "name": "Swachh Bharat Mission (Grameen) Phase II",
        "government_level": "Central",
        "ministry_or_department": "Ministry of Jal Shakti (Department of Drinking Water & Sanitation)",
        "sector": "Sanitation & Waste Management",
        "category": "ODF Plus & SLWM",
        "objective": "Sustain ODF status and achieve Solid and Liquid Waste Management (SLWM) across all Gram Panchayats via per-capita funding and multi-vertical convergence.",
        "description": "SBM(G) Phase II shifts SLWM funding to a per-capita basis for Gram Panchayats, funds Community Managed Sanitary Complexes (up to INR 3 Lakh), Plastic Waste Management Units, GOBARdhan, and Greywater Management with 60:40 Centre:State sharing for Tamil Nadu.",
        "beneficiaries": "Gram Panchayats and rural households.",
        "application_process": "Gram Panchayats prepare ODF Plus / SLWM Village Plans integrated with GPDP and submit through District Water & Sanitation Mission (DWSM).",
        "application_url": "https://swachhbharatmission.ddws.gov.in",
        "official_source_url": "https://ddws.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["sanitation", "slwm", "waste management", "gram panchayat", "greywater", "odf plus"],
        "eligibility_rules": [
            {
                "rule_title": "Gram Panchayat ODF Plus Plan",
                "rule_type": "location",
                "condition_text": "Applicable to rural Gram Panchayats implementing Solid & Liquid Waste Management (SLWM) or Community Sanitary Complexes.",
                "location_scope": "Rural Gram Panchayats",
                "applicant_type": "Village Panchayat",
                "is_mandatory": True,
                "source_reference": "SBM(G) Phase II Operational Guidelines",
            }
        ],
        "funding_details": [
            {
                "assistance_type": "Per-Capita SLWM & Asset Grant",
                "funding_pattern": "60:40 (Centre : State) + mandatory convergence with 15th FC Tied Grants & MGNREGS",
                "central_share_pct": 60.0,
                "state_share_pct": 40.0,
                "beneficiary_share_pct": 0.0,
                "financial_ceiling_inr": 300000.0,
                "ceiling_description": "Up to INR 3 Lakh per Community Managed Sanitary Complex (CMSC); SLWM per-capita norms based on village population.",
                "eligible_components": ["Solid & Liquid Waste Management (SLWM)", "Community Sanitary Complexes", "Plastic Waste Management Units", "Greywater soak pits & drains"],
                "prohibited_components": ["General building solarisation unrelated to waste plants"],
                "convergence_notes": "Multi-vertical convergence model with 15th FC Tied Sanitation Grants and MGNREGS unskilled labour.",
            }
        ],
        "documents": [
            {"title": "ODF Plus Village Action Plan", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://ddws.gov.in"}
        ],
        "sources": [
            {"source_name": "DDWS SBM(G) Phase II Guidelines (PIB)", "source_url": "https://ddws.gov.in", "circular_number": "SBMG-PH2-2020", "published_date": "2020-02-19"}
        ],
    },
    {
        "code": "MGNREGS",
        "name": "Mahatma Gandhi National Rural Employment Guarantee Scheme (MGNREGS)",
        "government_level": "Central",
        "ministry_or_department": "Ministry of Rural Development (MoRD)",
        "sector": "Rural Infrastructure & Governance",
        "category": "Rural Employment & Durable Assets",
        "objective": "Guarantee 100 days of wage employment per rural household while creating durable rural infrastructure assets (Schedule I Categories A–D) prioritized by Gram Sabhas.",
        "description": "Legally backed rural livelihood and asset creation program. At least 50% of works by value must be executed by Gram Panchayats. Schedule I Category D covers Gram Panchayat Bhavans, Anganwadi centres, kitchen sheds, internal roads with drains, and SLWM structures.",
        "beneficiaries": "Rural households with Job Cards and Village Panchayats creating community infrastructure.",
        "application_process": "Shelf of projects recommended by Gram Sabha, approved by Gram Panchayat/Programme Officer, geo-tagged at 3 stages via GeoMGNREGA.",
        "application_url": "https://nrega.nic.in",
        "official_source_url": "https://rural.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["mgnregs", "rural infrastructure", "panchayat bhavan", "anganwadi", "convergence", "village panchayat"],
        "eligibility_rules": [
            {
                "rule_title": "Gram Sabha Shelf of Projects & 60:40 Wage-Material Ratio",
                "rule_type": "technical",
                "condition_text": "Works must be listed in Gram Sabha approved Labour Budget / Shelf of Projects and maintain statutory 60:40 unskilled wage to material ratio at GP/Block level.",
                "location_scope": "Rural Areas",
                "applicant_type": "Village Panchayat",
                "is_mandatory": True,
                "source_reference": "MGNREGA Act Schedule I & Operational Guidelines",
            }
        ],
        "funding_details": [
            {
                "assistance_type": "Wage + Material Convergence Grant",
                "funding_pattern": "100% Central Wage Component + 75:25 (Centre:State) Material Component",
                "central_share_pct": 90.0,
                "state_share_pct": 10.0,
                "beneficiary_share_pct": 0.0,
                "financial_ceiling_inr": 2000000.0,
                "ceiling_description": "Subject to Block/GP Labour Budget & 60:40 wage-material norm.",
                "eligible_components": ["Panchayat Bhavan & Anganwadi civil construction", "Rural connectivity & drains", "Water conservation & NRM works", "Compost & soak pits"],
                "prohibited_components": ["Machinery replacing manual labour", "Standalone electrical/solar equipment without wage ratio balance"],
                "convergence_notes": "Converges with PMAY-G, Kalaignarin Kanavu Illam, JJM, SBM(G), and AGAMT-II for civil & unskilled labour components.",
            }
        ],
        "documents": [
            {"title": "Gram Sabha Approved Labour Budget Resolution", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://nrega.nic.in"},
            {"title": "GeoMGNREGA Pre-Execution Geo-Tagged Photo", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://nrega.nic.in"},
        ],
        "sources": [
            {"source_name": "Ministry of Rural Development (MoRD) MGNREGS Guidelines", "source_url": "https://rural.gov.in", "circular_number": "MGNREGA-SCH-I", "published_date": "2023-01-10"}
        ],
    },
    {
        "code": "RGSA",
        "name": "Rashtriya Gram Swaraj Abhiyan (RGSA)",
        "government_level": "Central",
        "ministry_or_department": "Ministry of Panchayati Raj (MoPR)",
        "sector": "Rural Infrastructure & Governance",
        "category": "Panchayat Capacity Building & E-Governance",
        "objective": "Strengthen Panchayati Raj Institutions for SDG localization, elected representative training, e-governance computers, and Gram Panchayat Bhavans with CSC co-location.",
        "description": "Demand-driven Centrally Sponsored Scheme funded 60:40 (Centre:State) in general states like Tamil Nadu based on approved Annual Action Plans (AAPs). Supports capacity building, Gram Panchayat Bhawans (prioritizing Panchayats without buildings), CSC co-location, and eGramSwaraj IT hardware.",
        "beneficiaries": "Gram Panchayats, Elected Representatives, Panchayat functionaries, and State Panchayat Training Institutes.",
        "application_process": "States submit Annual Action Plans (AAPs) to MoPR Central Empowered Committee for approval.",
        "application_url": "https://rgsa.gov.in",
        "official_source_url": "https://panchayat.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["panchayat bhavan", "e-governance", "capacity building", "csc", "village panchayat"],
        "eligibility_rules": [
            {
                "rule_title": "Approved State Annual Action Plan (AAP)",
                "rule_type": "applicant",
                "condition_text": "Panchayat infrastructure and IT support must be included in the State's approved RGSA Annual Action Plan.",
                "location_scope": "Rural Gram Panchayats",
                "applicant_type": "State RD&PR / Gram Panchayat",
                "is_mandatory": True,
                "source_reference": "Revamped RGSA Guidelines, MoPR",
            }
        ],
        "funding_details": [
            {
                "assistance_type": "Centrally Sponsored Grant",
                "funding_pattern": "60:40 (Centre : State) for Tamil Nadu",
                "central_share_pct": 60.0,
                "state_share_pct": 40.0,
                "beneficiary_share_pct": 0.0,
                "financial_ceiling_inr": 2000000.0,
                "ceiling_description": "Targeted norms for new GP Bhawan construction & IT hardware per approved AAP.",
                "eligible_components": ["Gram Panchayat Bhawan construction (where absent)", "Computers & e-governance peripherals", "PRI training & GPDP facilitation"],
                "prohibited_components": ["Recurring utility bills"],
                "convergence_notes": "Can co-locate Common Service Centres (CSCs) inside Panchayat Bhavans and complement MGNREGS building works.",
            }
        ],
        "documents": [
            {"title": "State Annual Action Plan (AAP) Approval Extract", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://rgsa.gov.in"}
        ],
        "sources": [
            {"source_name": "Ministry of Panchayati Raj RGSA Portal", "source_url": "https://rgsa.gov.in", "circular_number": "RGSA-2022-26", "published_date": "2022-04-13"}
        ],
    },
    {
        "code": "PMAY-G",
        "name": "Pradhan Mantri Awaas Yojana - Gramin (PMAY-G)",
        "government_level": "Central",
        "ministry_or_department": "Ministry of Rural Development (MoRD)",
        "sector": "Rural Housing",
        "category": "Rural Beneficiary Housing",
        "objective": "Provide pucca houses with basic amenities to eligible houseless and kutcha-house rural households.",
        "description": "Provides unit assistance of INR 1.20 Lakh in plain areas (60:40 Centre:State sharing in Tamil Nadu), converged with 90–95 person-days of MGNREGA wage support and INR 12,000 toilet assistance under SBM(G).",
        "beneficiaries": "Eligible rural households identified via SECC / Awaas+ deprivation lists.",
        "application_process": "Beneficiary verification by Gram Sabha, geo-tagged registration on AwaasSoft, and DBT installment release.",
        "application_url": "https://pmayg.nic.in",
        "official_source_url": "https://rural.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["housing", "rural", "pmay-g", "dbt", "convergence"],
        "eligibility_rules": [
            {
                "rule_title": "SECC / Awaas+ Rural Beneficiary List",
                "rule_type": "income",
                "condition_text": "Only rural households without a pucca house listed in verified SECC/Awaas+ priority lists approved by Gram Sabha are eligible.",
                "location_scope": "Rural Areas",
                "applicant_type": "Individual Rural Household",
                "is_mandatory": True,
                "source_reference": "PMAY-G Framework for Implementation",
            }
        ],
        "funding_details": [
            {
                "assistance_type": "DBT Housing Unit Assistance",
                "funding_pattern": "60:40 (Centre : State) on INR 1.20 Lakh unit cost + MGNREGS & SBM-G convergence",
                "central_share_pct": 60.0,
                "state_share_pct": 40.0,
                "beneficiary_share_pct": 0.0,
                "financial_ceiling_inr": 120000.0,
                "ceiling_description": "INR 1,20,000 per house in plain areas (plus 90-95 MGNREGA person-days and INR 12,000 IHHL).",
                "eligible_components": ["Individual rural pucca house construction"],
                "prohibited_components": ["Public/institutional buildings", "Commercial structures"],
                "convergence_notes": "Mandatory convergence with MGNREGS and SBM(G) for toilet and wage components.",
            }
        ],
        "documents": [
            {"title": "Awaas+ / SECC Inclusion & Gram Sabha Approval", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://pmayg.nic.in"}
        ],
        "sources": [
            {"source_name": "MoRD PMAY-G Guidelines (PIB)", "source_url": "https://pmayg.nic.in", "circular_number": "PMAYG-FFI", "published_date": "2023-08-01"}
        ],
    },
    {
        "code": "KKI-TN",
        "name": "Kalaignarin Kanavu Illam (Tamil Nadu Rural Housing Scheme)",
        "government_level": "Tamil Nadu",
        "ministry_or_department": "Rural Development & Panchayat Raj Department, Govt of Tamil Nadu",
        "sector": "Rural Housing",
        "category": "State Rural Housing",
        "objective": "Achieve a Hut-Free Tamil Nadu by 2030 by replacing vulnerable thatched huts with permanent 360 sq.ft. concrete houses.",
        "description": "Flagship Tamil Nadu state rural housing scheme constructing 8 lakh houses over 6 years at a unit cost of INR 3.50 Lakh per house (including MGNREGS and SBM convergence components), requiring minimum 300 sq.ft. RCC roofing and valid house-site patta.",
        "beneficiaries": "Rural low-income families living in huts listed in the Housing for All survey in Tamil Nadu.",
        "application_process": "Selection through Village Panchayat Housing for All list verified at Block/District level; DBT release in stages via TNRD portal.",
        "application_url": "https://www.tnrd.tn.gov.in",
        "official_source_url": "https://www.tnrd.tn.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["tamil nadu", "rural housing", "hut-free", "dbt", "convergence"],
        "eligibility_rules": [
            {
                "rule_title": "Hut-Dweller & Valid Patta Requirement",
                "rule_type": "asset",
                "condition_text": "Beneficiary must live in a thatched/temporary hut in a Village Panchayat, hold a valid house site patta, and have no pucca house.",
                "location_scope": "Tamil Nadu Village Panchayats",
                "applicant_type": "Individual Rural Household",
                "is_mandatory": True,
                "source_reference": "TNRD Kalaignarin Kanavu Illam G.O.",
            }
        ],
        "funding_details": [
            {
                "assistance_type": "State DBT Housing Unit Grant",
                "funding_pattern": "INR 3.50 Lakh/house (State Grant + MGNREGS & SBM convergence)",
                "central_share_pct": 10.0,
                "state_share_pct": 90.0,
                "beneficiary_share_pct": 0.0,
                "financial_ceiling_inr": 350000.0,
                "ceiling_description": "Structured at INR 3.50 Lakh per 360 sq.ft. permanent concrete house.",
                "eligible_components": ["360 sq.ft. RCC concrete rural house construction"],
                "prohibited_components": ["Thatch or asbestos roofing", "Public institutional buildings"],
                "convergence_notes": "Converges with MGNREGS person-days and SBM(G) household latrine grants.",
            }
        ],
        "documents": [
            {"title": "House Site Patta Copy & Housing for All Verification", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://www.tnrd.tn.gov.in"}
        ],
        "sources": [
            {"source_name": "TNRD Tamil Nadu State Schemes Portal", "source_url": "https://www.tnrd.tn.gov.in", "circular_number": "RDPR-KKI-2024", "published_date": "2024-03-10"}
        ],
    },
    {
        "code": "PMGSY-III",
        "name": "Pradhan Mantri Gram Sadak Yojana - Phase III (PMGSY-III)",
        "government_level": "Central",
        "ministry_or_department": "Ministry of Rural Development (MoRD)",
        "sector": "Rural Roads & Connectivity",
        "category": "Rural Road Upgradation",
        "objective": "Consolidate existing rural road networks by upgrading Through Routes and Major Rural Links connecting habitations to agricultural markets, schools, and hospitals.",
        "description": "Centrally Sponsored Scheme funded 60:40 (Centre:State) in general states including Tamil Nadu, focusing on upgrading existing rural link roads based on GIS/OMMAS traffic and facility scoring.",
        "beneficiaries": "Rural habitations, Village Panchayats, and agricultural producers.",
        "application_process": "District Panchayat / State Rural Roads Agency prepares DPRs on OMMAS portal for MoRD Empowered Committee approval.",
        "application_url": "https://omms.nic.in",
        "official_source_url": "https://rural.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["rural roads", "connectivity", "pmgsy", "infrastructure"],
        "eligibility_rules": [
            {
                "rule_title": "OMMAS Candidate Road Prioritization",
                "rule_type": "technical",
                "condition_text": "Road stretch must qualify in the District Rural Roads Plan (DRRP) candidate list as a Through Route or Major Rural Link.",
                "location_scope": "Rural Districts",
                "applicant_type": "State Rural Roads Agency / District Panchayat",
                "is_mandatory": True,
                "source_reference": "PMGSY-III Guidelines, MoRD",
            }
        ],
        "funding_details": [
            {
                "assistance_type": "Centrally Sponsored Capital Works Grant",
                "funding_pattern": "60:40 (Centre : State) for Tamil Nadu",
                "central_share_pct": 60.0,
                "state_share_pct": 40.0,
                "beneficiary_share_pct": 0.0,
                "financial_ceiling_inr": 10000000.0,
                "ceiling_description": "Based on State Schedule of Rates (SoR) DPR norms per km.",
                "eligible_components": ["Rural link road strengthening", "Cross-drainage culverts"],
                "prohibited_components": ["Building solarisation", "Urban municipal streets"],
                "convergence_notes": "Complemented by Tamil Nadu's MGSMT for Panchayat Union and Village Panchayat roads not covered in PMGSY-III.",
            }
        ],
        "documents": [
            {"title": "OMMAS DPR & Traffic Survey Report", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://omms.nic.in"}
        ],
        "sources": [
            {"source_name": "MoRD / PIB PMGSY-III Funding Guidelines", "source_url": "https://rural.gov.in", "circular_number": "PMGSY-III-2019", "published_date": "2019-07-10"}
        ],
    },
    {
        "code": "MGSMT-TN",
        "name": "Mudhalvarin Grama Salaigal Membattu Thittam (MGSMT)",
        "government_level": "Tamil Nadu",
        "ministry_or_department": "Rural Development & Panchayat Raj Department, Govt of Tamil Nadu",
        "sector": "Rural Roads & Connectivity",
        "category": "State Rural Road Strengthening",
        "objective": "Strengthen and upgrade vital Panchayat Union (PU) and Village Panchayat (VP) roads with multi-year maintenance across Tamil Nadu.",
        "description": "Flagship Tamil Nadu State Rural Road program targeting BT/CC upgradation of Panchayat Union and Village Panchayat roads that connect habitations, schools, and PHCs.",
        "beneficiaries": "Village Panchayats and Panchayat Unions across Tamil Nadu.",
        "application_process": "Proposals prioritized at Block/District level by RD&PR Engineers and sanctioned via TNRD annual road packages.",
        "application_url": "https://www.tnrd.tn.gov.in",
        "official_source_url": "https://www.tnrd.tn.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["tamil nadu", "rural roads", "panchayat union", "village panchayat"],
        "eligibility_rules": [
            {
                "rule_title": "Panchayat Road Classification",
                "rule_type": "asset",
                "condition_text": "Must be a vested Panchayat Union or Village Panchayat road requiring BT/CC upgradation without overlapping PMGSY stretches.",
                "location_scope": "Tamil Nadu Rural Districts",
                "applicant_type": "Panchayat Union / Village Panchayat",
                "is_mandatory": True,
                "source_reference": "TNRD MGSMT Annual G.O.",
            }
        ],
        "funding_details": [
            {
                "assistance_type": "100% State Capital Grant",
                "funding_pattern": "100% State Government Grant (RD&PR Dept)",
                "central_share_pct": 0.0,
                "state_share_pct": 100.0,
                "beneficiary_share_pct": 0.0,
                "financial_ceiling_inr": 8000000.0,
                "ceiling_description": "Package-wise sanction per District / Block based on road length.",
                "eligible_components": ["Panchayat Union & Village Panchayat road strengthening", "Side drains & culverts"],
                "prohibited_components": ["Non-road building electrification"],
                "convergence_notes": "Avoids stretches already sanctioned under PMGSY-III or NABARD RIDF.",
            }
        ],
        "documents": [
            {"title": "Road Asset Register Extract & Technical Estimate", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://www.tnrd.tn.gov.in"}
        ],
        "sources": [
            {"source_name": "TNRD State Schemes Portal", "source_url": "https://www.tnrd.tn.gov.in", "circular_number": "RDPR-MGSMT", "published_date": "2023-05-12"}
        ],
    },
    {
        "code": "AMRUT-2",
        "name": "Atal Mission for Rejuvenation and Urban Transformation 2.0 (AMRUT 2.0)",
        "government_level": "Central",
        "ministry_or_department": "Ministry of Housing and Urban Affairs (MoHUA)",
        "sector": "Drinking Water & Sanitation",
        "category": "Urban Water & Rejuvenation",
        "objective": "Achieve universal coverage of water supply in all statutory towns, rejuvenate water bodies, and promote circular economy of water in Urban Local Bodies.",
        "description": "Funded with Central share of 50% for cities <1 lakh population (45% State, 5% ULB), 33.33% for cities 1 lakh–1M (62.67% State, 5% ULB), and 25% for million-plus cities (65% State, 10% ULB). Strictly for Urban Local Bodies.",
        "beneficiaries": "Statutory Towns, Municipalities, and Municipal Corporations (Urban Local Bodies).",
        "application_process": "ULBs prepare City Water Balance Plans and State Water Action Plans (SWAP) routed through Single Nodal Agency (SNA) on AMRUT portal.",
        "application_url": "https://amrut.gov.in",
        "official_source_url": "https://mohua.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["urban", "municipality", "water supply", "ulb", "amrut"],
        "eligibility_rules": [
            {
                "rule_title": "Urban Local Body (ULB) Restriction",
                "rule_type": "location",
                "condition_text": "Restricted strictly to Urban Local Bodies / statutory towns; rural Village Panchayats are ineligible.",
                "location_scope": "Urban Local Bodies Only",
                "applicant_type": "Municipality / Municipal Corporation",
                "is_mandatory": True,
                "source_reference": "MoHUA AMRUT 2.0 Operational Guidelines",
            }
        ],
        "funding_details": [
            {
                "assistance_type": "Centre-State-ULB Shared Capital Grant",
                "funding_pattern": "50:45:5 (<1L towns) | 33.33:62.67:5 (1L-1M) | 25:65:10 (>1M cities)",
                "central_share_pct": 50.0,
                "state_share_pct": 45.0,
                "beneficiary_share_pct": 5.0,
                "financial_ceiling_inr": 50000000.0,
                "ceiling_description": "Tied to State Water Action Plan (SWAP) allocation & urban reform milestones.",
                "eligible_components": ["Urban piped water supply", "Water body rejuvenation", "Wastewater recycling"],
                "prohibited_components": ["Rural Village Panchayat projects"],
                "convergence_notes": "Can converge with Tamil Nadu's KNMT in Municipalities and Town Panchayats.",
            }
        ],
        "documents": [
            {"title": "City Water Balance Plan & SWAP Approval", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://amrut.gov.in"}
        ],
        "sources": [
            {"source_name": "MoHUA AMRUT 2.0 Official Guidelines", "source_url": "https://mohua.gov.in", "circular_number": "AMRUT-2.0-2021", "published_date": "2021-10-01"}
        ],
    },
    {
        "code": "KNMT-TN",
        "name": "Kalaignar Nagarpura Membattu Thittam (KNMT)",
        "government_level": "Tamil Nadu",
        "ministry_or_department": "Municipal Administration & Water Supply Dept / TUFIDCO, Govt of Tamil Nadu",
        "sector": "Urban Infrastructure & Governance",
        "category": "Municipal & Town Panchayat Infrastructure",
        "objective": "Bridge critical civic and community infrastructure gaps in Tamil Nadu Municipalities, Town Panchayats, and eligible Corporations (excluding Greater Chennai).",
        "description": "Governed by G.O. (Ms) No. 71 (MAWS Dept), KNMT funds roads, street lights, water supply, modern libraries, markets, parks, and community halls in Urban Local Bodies with TUFIDCO as nodal monitoring agency.",
        "beneficiaries": "Town Panchayats, Municipalities, and eligible Corporations in Tamil Nadu.",
        "application_process": "ULBs conduct ward-wise infrastructure gap surveys, formulate Urban Development Plans (UDP), and submit via TUFIDCO for State sanction.",
        "application_url": "https://www.tn.gov.in",
        "official_source_url": "https://www.tn.gov.in",
        "status": "Active",
        "is_illustrative": False,
        "tags": ["tamil nadu", "urban", "town panchayat", "municipality", "libraries", "street lights"],
        "eligibility_rules": [
            {
                "rule_title": "Urban Local Body Jurisdiction",
                "rule_type": "location",
                "condition_text": "Applicable to Tamil Nadu Town Panchayats, Municipalities, and eligible Corporations; Village Panchayats under RD&PR are covered under AGAMT-II instead.",
                "location_scope": "Tamil Nadu Urban Local Bodies (excl. Greater Chennai)",
                "applicant_type": "Town Panchayat / Municipality",
                "is_mandatory": True,
                "source_reference": "G.O. (Ms) No. 71, MAWS Dept, Govt of Tamil Nadu",
            }
        ],
        "funding_details": [
            {
                "assistance_type": "State Urban Infrastructure Grant",
                "funding_pattern": "State Grant routed via TUFIDCO (with ULB share where applicable)",
                "central_share_pct": 0.0,
                "state_share_pct": 90.0,
                "beneficiary_share_pct": 10.0,
                "financial_ceiling_inr": 10000000.0,
                "ceiling_description": "Sanctioned per Urban Development Plan priority works by MAWS / TUFIDCO.",
                "eligible_components": ["Modern digital libraries", "Street lighting & civic amenities", "Markets, parks & community halls"],
                "prohibited_components": ["Rural Village Panchayat assets"],
                "convergence_notes": "Converges with AMRUT 2.0 in statutory Municipalities & Town Panchayats.",
            }
        ],
        "documents": [
            {"title": "Ward-Wise Infrastructure Survey & ULB Council Resolution", "document_type": "Required Application Doc", "is_required": True, "source_url": "https://www.tn.gov.in"}
        ],
        "sources": [
            {"source_name": "MAWS Dept G.O. (Ms) No. 71 / Govt of Tamil Nadu", "source_url": "https://www.tn.gov.in", "circular_number": "G.O.(Ms) No.71-MAWS", "published_date": "2022-05-20"}
        ],
    },
    {
        "code": "CMSPGHS-TN",
        "name": "Chief Minister's Solar Powered Green House Scheme (CMSPGHS) [Historical / Subsumed]",
        "government_level": "Tamil Nadu",
        "ministry_or_department": "Rural Development & Panchayat Raj Department, Govt of Tamil Nadu",
        "sector": "Rural Housing",
        "category": "Historical Solar Housing Reference",
        "objective": "Provide 300 sq.ft. solar-lit green houses for rural poor families with integrated TEDA solar home lighting systems.",
        "description": "Pioneering Tamil Nadu green housing initiative (INR 2.10 Lakh/unit with solar home lighting). Rural housing focus in Tamil Nadu has subsequently transitioned to Kalaignarin Kanavu Illam. Retained in SchemePilot with status 'Under Revision' for historical reference and legacy audit checks.",
        "beneficiaries": "Legacy rural green house beneficiaries in Tamil Nadu.",
        "application_process": "Superseded by Kalaignarin Kanavu Illam for new sanctions; verify legacy pending units with District DRDA.",
        "application_url": "https://www.tnrd.tn.gov.in",
        "official_source_url": "https://www.tnrd.tn.gov.in",
        "status": "Under Revision",
        "is_illustrative": False,
        "tags": ["tamil nadu", "solar", "housing", "legacy", "teda"],
        "eligibility_rules": [
            {
                "rule_title": "Legacy / Transition Verification",
                "rule_type": "applicant",
                "condition_text": "New rural housing sanctions in Tamil Nadu are currently routed through Kalaignarin Kanavu Illam; verify active status before citing CMSPGHS.",
                "location_scope": "Tamil Nadu Rural Districts",
                "applicant_type": "Individual Rural Household",
                "is_mandatory": True,
                "source_reference": "TNRD Housing Scheme Archives",
            }
        ],
        "funding_details": [
            {
                "assistance_type": "Legacy State Housing + Solar Kit",
                "funding_pattern": "100% State Grant (Historical INR 2.10 Lakh/unit)",
                "central_share_pct": 0.0,
                "state_share_pct": 100.0,
                "beneficiary_share_pct": 0.0,
                "financial_ceiling_inr": 210000.0,
                "ceiling_description": "Historical unit cost INR 2.10 Lakh inclusive of solar home lighting system.",
                "eligible_components": ["300 sq.ft. residential green house + solar home lighting"],
                "prohibited_components": ["New public building solarisation"],
                "convergence_notes": "Transitioned to Kalaignarin Kanavu Illam.",
            }
        ],
        "documents": [
            {"title": "DRDA Legacy Sanction Verification Note", "document_type": "Official Guideline", "is_required": True, "source_url": "https://www.tnrd.tn.gov.in"}
        ],
        "sources": [
            {"source_name": "TNRD CMSPGHS Portal Archive", "source_url": "https://www.tnrd.tn.gov.in", "circular_number": "TNRD-CMSPGHS", "published_date": "2018-06-01"}
        ],
    },
]
