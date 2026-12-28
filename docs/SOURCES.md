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
