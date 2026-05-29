# Spot Check Examples (Structured + Unstructured)

These examples were extracted from the generated full dataset under `generated_data/full` on 2026-05-29.

## 1. Work package traceability

- Document: `DOC-DRA-00000005` (drawing)
- Title: `Drawing for SUB-WM-00005`
- Approval status: `under_review`
- Document relationship:
  - `document_link_id`: `DLINK-000000005`
  - `related_entity_type`: `work_order`
  - `related_entity_id`: `WO-2026-000005`
  - `relationship_type`: `supersedes`
  - `link_confidence`: `0.96`
  - `regulatory_relevance`: `true`
- Structured links:
  - Work order: `WO-2026-000005` (`reactive`, `in_progress`, asset `SUB-WM-00005`, engineer `ENG-00005`)
  - Engineer: `ENG-00005` (`Lewis Lewis`, trade `HV Electrical`, region `West Midlands`)
  - Asset: `SUB-WM-00005` (`Kirkby 132/66kV`)
  - Incident on asset: `INC-2026-00005` (cause `equipment_failure`, duration `115` minutes)
- Unstructured chunk sample:
  - `chunk_id`: `chunk-000000005`
  - `text_preview`: "Drawing guidance for SUB-WM-00005 covering control steps, responsibilities, and evidence requirements..."
  - `extraction_confidence`: `0.852`

## 2. Capital project linkage

- Document: `DOC-PRO-00000006` (procedure)
- Title: `Procedure for SUB-EA-00006`
- Document relationship:
  - `document_link_id`: `DLINK-000000006`
  - `related_entity_type`: `project`
  - `related_entity_id`: `CAPEX-EA-0006`
  - `relationship_type`: `supersedes`
  - `link_confidence`: `0.8`
  - `regulatory_relevance`: `false`
- Structured links:
  - Project: `CAPEX-EA-0006` (`East of England BESS Connection`, status `pipeline`, approved budget `779.4` gbpm)
  - Renewable site: `null` on this record
  - Connection substation: `null` on this record
- Unstructured chunk sample:
  - `chunk_id`: `chunk-000000006`
  - `text_preview`: "Procedure guidance for utility operations covering control steps, responsibilities, and evidence requirements..."

## 3. Customer correspondence to metering and usage

- Document: `DOC-DRA-00000007` (drawing)
- Title: `Drawing for SUB-SE-00007`
- Document relationship:
  - `document_link_id`: `DLINK-000000007`
  - `related_entity_type`: `customer`
  - `related_entity_id`: `CUST-000000007`
  - `relationship_type`: `evidences`
  - `link_confidence`: `0.78`
  - `regulatory_relevance`: `true`
- Structured links:
  - Customer: `CUST-000000007` (type `domestic`, tariff `economy7`, MPAN `1000000000007`, postcode `CF6 2HG`)
  - Meter: `MPAN-1000000000007` (`SMETS1`, `active`, installed `2019-03-24`)
  - HH consumption sample: settlement period `7`, consumption `1.026` kWh, received `2026-01-01T05:06:00Z`
- Unstructured chunk sample:
  - `chunk_id`: `chunk-000000007`
  - `text_preview`: "Drawing guidance for SUB-SE-00007 covering control steps, responsibilities, and evidence requirements..."

## 4. Contract document to delivery execution

- Document: `DOC-CON-00000009` (contract)
- Title: `Contract for SUB-LN-00009`
- Contract metadata:
  - Counterparty: `Hitachi Energy UK`
  - Agreement type: `regulatory_notice`
  - Contract value: `14706575.68` GBP
  - SLA response: `8.0` hours
  - Expiry risk: `medium`
- Structured links:
  - Work order: `WO-2026-000009` (type `inspection`, status `completed`)
  - Project link: `null` on this record
- Unstructured chunk sample:
  - `chunk_id`: `chunk-000000009`
  - `text_preview`: "Contract guidance for SUB-LN-00009 covering control steps, responsibilities, and evidence requirements..."

## 5. Asset manual to connected network

- Document: `DOC-MAN-00007902` (manual)
- Title: `Manual for TXF-00002-002`
- Site/asset id: `TXF-00002-002`
- Structured links:
  - Transformer: `TXF-00002-002` (substation `SUB-NW-00002`, rating `601.8` MVA, health index `5.9`)
  - Substation: `SUB-NW-00002` (`Hartmoor 11/11kV`, region `North West`, voltage `11` kV)
  - Adjacent circuit: `OHL-00002-00102-02` (from `SUB-NW-00002` to `SUB-NW-00102`, voltage `275` kV)
- Unstructured chunk sample:
  - `chunk_id`: `chunk-000007902`
  - `text_preview`: "Manual guidance for TXF-00002-002 covering control steps, responsibilities, and evidence requirements..."
