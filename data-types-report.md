# Energy Utility Data Types Report
## Foundry IQ Example — National Grid Style Utility

**Prepared for:** Foundry IQ Demonstration  
**Domain:** Energy & Utilities (Electricity Transmission & Distribution)  
**Date:** May 2026

---

## Executive Summary

This report defines the realistic data types for a large electricity transmission and distribution utility modelled on companies like National Grid (UK/US). The data spans operational technology (OT), information technology (IT), customer systems, regulatory reporting, environmental domains, and unstructured enterprise content such as procedures, contracts, manuals, drawings, and regulatory correspondence. Each entity is described with representative fields, realistic data types, and typical volume characteristics to guide fake data generation and Foundry IQ deployment.

---

## Domain Overview

A utility like National Grid operates across several interconnected domains:

| Domain | Description |
|---|---|
| **Network Assets** | Physical grid infrastructure (pylons, cables, substations, transformers) |
| **Grid Operations** | Real-time monitoring of power flow, voltage, frequency, and load |
| **Smart Metering** | Advanced Metering Infrastructure (AMI) and consumption data |
| **Outages & Faults** | Incident management, SAIDI/SAIFI tracking, restoration |
| **Workforce & Maintenance** | Field engineers, planned/unplanned maintenance, work orders |
| **Customer & Market** | Customer accounts, contracts, billing, market settlements |
| **Environmental & Carbon** | Emissions, renewable generation, environmental compliance |
| **Financial & Regulatory** | Revenue, RIIO price controls, Ofgem reporting |
| **Enterprise Documents & Knowledge** | Policies, operating procedures, contracts, engineering drawings, manuals, and correspondence |

---

## 1. Network Assets

### 1.1 Substations

Substations are the primary switching and voltage transformation nodes in the transmission and distribution network.

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `substation_id` | `string` (UUID) | `"SUB-NE-00427"` | National identifier |
| `name` | `string` | `"Lackenby 400/275kV"` | Human-readable name |
| `voltage_level_kv` | `integer` | `400` | 400, 275, 132, 33, 11 kV |
| `grid_supply_point` | `boolean` | `true` | Is this a GSP? |
| `region` | `string` (enum) | `"North East"` | Geographic region |
| `latitude` | `float` | `54.5831` | WGS84 |
| `longitude` | `float` | `-1.1264` | WGS84 |
| `commissioned_date` | `date` | `1974-03-15` | Asset commissioning date |
| `owner` | `string` | `"National Grid ESO"` | Asset owner |
| `status` | `string` (enum) | `"operational"` | operational / decommissioned / planned |
| `max_demand_mva` | `float` | `1200.5` | Maximum demand in MVA |
| `n_minus_1_rating` | `boolean` | `true` | N-1 security compliant |

**Estimated volume:** 300–500 rows (UK transmission network)

---

### 1.2 Overhead Lines & Underground Cables

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `circuit_id` | `string` | `"OHL-LCK-HRT-01"` | Circuit identifier |
| `asset_type` | `string` (enum) | `"overhead_line"` | overhead_line / underground_cable |
| `from_substation_id` | `string` (FK) | `"SUB-NE-00427"` | References substations |
| `to_substation_id` | `string` (FK) | `"SUB-YK-00312"` | References substations |
| `voltage_kv` | `integer` | `400` | Operating voltage |
| `length_km` | `float` | `48.3` | Circuit length |
| `thermal_rating_mva` | `float` | `1800.0` | Winter continuous rating |
| `conductor_type` | `string` | `"ACSR Drake"` | Conductor specification |
| `commissioning_year` | `integer` | `1982` | Year commissioned |
| `last_inspection_date` | `date` | `2025-06-12` | Last routine inspection |
| `condition_score` | `integer` (1–5) | `3` | Asset condition rating |
| `route_geometry` | `string` (GeoJSON) | `{"type":"LineString",...}` | Spatial route |

**Estimated volume:** 5,000–10,000 rows

---

### 1.3 Transformers

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `transformer_id` | `string` | `"TXF-LCK-001"` | Unique ID |
| `substation_id` | `string` (FK) | `"SUB-NE-00427"` | Host substation |
| `rating_mva` | `float` | `750.0` | Nameplate rating |
| `primary_voltage_kv` | `integer` | `400` | Primary winding voltage |
| `secondary_voltage_kv` | `integer` | `275` | Secondary winding voltage |
| `vector_group` | `string` | `"YNd11"` | Winding configuration |
| `oil_volume_litres` | `integer` | `45000` | Insulating oil volume |
| `manufactured_year` | `integer` | `1978` | Year of manufacture |
| `manufacturer` | `string` | `"ABB"` | ABB, Siemens, GE, etc. |
| `age_years` | `integer` (computed) | `48` | Derived from manufactured_year |
| `health_index` | `float` (0–10) | `6.2` | Composite health index |
| `dissolved_gas_ppm` | `float` | `125.4` | Dissolved gas analysis (DGA) |
| `risk_category` | `string` (enum) | `"medium"` | low / medium / high / critical |

**Estimated volume:** 2,000–5,000 rows

---

## 2. Grid Operations (SCADA / EMS Data)

### 2.1 Real-Time Telemetry

High-frequency measurements from SCADA/EMS systems. This is a time-series dataset.

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `measurement_id` | `string` (UUID) | `"meas-00a3f9c1"` | Row identifier |
| `timestamp` | `timestamp` (UTC) | `2026-01-15T13:45:00Z` | Measurement time (5-min intervals) |
| `substation_id` | `string` (FK) | `"SUB-NE-00427"` | Source location |
| `circuit_id` | `string` (FK) | `"OHL-LCK-HRT-01"` | Circuit being measured |
| `measurement_type` | `string` (enum) | `"active_power"` | active_power / reactive_power / voltage / current / frequency |
| `value` | `float` | `847.3` | Measurement value |
| `unit` | `string` | `"MW"` | MW, MVAr, kV, A, Hz |
| `quality_flag` | `string` (enum) | `"good"` | good / suspect / bad / missing |
| `source_system` | `string` | `"SCADA-NORTH"` | Originating control system |

**Estimated volume:** ~100M rows/year (5-min intervals, ~380 substations, multiple measurements each)

---

### 2.2 Load & Generation Dispatch

Half-hourly settlement period data aligned to GB market settlement.

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `settlement_date` | `date` | `2026-01-15` | Settlement date |
| `settlement_period` | `integer` (1–50) | `28` | Half-hour period (1=00:00–00:30) |
| `grid_supply_point_id` | `string` (FK) | `"GSP-NE-001"` | Grid Supply Point |
| `demand_mw` | `float` | `1423.7` | Total demand at GSP |
| `generation_mw` | `float` | `180.0` | Embedded generation behind GSP |
| `net_demand_mw` | `float` | `1243.7` | Net demand (demand - generation) |
| `frequency_hz` | `float` | `49.98` | System frequency |
| `inertia_gws2` | `float` | `145.2` | System inertia |
| `data_source` | `string` | `"metered"` | metered / estimated / forecast |

**Estimated volume:** 350,000 rows/year per GSP (~300 GSPs)

---

### 2.3 System Frequency Events

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `event_id` | `string` | `"FREQ-2026-00142"` | Event identifier |
| `event_timestamp` | `timestamp` | `2026-03-02T18:23:11Z` | Event onset time |
| `nadir_hz` | `float` | `49.72` | Lowest frequency reached |
| `recovery_timestamp` | `timestamp` | `2026-03-02T18:23:58Z` | Time frequency recovered to 49.8 Hz |
| `cause` | `string` | `"Large generator loss"` | Root cause |
| `automatic_frequency_response_mw` | `float` | `1200.0` | Response delivered |
| `dno_region` | `string` | `"national"` | Affected region |
| `severity` | `string` (enum) | `"high"` | low / medium / high / critical |

**Estimated volume:** 50–200 events/year

---

## 3. Smart Metering (AMI)

### 3.1 Smart Meter Register

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `meter_id` | `string` | `"MPAN-1012345678901"` | Meter Point Administration Number |
| `mpan` | `string` (13-digit) | `"1012345678901"` | UK electricity MPAN |
| `meter_serial_number` | `string` | `"G4-A72933B"` | Physical meter serial |
| `meter_type` | `string` (enum) | `"SMETS2"` | SMETS1 / SMETS2 / traditional |
| `installation_date` | `date` | `2022-08-14` | Meter installation date |
| `property_type` | `string` (enum) | `"domestic"` | domestic / SME / industrial |
| `address_postcode` | `string` | `"TS1 5DY"` | Customer postcode |
| `dno_region` | `string` | `"Northern Powergrid"` | Distribution Network Operator |
| `supplier_id` | `string` | `"SUP-EON"` | Current electricity supplier |
| `comms_hub_firmware` | `string` | `"CHv2.3.1"` | Firmware version |
| `status` | `string` (enum) | `"active"` | active / faulty / decommissioned |
| `hh_data_enabled` | `boolean` | `true` | Half-hourly data collection enabled |

**Estimated volume:** 30M+ rows (UK-wide; scale to 10,000–100,000 for demo)

---

### 3.2 Half-Hourly Consumption Readings

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `reading_id` | `string` (UUID) | `"rdg-0f8a21c4"` | Row identifier |
| `meter_id` | `string` (FK) | `"MPAN-1012345678901"` | References smart meter |
| `settlement_date` | `date` | `2026-01-15` | Date of reading |
| `settlement_period` | `integer` (1–48) | `28` | Half-hour period |
| `consumption_kwh` | `float` | `0.342` | Energy consumed in period |
| `read_type` | `string` (enum) | `"actual"` | actual / estimated / substitute |
| `quality_flag` | `string` (enum) | `"valid"` | valid / missing / invalid / gap_filled |
| `received_timestamp` | `timestamp` | `2026-01-15T15:02:33Z` | When data was received by DCC |

**Estimated volume:** ~525 billion rows/year nationally; scale to ~1M rows for demo

---

## 4. Outages & Faults

### 4.1 Network Incidents

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `incident_id` | `string` | `"INC-2026-04271"` | Incident reference number |
| `fault_timestamp` | `timestamp` | `2026-04-03T07:14:22Z` | Time of fault |
| `asset_id` | `string` (FK) | `"OHL-LCK-HRT-01"` | Affected asset |
| `asset_type` | `string` (enum) | `"overhead_line"` | Affected asset type |
| `fault_type` | `string` (enum) | `"transient"` | transient / sustained / planned |
| `fault_cause` | `string` (enum) | `"lightning"` | lightning / vegetation / equipment_failure / third_party / weather / unknown |
| `customers_affected` | `integer` | `12450` | Number of customers interrupted |
| `supply_interrupted_timestamp` | `timestamp` | `2026-04-03T07:14:22Z` | Start of interruption |
| `supply_restored_timestamp` | `timestamp` | `2026-04-03T09:47:05Z` | End of interruption |
| `duration_minutes` | `integer` (computed) | `152` | Outage duration |
| `energy_not_supplied_kwh` | `float` | `89400.0` | ENS for this incident |
| `saidi_contribution_minutes` | `float` | `0.0051` | Contribution to annual SAIDI |
| `protection_operation` | `string` | `"PROT-LCK-OHL-01"` | Protection relay that operated |
| `network_voltage_kv` | `integer` | `132` | Voltage level of fault |
| `region` | `string` | `"North East"` | Geographic region |
| `weather_conditions` | `string` | `"high winds (>60mph)"` | Weather at time of fault |

**Estimated volume:** 5,000–50,000 rows/year

---

### 4.2 Reliability KPIs (SAIDI / SAIFI / CAIDI)

Aggregated interruption metrics by region and time period, used for Ofgem regulatory reporting.

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `kpi_id` | `string` | `"KPI-NE-2026-Q1"` | KPI record identifier |
| `dno_region` | `string` | `"Northern Powergrid"` | DNO region |
| `reporting_year` | `integer` | `2026` | Regulatory year |
| `reporting_quarter` | `integer` (1–4) | `1` | Quarter |
| `total_customers` | `integer` | `1450000` | Customer base |
| `saidi_minutes` | `float` | `42.7` | System Average Interruption Duration Index |
| `saifi_interruptions` | `float` | `0.71` | System Average Interruption Frequency Index |
| `caidi_minutes` | `float` | `60.1` | Customer Average Interruption Duration Index |
| `ci_count` | `integer` | `1031500` | Customer interruptions |
| `cml_minutes` | `integer` | `61915000` | Customer minutes lost |
| `planned_cml` | `integer` | `8200000` | CML from planned interruptions |
| `unplanned_cml` | `integer` | `53715000` | CML from unplanned interruptions |

**Estimated volume:** ~200 rows/year (quarterly by region)

---

## 5. Workforce & Maintenance

### 5.1 Work Orders

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `work_order_id` | `string` | `"WO-2026-087342"` | Work order number |
| `work_type` | `string` (enum) | `"planned_maintenance"` | planned_maintenance / reactive / emergency / inspection |
| `asset_id` | `string` (FK) | `"TXF-LCK-001"` | Asset to be worked on |
| `asset_type` | `string` (enum) | `"transformer"` | substation / transformer / overhead_line / cable |
| `priority` | `string` (enum) | `"P2"` | P1 (emergency) to P4 (low) |
| `raised_date` | `date` | `2026-02-10` | Date work order raised |
| `scheduled_start` | `timestamp` | `2026-04-22T08:00:00Z` | Scheduled start |
| `scheduled_end` | `timestamp` | `2026-04-22T16:00:00Z` | Scheduled end |
| `actual_start` | `timestamp` | `2026-04-22T08:32:00Z` | Actual start |
| `actual_end` | `timestamp` | `2026-04-22T17:15:00Z` | Actual completion |
| `engineer_id` | `string` (FK) | `"ENG-00521"` | Assigned engineer |
| `team_id` | `string` (FK) | `"TEAM-NE-04"` | Assigned team |
| `status` | `string` (enum) | `"completed"` | draft / planned / in_progress / completed / cancelled |
| `outage_required` | `boolean` | `true` | Does work require network outage? |
| `description` | `string` | `"Annual bushing inspection and DGA sample"` | Free-text description |
| `material_cost_gbp` | `float` | `4250.00` | Material costs |
| `labour_hours` | `float` | `8.75` | Actual labour hours |

**Estimated volume:** 200,000–500,000 rows/year

---

### 5.2 Engineers / Workforce

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `engineer_id` | `string` | `"ENG-00521"` | Employee identifier |
| `name` | `string` | `"James Hartley"` | (synthetic for demo) |
| `grade` | `string` (enum) | `"Senior Engineer"` | Apprentice / Technician / Engineer / Senior Engineer / Lead |
| `trade` | `string` (enum) | `"HV Electrical"` | HV Electrical / LV Electrical / Civil / Protection / Telecoms |
| `region` | `string` | `"North East"` | Home region |
| `team_id` | `string` (FK) | `"TEAM-NE-04"` | Assigned team |
| `certifications` | `array[string]` | `["IPAF", "PASMA", "LV Authorised Person"]` | Qualifications held |
| `date_of_last_safety_training` | `date` | `2025-11-03` | Safety training currency |
| `available` | `boolean` | `true` | Currently available for deployment |

**Estimated volume:** 5,000–10,000 rows

---

## 6. Customer & Market

### 6.1 Customer Accounts

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `customer_id` | `string` | `"CUST-000843271"` | Customer account number |
| `customer_type` | `string` (enum) | `"domestic"` | domestic / SME / I&C / generation |
| `supplier_id` | `string` | `"SUP-OVO"` | Current electricity supplier |
| `mpan` | `string` (FK) | `"1012345678901"` | Linked smart meter |
| `postcode` | `string` | `"NE1 4ST"` | Property postcode |
| `voltage_connection` | `string` (enum) | `"LV"` | LV / HV / EHV |
| `agreed_capacity_kva` | `float` | `69.0` | Agreed import capacity |
| `connection_date` | `date` | `2004-09-17` | Date connected to network |
| `tariff_type` | `string` (enum) | `"standard_variable"` | standard_variable / fixed / economy7 / EV / smart_time_of_use |
| `vulnerable_customer` | `boolean` | `false` | Priority Services Register flag |
| `ev_charger_registered` | `boolean` | `true` | Has registered EV home charger |

**Estimated volume:** 1,000–100,000 rows (scaled for demo)

---

### 6.2 Energy Market Settlements

Half-hourly settlement data aligned to GB electricity market (Elexon BSC).

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `settlement_run_id` | `string` | `"SF-2026-01-15-SF"` | Settlement file run ID |
| `settlement_date` | `date` | `2026-01-15` | Settlement date |
| `settlement_period` | `integer` (1–50) | `28` | Half-hour period |
| `bmu_id` | `string` | `"T_RATS-1"` | Balancing Mechanism Unit ID |
| `bmu_type` | `string` (enum) | `"generation"` | generation / demand / interconnector / storage |
| `fuel_type` | `string` (enum) | `"gas"` | gas / coal / nuclear / wind / solar / hydro / biomass / battery / interconnector |
| `metered_volume_mwh` | `float` | `247.3` | Metered energy volume |
| `bid_offer_accepted_volume_mwh` | `float` | `12.0` | BM accepted volume |
| `system_buy_price_gbp_mwh` | `float` | `87.45` | System Buy Price |
| `system_sell_price_gbp_mwh` | `float` | `83.20` | System Sell Price |
| `imbalance_cost_gbp` | `float` | `1050.42` | Settlement imbalance cost |

**Estimated volume:** ~5M rows/year (all BMUs, all SPs)

---

## 7. Environmental & Carbon

### 7.1 Generation Mix & Carbon Intensity

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `record_id` | `string` (UUID) | `"ci-0a3f1b2c"` | Row identifier |
| `timestamp` | `timestamp` | `2026-01-15T13:30:00Z` | 30-min interval |
| `region` | `string` | `"North East England"` | Carbon Intensity API region |
| `forecast_intensity_gco2_kwh` | `integer` | `142` | Forecast gCO₂/kWh |
| `actual_intensity_gco2_kwh` | `integer` | `138` | Actual gCO₂/kWh |
| `generation_mix_gas_pct` | `float` | `28.4` | Gas % of mix |
| `generation_mix_nuclear_pct` | `float` | `18.1` | Nuclear % of mix |
| `generation_mix_wind_pct` | `float` | `35.2` | Wind % of mix |
| `generation_mix_solar_pct` | `float` | `8.6` | Solar % of mix |
| `generation_mix_hydro_pct` | `float` | `2.1` | Hydro % of mix |
| `generation_mix_biomass_pct` | `float` | `4.2` | Biomass % of mix |
| `generation_mix_coal_pct` | `float` | `0.0` | Coal % of mix |
| `generation_mix_imports_pct` | `float` | `3.4` | Imports % of mix |
| `index` | `string` (enum) | `"moderate"` | very_low / low / moderate / high / very_high |

**Estimated volume:** ~35,000 rows/year per region

---

### 7.2 Scope 1 & 2 Emissions (Corporate)

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `emissions_id` | `string` | `"EMIS-2026-Q1-OPS"` | Record identifier |
| `reporting_period` | `string` | `"2026-Q1"` | Quarter/year |
| `emission_scope` | `string` (enum) | `"Scope 1"` | Scope 1 / Scope 2 / Scope 3 |
| `emission_source` | `string` | `"SF6 leakage"` | Source description |
| `activity_data` | `float` | `12.3` | Activity data (kg SF6 leaked) |
| `emission_factor` | `float` | `22800.0` | gCO₂e per unit activity |
| `emissions_tco2e` | `float` | `280440.0` | tCO₂e |
| `methodology` | `string` | `"GHG Protocol Corporate Standard"` | Calculation methodology |

**Estimated volume:** 200–500 rows/year

---

## 8. Financial & Regulatory

### 8.1 RIIO Regulatory Reporting

Outputs under Ofgem's RIIO-T2/ED2 price control framework.

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `report_id` | `string` | `"RIIO-T2-2026-ANN"` | Report reference |
| `price_control` | `string` (enum) | `"RIIO-T2"` | RIIO-T1 / RIIO-T2 / RIIO-ED1 / RIIO-ED2 |
| `reporting_year` | `integer` | `2026` | Regulatory year |
| `company` | `string` | `"National Grid Electricity Transmission"` | Licensee name |
| `totex_allowed_gbpm` | `float` | `1842.3` | Allowed Totex (£M) |
| `totex_actual_gbpm` | `float` | `1703.1` | Actual Totex (£M) |
| `capex_gbpm` | `float` | `920.5` | Capital expenditure (£M) |
| `opex_gbpm` | `float` | `782.6` | Operating expenditure (£M) |
| `roe_pct` | `float` | `9.2` | Return on equity % |
| `incentive_revenue_gbpm` | `float` | `34.7` | Incentive mechanism revenue (£M) |
| `network_output_measure` | `string` | `"NOM-SAIDI"` | Key output measure |
| `nom_target` | `float` | `39.0` | Target value |
| `nom_actual` | `float` | `42.7` | Actual value |

**Estimated volume:** ~50 rows/year

---

### 8.2 Capital Projects

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `project_id` | `string` | `"CAPEX-HVDC-NL-01"` | Project identifier |
| `project_name` | `string` | `"North Sea Link HVDC Interconnector"` | Descriptive name |
| `project_type` | `string` (enum) | `"new_build"` | new_build / refurbishment / replacement / decommissioning |
| `category` | `string` (enum) | `"network_reinforcement"` | network_reinforcement / asset_replacement / connection / system_operability / digital |
| `status` | `string` (enum) | `"in_progress"` | pipeline / approved / in_progress / completed / cancelled |
| `region` | `string` | `"North East"` | Primary region |
| `approved_budget_gbpm` | `float` | `620.0` | Approved budget (£M) |
| `actual_spend_to_date_gbpm` | `float` | `418.3` | Spend to date (£M) |
| `planned_completion_date` | `date` | `2028-03-31` | Target completion |
| `riio_price_control` | `string` | `"RIIO-T2"` | Funding period |

**Estimated volume:** 500–2,000 rows

---

## 9. Renewable & Distributed Energy Resources

### 9.1 Renewable Generation Sites

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `site_id` | `string` | `"WIND-OFF-HRN-01"` | Site identifier |
| `site_name` | `string` | `"Hornsea Project One"` | Site name |
| `technology_type` | `string` (enum) | `"offshore_wind"` | offshore_wind / onshore_wind / solar_pv / hydro / battery_storage / biomass |
| `installed_capacity_mw` | `float` | `1218.0` | Nameplate capacity |
| `connection_voltage_kv` | `integer` | `400` | Grid connection voltage |
| `connection_substation_id` | `string` (FK) | `"SUB-YK-00098"` | Grid connection point |
| `commissioning_date` | `date` | `2020-01-13` | First generation date |
| `developer` | `string` | `"Ørsted"` | Site developer/operator |
| `cfd_contract_id` | `string` | `"CfD-AR3-00042"` | Contract for Difference reference |
| `strike_price_gbp_mwh` | `float` | `57.50` | CfD strike price |
| `annual_generation_target_gwh` | `float` | `4700.0` | Annual generation target |
| `latitude` | `float` | `53.9167` | Site centre lat |
| `longitude` | `float` | `1.8333` | Site centre lon |

**Estimated volume:** 500–5,000 rows

---

### 9.2 Battery Energy Storage Systems (BESS)

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `bess_id` | `string` | `"BESS-LCK-001"` | BESS identifier |
| `site_id` | `string` (FK) | `"BESS-SITE-NE-07"` | Host site |
| `rated_power_mw` | `float` | `50.0` | Maximum power output |
| `usable_capacity_mwh` | `float` | `100.0` | Usable energy storage |
| `technology` | `string` (enum) | `"lithium_ion_NMC"` | lithium_ion_NMC / lithium_ion_LFP / flow_battery / sodium_ion |
| `state_of_charge_pct` | `float` | `62.5` | Current state of charge |
| `cycle_count` | `integer` | `1847` | Total charge/discharge cycles |
| `efficiency_pct` | `float` | `92.3` | Round-trip efficiency |
| `services` | `array[string]` | `["FFR", "DC", "BM"]` | Frequency services provided |
| `connection_substation_id` | `string` (FK) | `"SUB-NE-00427"` | Grid connection |

**Estimated volume:** 100–1,000 rows

---

## 10. Weather & Environmental Conditions

### 10.1 Weather Observations (met data enrichment)

Used to correlate with fault rates, demand, and generation forecasting.

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `obs_id` | `string` | `"WX-MET-NE-20260115-14"` | Observation identifier |
| `station_id` | `string` | `"MET-TEES-001"` | Met station identifier |
| `timestamp` | `timestamp` | `2026-01-15T14:00:00Z` | Hourly observation |
| `latitude` | `float` | `54.5831` | Station location |
| `longitude` | `float` | `-1.1264` | Station location |
| `temperature_c` | `float` | `3.4` | Air temperature °C |
| `wind_speed_ms` | `float` | `14.2` | 10m wind speed m/s |
| `wind_gust_ms` | `float` | `22.7` | Wind gust m/s |
| `wind_direction_deg` | `integer` | `245` | Wind direction (degrees) |
| `precipitation_mm` | `float` | `0.8` | Hourly precipitation mm |
| `visibility_m` | `integer` | `8000` | Horizontal visibility m |
| `lightning_strikes_5km` | `integer` | `0` | Lightning within 5km |
| `heat_demand_index` | `float` | `78.4` | Degree day heat demand index |

**Estimated volume:** ~9M rows/year (hourly, UK-wide station network)

---

## 11. Enterprise Documents & Unstructured Knowledge

Utilities depend heavily on unstructured and semi-structured content that drives operational decisions, regulatory compliance, asset maintenance, and commercial execution. In Foundry IQ, these sources are usually represented as a combination of binary document objects, extracted text, chunked passages, and metadata linking documents back to assets, incidents, customers, projects, and work orders.

### 11.1 Document Register

This is the master inventory for documents held in systems such as SharePoint, OpenText, engineering document control systems, contract repositories, and email archives.

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `document_id` | `string` | `"DOC-OPS-00018427"` | Unique document identifier |
| `document_title` | `string` | `"400kV Substation Switching Procedure - Lackenby"` | Human-readable title |
| `document_type` | `string` (enum) | `"procedure"` | procedure / contract / manual / drawing / policy / report / correspondence / permit |
| `source_system` | `string` | `"SharePoint"` | Originating repository |
| `file_name` | `string` | `"Lackenby_Switching_Procedure_v5.pdf"` | Original file name |
| `file_format` | `string` (enum) | `"pdf"` | pdf / docx / xlsx / msg / tiff / dwg / jpg / png / txt |
| `mime_type` | `string` | `"application/pdf"` | MIME content type |
| `language` | `string` | `"en-GB"` | Document language |
| `created_timestamp` | `timestamp` | `2024-11-12T09:14:00Z` | Original creation time |
| `last_modified_timestamp` | `timestamp` | `2026-02-03T16:42:11Z` | Last modification time |
| `author_owner` | `string` | `"Grid Operations Engineering"` | Business owner or author |
| `version_label` | `string` | `"v5.0"` | Version or revision label |
| `approval_status` | `string` (enum) | `"approved"` | draft / under_review / approved / superseded / expired |
| `effective_date` | `date` | `2026-02-15` | Date document becomes valid |
| `review_due_date` | `date` | `2027-02-15` | Scheduled review date |
| `confidentiality` | `string` (enum) | `"internal"` | public / internal / confidential / market_sensitive |
| `retention_class` | `string` | `"Operations-Procedure-7Y"` | Records retention category |
| `business_unit` | `string` | `"Electricity Transmission"` | Owning organisation |
| `site_or_asset_id` | `string` (nullable FK) | `"SUB-NE-00427"` | Linked asset or site |
| `linked_project_id` | `string` (nullable FK) | `"CAPEX-HVDC-NL-01"` | Related project |
| `linked_work_order_id` | `string` (nullable FK) | `"WO-2026-087342"` | Related work order |
| `storage_url` | `string` | `"https://contoso.sharepoint.com/..."` | Canonical storage location |
| `file_size_bytes` | `integer` | `2847312` | Binary size |
| `page_count` | `integer` | `146` | Page count where relevant |
| `ocr_required` | `boolean` | `false` | Whether OCR is needed |

**Estimated volume:** 500,000-5,000,000 rows across enterprise repositories

---

### 11.2 Extracted Text and Semantic Chunks

To make unstructured documents searchable and usable in analytics or copilots, the content is typically extracted into normalized text and chunked into passages with traceable offsets.

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `chunk_id` | `string` (UUID) | `"chunk-8d2a4f11"` | Unique chunk identifier |
| `document_id` | `string` (FK) | `"DOC-OPS-00018427"` | Parent document |
| `chunk_index` | `integer` | `12` | Sequence within document |
| `section_heading` | `string` | `"Isolation and Earthing Sequence"` | Nearest heading |
| `page_number` | `integer` | `18` | Source page |
| `start_char_offset` | `integer` | `8421` | Start offset in extracted text |
| `end_char_offset` | `integer` | `9315` | End offset in extracted text |
| `text_content` | `string` | `"Before applying earths, verify all disconnectors are open..."` | Extracted chunk text |
| `contains_tables` | `boolean` | `true` | Whether chunk originated from tabular content |
| `contains_diagram_reference` | `boolean` | `false` | Mentions drawings or figures |
| `entity_tags` | `array[string]` | `["substation", "switching", "safety"]` | Derived tags |
| `sensitivity_labels` | `array[string]` | `["internal"]` | Information protection labels |
| `embedding_vector` | `array[float]` | `[0.013, -0.204, ...]` | Optional vector embedding |
| `extraction_confidence` | `float` | `0.97` | OCR or parser confidence |
| `extraction_method` | `string` | `"native_pdf_text"` | native_pdf_text / ocr / email_parse / docx_parse |

**Estimated volume:** 5M-200M chunks depending on corpus size and chunking strategy

---

### 11.3 Document Relationships and Business Context

This entity captures how documents power operational processes by linking them to the structured records they govern, evidence, describe, or are generated from.

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `document_link_id` | `string` | `"DLINK-2026-004219"` | Link record identifier |
| `document_id` | `string` (FK) | `"DOC-OPS-00018427"` | Linked document |
| `related_entity_type` | `string` (enum) | `"substation"` | substation / transformer / circuit / incident / work_order / project / customer / supplier |
| `related_entity_id` | `string` | `"SUB-NE-00427"` | ID of linked record |
| `relationship_type` | `string` (enum) | `"governs_process"` | governs_process / evidences / attached_to / generated_from / supersedes / references |
| `link_confidence` | `float` | `0.94` | Confidence for automated linkage |
| `linked_by` | `string` | `"metadata_rule_engine"` | manual / metadata_rule_engine / ai_extraction |
| `valid_from` | `date` | `2026-02-15` | Date link becomes applicable |
| `valid_to` | `date` | `2027-02-15` | End date where applicable |
| `regulatory_relevance` | `boolean` | `true` | Relevant to compliance or audit |

**Estimated volume:** 1M-20M rows depending on cross-link density

---

### 11.4 Contracts, Permits, and Formal Correspondence

Commercial and regulatory operations also rely on semi-structured documents where key metadata can be extracted for analysis.

| Field | Type | Example Value | Notes |
|---|---|---|---|
| `record_id` | `string` | `"COMM-2026-009871"` | Record identifier |
| `document_id` | `string` (FK) | `"DOC-COM-00091234"` | Parent document |
| `counterparty_name` | `string` | `"Siemens Energy Ltd"` | External organisation |
| `agreement_type` | `string` (enum) | `"maintenance_contract"` | maintenance_contract / connection_agreement / land_rights / framework_agreement / regulatory_notice |
| `contract_start_date` | `date` | `2026-04-01` | Start date |
| `contract_end_date` | `date` | `2029-03-31` | End date |
| `notice_period_days` | `integer` | `90` | Notice period |
| `contract_value_gbp` | `float` | `12500000.0` | Contracted value |
| `sla_response_hours` | `float` | `4.0` | Contractual response time |
| `jurisdiction` | `string` | `"England and Wales"` | Legal jurisdiction |
| `signed_date` | `date` | `2026-03-18` | Signing date |
| `expiry_risk` | `string` (enum) | `"medium"` | low / medium / high / critical |
| `obligation_summary` | `string` | `"24/7 emergency transformer support across North East region"` | Extracted summary |

**Estimated volume:** 50,000-500,000 rows

---

## Summary Table

| Entity | Primary Domain | Key Volume Driver | Approx. Demo Rows |
|---|---|---|---|
| Substations | Network Assets | Fixed count | 400 |
| Circuits (OHL/Cable) | Network Assets | Fixed count | 7,500 |
| Transformers | Network Assets | Fixed count | 3,000 |
| SCADA Telemetry | Grid Operations | Time-series (5-min) | 500,000 |
| Load / Dispatch | Grid Operations | Time-series (HH) | 100,000 |
| Frequency Events | Grid Operations | Event-based | 150 |
| Smart Meters | AMI | Customer count | 50,000 |
| HH Consumption | AMI | Time-series (HH) | 1,000,000 |
| Network Incidents | Outages | Event-based | 25,000 |
| Reliability KPIs | Outages | Aggregated | 200 |
| Work Orders | Workforce | Transaction-based | 100,000 |
| Engineers | Workforce | Fixed count | 6,000 |
| Customer Accounts | Customer | Customer count | 50,000 |
| Market Settlements | Market | Time-series (HH) | 500,000 |
| Carbon Intensity | Environmental | Time-series (HH) | 35,000 |
| Corporate Emissions | Environmental | Periodic | 300 |
| RIIO Reporting | Regulatory | Annual | 50 |
| Capital Projects | Financial | Fixed count | 1,000 |
| Renewable Sites | Renewables | Fixed count | 2,000 |
| BESS Sites | Renewables | Fixed count | 500 |
| Weather Observations | Weather | Time-series (hourly) | 87,600 |
| Document Register | Enterprise Documents | Repository inventory | 250,000 |
| Semantic Document Chunks | Enterprise Documents | Text chunking / OCR | 2,000,000 |
| Document Relationships | Enterprise Documents | Cross-link density | 500,000 |
| Contracts / Correspondence Metadata | Enterprise Documents | Semi-structured extraction | 100,000 |

---

## Relationship Diagram

```
Substations ──────────────────────────────────────────────┐
     │                                                      │
     ├── Transformers                                       │
     │                                                      │
     ├── Circuits (OHL/Cable) ──── SCADA Telemetry          │
     │         │                                            │
     │         └── Network Incidents ─── Reliability KPIs  │
     │                                                      │
     ├── Renewable Sites ──── BESS Sites                    │
     │                                                      │
     └── Capital Projects                                   │
                                                            │
Smart Meters ────── HH Consumption ─── Market Settlements  │
     │                                                      │
     └── Customer Accounts                                  │
                                                            │
Work Orders ──── Engineers                                  │
     │                                                      │
     └── Documents / Manuals / Procedures                   │
                                                            │
Contracts / Policies / Regulatory Letters ────────────────┤
     │                                                      │
     └── Document Chunks / Extracted Text                   │
                                                            │
Weather Observations ────────────────────────────────────┘
(enrichment for faults, demand, generation forecasting)

Carbon Intensity ── Generation Mix ── RIIO Reporting
```

---

## Next Steps

1. **Fake Data Generation** — Use Python (Faker, NumPy, Pandas) to generate synthetic datasets for each entity above, respecting referential integrity and realistic value distributions.
2. **Document Corpus Modelling** — Add representative PDFs, DOCX, emails, scans, and CAD-adjacent metadata with realistic ownership, versioning, approval, and retention fields.
3. **Schema Definition** — Define JSON schemas or Avro schemas per entity, including binary document metadata, extracted text, chunk offsets, and linkage records.
4. **Foundry IQ Deployment** — Ingest datasets into Foundry datasets, build pipelines (Transforms), define ontology objects, and create dashboards.
5. **Ontology Mapping** — Map entity types to Foundry Object Types (Asset, Customer, Incident, WorkOrder, Document, Contract) with appropriate link types.
6. **Text Processing Pipeline** — Add OCR, parsing, chunking, entity extraction, and vectorization steps so unstructured content can be searched and joined to operational records.
7. **Analysis Use Cases** — Define target analytical questions (e.g., fault prediction, demand forecasting, carbon optimisation, procedure search, contract risk, regulatory evidence retrieval) to guide dataset relationships.
