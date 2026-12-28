# IndiaMeter Data Model

The initial schema is designed around immutable source versions and versioned geography/indicator definitions. Public observations must be traceable to all three.

## Core entities

### geographies
- id (UUID)
- canonical_code (LGD or other explicitly defined system)
- name, level, parent_id
- valid_from, valid_to
- boundary_version
- geometry reference / PostGIS geometry

### geography_crosswalks
- from_geography_id, to_geography_id
- method, allocation_weights
- validity period, source, notes

### sources / source_versions
- source_id, publisher, dataset_name, URL, licence, cadence
- source_version_id, release_date, retrieved_at, checksum, raw_uri, schema_version

### indicators
- indicator_id, version, domain, name, definition
- unit, polarity, numerator, denominator, population_universe
- methodology, reference_standard, licence notes

### observations
- id, indicator_id, indicator_version
- geography_id, period_start, period_end
- value, numerator, denominator
- estimate_type (observed, survey, administrative, modelled, derived)
- source_version_id, status

### observation_quality
- observation_id
- uncertainty, sample_size, confidence interval / standard error
- source_authority, recency, geographic_fit, precision, completeness, comparability
- caveat flags

### transformations
- transformation_id, code_version, parameters
- input observation/source versions, output version, executed_at

### composite_indices / index_components / index_calculations
- definition and producer
- component indicators, weights, normalisation and aggregation
- geography, period, score and coverage

### survey_metadata
- survey design, weights, strata, PSU
- target universe, fieldwork dates, sample notes

### press_incidents (optional separate domain model)
- incident date, state/district if verifiable, category, verification status
- evidence links and source records

## Required observation states

- draft
- validated
- published
- suppressed
- superseded
- rejected

## Missingness reason codes

- not_collected
- not_published
- suppressed
- unavailable
- not_applicable
- ingestion_error
- unknown

## Data integrity constraints

- A published observation must have a valid indicator version, geography version, source version and reference period.
- Missing values remain null with a reason code; never replace with zero by default.
- A district observation cannot be created from a state observation by simple duplication.
- Derived records must include transformation/code version and source observations.
