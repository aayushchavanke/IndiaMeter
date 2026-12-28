# IndiaMeter Product Requirements Document

**Version:** 1.0  
**Product:** IndiaMeter — The India Development Observatory  
**Status:** Working product specification  
**North star:** Understand India's development and quality of life through transparent, comparable and geographically meaningful evidence.

## 1. Product thesis

IndiaMeter is a public-interest data observatory for exploring development across India from national to state, district and, where evidence supports it, city/municipality/ward level. The product combines official statistics, household surveys, administrative datasets, research and carefully curated civic data in a common versioned indicator system.

It is an observatory, not simply a ranking website. It must show what is happening, how it has changed, where differences exist, what is not measured adequately and how strong the evidence is.

## 2. Differentiators

1. **District DNA:** comprehensive multi-domain district profile.
2. **Trust & Evidence Layer:** indicator passports, source versions, lineage and quality profile.
3. **Development Time Machine:** historical change with comparable-period warnings.
4. **Data Gap Observatory:** visible stale, missing, suppressed and low-resolution data.
5. **Inequality Lens:** valid subgroup comparisons where surveys support them.
6. **Development Relationship Explorer:** descriptive analytics with no unsupported causal claims.
7. **Ask IndiaMeter:** natural-language querying grounded in published observations.
8. **Methodology Playground:** transparent custom-index and sensitivity analysis.
9. **Open Research API:** versioned downloads and API access.
10. **City and ward observatory:** urban service and quality-of-life data where robust.

## 3. Users

Citizens/students; researchers; journalists; civil-society organisations; policymakers; developers and data journalists.

## 4. Twelve domains

1. Education
2. Health & nutrition
3. Economy & income
4. Poverty & living standards
5. Happiness & well-being
6. Freedom & democracy
7. Press freedom
8. Environment
9. Governance
10. Safety & equality
11. Infrastructure
12. Science & innovation

HDI, MPI, SPI, GDI, GII, SDG indices, Gini and PHDI are cross-cutting benchmarks/constructs, not separate domains. GDP, GNI and Gini are statistical measures, not all composite indices.

## 5. MVP scope

- India-wide versioned geography catalogue.
- Versioned indicator registry and source registry.
- At least 20 validated indicators/series across multiple domains before public beta; do not count mock fixtures.
- National/state/district browsing, with coverage displayed at every geography.
- Map-first explorer, District DNA, comparison, trend charts and indicator passports.
- Official HDI/MPI/SPI benchmark views with exact vintage and producer.
- Coverage/freshness dashboard.
- CSV export and read-only API foundation.
- Development fixtures visibly labelled and excluded from any production statistics.

## 6. Out of scope for MVP

- Universal all-district composite rank.
- Unsupported state-to-district downscaling.
- Causal policy-impact claims from simple before/after comparisons.
- Live municipal/ward coverage as a launch dependency.
- Individual-level health data or personal identifiers.
- Unmoderated citizen data publishing.

## 7. Key functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-001 | Search geography and navigate versioned hierarchy | P0 |
| FR-002 | Versioned indicator and source registries | P0 |
| FR-003 | Indicator passports and data lineage | P0 |
| FR-004 | Choropleth map with legend, period and missingness | P0 |
| FR-005 | District DNA with six evidence-backed dimensions | P0 |
| FR-006 | Compare geography and time with compatibility checks | P0 |
| FR-007 | Historical series with source/definition breaks | P0 |
| FR-008 | Coverage and freshness observatory | P0 |
| FR-009 | Official HDI/MPI/SPI benchmark pages | P0 |
| FR-010 | Download dataset with metadata and attribution | P0 |
| FR-011 | Read-only public API | P1 |
| FR-012 | Inequality lens and distribution explorer | P1 |
| FR-013 | Relationship explorer | P1 |
| FR-014 | Ask IndiaMeter grounded assistant | P1 |
| FR-015 | Methodology playground | P1 |
| FR-016 | City/ward pilot and contributions | P2 |

## 8. Non-negotiable measurement rules

- Missing is not zero.
- Never invent geographic estimates.
- Keep official and IndiaMeter-derived indices distinct.
- Preserve definition, source and geography versions.
- Display source reference period, publication, retrieval and processing dates separately.
- Do not rank places when coverage/comparability thresholds are unmet.
- Correlation is not causation.
- Show denominator, population universe, unit and uncertainty where available.
- Respect licences and statistical disclosure constraints.

## 9. Success measures

- 100% of published observations resolve to source version, indicator version, geography version and reference period.
- 100% of published derived values are reproducible from versioned inputs/code.
- All States/UTs represented in geography registry; data coverage independently disclosed.
- Public beta has 20+ validated indicators/series, not mock data.
- Users can find a district, compare an indicator and verify its source without assistance.
- Every source has a cadence and monitored ingestion state.
