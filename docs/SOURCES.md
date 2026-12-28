# IndiaMeter Source Registry (Initial Research Set)

This is a discovery and prioritisation register, not confirmation that all datasets can be mirrored or redistributed. Before ingestion, check exact release, terms of use, data dictionaries, update cadence and geography.

| Source / platform | Potential coverage | IndiaMeter use | Important caveat |
|---|---|---|---|
| MoSPI / NSO | HCES, PLFS, national accounts, surveys | Consumption, labour, economy | Preserve survey round, design and release vintage |
| NFHS / IIPS / MoHFW | NFHS-6 and earlier rounds | Health, nutrition, household conditions | Indicator-specific geography and precision |
| NITI Aayog / UNDP / OPHI | National MPI | MPI benchmark and components | Keep report vintage and method |
| UNDP HDR | HDI, IHDI, GDI, GII, PHDI | International benchmark | Country-level coverage for many measures |
| India Policy Insights | District/constituency indicators | Complementary spatial data | Inspect estimates, source methods and boundary crosswalks |
| India Data Portal | LGD-mapped datasets | Source discovery and geo harmonisation | Validate each dataset independently |
| India Observatory | Ecological and socioeconomic data | Spatial/historical reference | Review dataset attribution and licences |
| CPCB / SPCBs | Air and water observations | Environmental indicators | Stations are not automatically district averages |
| IMD | Weather, rainfall and climate data | Climate and exposure indicators | Preserve aggregation and baseline period |
| CGWB | Groundwater assessment | Water stress indicators | Assessment unit may differ from district |
| FSI / MoEFCC | Forest and ecological data | Land cover and ecosystem indicators | Preserve report vintage and classification |
| NCRB | Crime data | Safety indicators | Reporting and classification differences |
| MoRTH | Road transport and safety | Road fatalities / infrastructure | Denominator and geography matter |
| RSF | World Press Freedom Index | Country benchmark | Not district-level |
| Free Speech Collective | State/year incident tracker | Press freedom incident explorer | Verification, coverage and reclassification caveats |

## Research references

- India Policy Insights, Harvard Geographic Insights: https://geographicinsights.iq.harvard.edu/india
- NITI Aayog, India Policy Insights: https://www.niti.gov.in/key-initiatives/india-policy-insights
- India Policy Insights dataset description, Scientific Data (2025): https://www.nature.com/articles/s41597-025-05923-8
- India Data Portal documentation: https://devdocs.indiadataportal.com/
- UNDP India, National MPI Progress Review 2023: https://www.undp.org/india/national-multidimensional-poverty-index-progress-review-2023
- PIB, Social Progress Index for States and Districts of India: https://www.pib.gov.in/PressReleasePage.aspx?PRID=1885126
- UNDP HDI data centre: https://hdr.undp.org/data-center/human-development-index
- India Observatory: https://indiaobservatory.org/
- RSF methodology: https://rsf.org/en/methodology-used-compiling-world-press-freedom-index-2026
- NFHS portal: https://www.nfhsiips.in/nfhsuser/index.php
- MoSPI HCES 2023–24 catalogue: https://microdata.gov.in/nada/index.php/catalog/237

## Source ingestion checklist

- [ ] Exact dataset/release located
- [ ] Licence and reuse rights reviewed
- [ ] Reference period and publication date recorded
- [ ] Data dictionary and units documented
- [ ] Geography level and identifiers checked
- [ ] Survey design / uncertainty recorded where applicable
- [ ] Raw snapshot and checksum retained
- [ ] Validation rules and test fixtures written
- [ ] Indicator passport completed
- [ ] Human review passed before publication


## Live connector implementation

The repository now includes three executable source adapters under `backend/connectors/`:

| Connector | Access | Output | Geography scope | Key caveat |
|---|---|---|---|---|
| World Bank WDI v2 | Public, no API key | Raw JSON snapshots + normalized observation CSV | India national series only | Never copy national estimates to state/district |
| data.gov.in OGD API | Free account/API key | Raw JSON snapshots | Dataset-specific | Every resource has its own schema, resource ID, update cycle and reuse terms |
| geoBoundaries gbOpen | Public, no API key | GeoJSON-derived geography CSV + metadata manifest | ADM1/ADM2 | Boundary year/source/licence vary; validate against current LGD before joining |

### World Bank WDI adapter

The API provides access to thousands of development time series without API keys. IndiaMeter currently maps a first batch of national series:
- GNI per capita, PPP: `NY.GNP.PCAP.PP.CD`
- Life expectancy at birth: `SP.DYN.LE00.IN`
- Population: `SP.POP.TOTL`
- Under-five mortality: `SH.DYN.MORT`
- GDP per capita, PPP: `NY.GDP.PCAP.PP.CD`
- PM2.5 exposure: `EN.ATM.PM25.MC.M3`
- Female labour force participation: `SL.TLF.CACT.FE.ZS`
- Adult literacy: `SE.ADT.LITR.ZS`
- Under-five stunting and wasting: `SH.STA.STNT.ZS`, `SH.STA.WAST.ZS`

The API may return null for some years/series. Nulls are omitted from the normalized CSV, never imputed as zero. Each row is labelled `source_estimate` and enters IndiaMeter as a draft.

### OGD India adapter and credential

The OGD API requires a free account-generated API key and a resource ID per dataset. Add the key to `backend/.env` as `DATA_GOV_IN_API_KEY`; do not commit it, put it in a `NEXT_PUBLIC_*` variable or expose it in browser requests. The generic adapter downloads raw JSON only. A human must inspect the dataset's schema and terms before a mapping is created.

### Geography policy

geoBoundaries publishes administrative boundaries with source metadata. The current India ADM1 endpoint reports a 2011 boundary vintage and the current ADM2 endpoint reports a 2021 boundary vintage, with different underlying sources/licences. These are not a single synchronized current LGD boundary release. IndiaMeter stores this metadata and requires a separate LGD crosswalk before attaching administrative statistics.
