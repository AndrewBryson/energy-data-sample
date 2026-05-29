from __future__ import annotations

import argparse
import csv
import gzip
import json
import random
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable


FULL_COUNTS = {
    "substations": 400,
    "circuits": 7_500,
    "transformers": 3_000,
    "scada_telemetry": 500_000,
    "load_dispatch": 100_000,
    "frequency_events": 150,
    "smart_meters": 50_000,
    "hh_consumption": 1_000_000,
    "network_incidents": 25_000,
    "reliability_kpis": 200,
    "work_orders": 100_000,
    "engineers": 6_000,
    "customer_accounts": 50_000,
    "market_settlements": 500_000,
    "carbon_intensity": 35_000,
    "corporate_emissions": 300,
    "riio_reporting": 50,
    "capital_projects": 1_000,
    "renewable_sites": 2_000,
    "bess_sites": 500,
    "weather_observations": 87_600,
    "document_register": 250_000,
    "semantic_document_chunks": 2_000_000,
    "document_relationships": 500_000,
    "contract_correspondence_metadata": 100_000,
}

SMOKE_COUNTS = {
    "substations": 12,
    "circuits": 48,
    "transformers": 24,
    "scada_telemetry": 500,
    "load_dispatch": 250,
    "frequency_events": 12,
    "smart_meters": 200,
    "hh_consumption": 2_000,
    "network_incidents": 100,
    "reliability_kpis": 20,
    "work_orders": 300,
    "engineers": 50,
    "customer_accounts": 200,
    "market_settlements": 1_000,
    "carbon_intensity": 200,
    "corporate_emissions": 30,
    "riio_reporting": 20,
    "capital_projects": 40,
    "renewable_sites": 60,
    "bess_sites": 20,
    "weather_observations": 240,
    "document_register": 300,
    "semantic_document_chunks": 3_000,
    "document_relationships": 500,
    "contract_correspondence_metadata": 120,
}

REGIONS = [
    ("North East", "NE", "Northern Powergrid"),
    ("North West", "NW", "Electricity North West"),
    ("Yorkshire", "YK", "Northern Powergrid"),
    ("East Midlands", "EM", "National Grid Electricity Distribution"),
    ("West Midlands", "WM", "National Grid Electricity Distribution"),
    ("East of England", "EA", "UK Power Networks"),
    ("South East", "SE", "UK Power Networks"),
    ("South West", "SW", "National Grid Electricity Distribution"),
    ("London", "LN", "UK Power Networks"),
    ("Wales", "WA", "SP Energy Networks"),
]

PLACE_NAMES = [
    "Lackenby",
    "Hartmoor",
    "Teeside",
    "Ravensworth",
    "Kirkby",
    "Alderton",
    "Penrith",
    "Draxford",
    "Hawley",
    "Norchester",
    "Elmsford",
    "Bromley",
    "Saliswick",
    "Telford",
    "Caerwyn",
    "Wakefield",
    "Hexham",
    "Middleton",
    "Ashbourne",
    "Kingsford",
]

OWNERS = [
    "National Grid Electricity Transmission",
    "National Grid ESO",
    "Regional Distribution Operations",
]

CONDUCTORS = ["ACSR Drake", "ACCC Lisbon", "AAAC Upas", "XLPE 630sqmm", "XLPE 1000sqmm"]
MANUFACTURERS = ["ABB", "Siemens", "GE", "Hitachi Energy", "Mitsubishi Electric"]
FAULT_CAUSES = ["lightning", "vegetation", "equipment_failure", "third_party", "weather", "unknown"]
WEATHER_CONDITIONS = [
    "high winds (>60mph)",
    "light rain",
    "heavy rain",
    "ice accretion",
    "clear and cold",
    "thunderstorm",
    "fog",
]
WORK_TYPES = ["planned_maintenance", "reactive", "emergency", "inspection"]
PRIORITIES = ["P1", "P2", "P3", "P4"]
ENGINEER_GRADES = ["Apprentice", "Technician", "Engineer", "Senior Engineer", "Lead"]
TRADES = ["HV Electrical", "LV Electrical", "Civil", "Protection", "Telecoms"]
CERTIFICATIONS = [
    "IPAF",
    "PASMA",
    "LV Authorised Person",
    "HV Senior Authorised Person",
    "Confined Space",
    "First Aid",
]
CUSTOMER_TYPES = ["domestic", "SME", "I&C", "generation"]
TARIFFS = ["standard_variable", "fixed", "economy7", "EV", "smart_time_of_use"]
FUEL_TYPES = ["gas", "nuclear", "wind", "solar", "hydro", "biomass", "battery", "interconnector"]
RENEWABLE_TYPES = ["offshore_wind", "onshore_wind", "solar_pv", "hydro", "battery_storage", "biomass"]
BESS_TECH = ["lithium_ion_NMC", "lithium_ion_LFP", "flow_battery", "sodium_ion"]
DOC_TYPES = ["procedure", "contract", "manual", "drawing", "policy", "report", "correspondence", "permit"]
DOC_SYSTEMS = ["SharePoint", "OpenText", "Engineering DMS", "Exchange Archive"]
DOC_FORMATS = [
    ("pdf", "application/pdf"),
    ("docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
    ("xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
    ("msg", "application/vnd.ms-outlook"),
    ("tiff", "image/tiff"),
]
RELATIONSHIP_TYPES = ["governs_process", "evidences", "attached_to", "generated_from", "supersedes", "references"]
AGREEMENT_TYPES = [
    "maintenance_contract",
    "connection_agreement",
    "land_rights",
    "framework_agreement",
    "regulatory_notice",
]


@dataclass
class GenerationContext:
    rng: random.Random
    counts: dict[str, int]
    output_dir: Path
    substations: list[dict] = field(default_factory=list)
    gsp_ids: list[str] = field(default_factory=list)
    circuits: list[dict] = field(default_factory=list)
    transformers: list[dict] = field(default_factory=list)
    smart_meters: list[dict] = field(default_factory=list)
    engineers: list[dict] = field(default_factory=list)
    work_orders: list[dict] = field(default_factory=list)
    customers: list[dict] = field(default_factory=list)
    projects: list[dict] = field(default_factory=list)
    renewable_sites: list[dict] = field(default_factory=list)
    bess_sites: list[dict] = field(default_factory=list)
    documents: list[dict] = field(default_factory=list)
    documents_by_type: dict[str, list[str]] = field(default_factory=lambda: defaultdict(list))
    assets_by_type: dict[str, list[str]] = field(default_factory=lambda: defaultdict(list))
    all_asset_refs: list[tuple[str, str]] = field(default_factory=list)


def weighted_choice(rng: random.Random, options: list[tuple[str, int]]) -> str:
    total = sum(weight for _, weight in options)
    pick = rng.randint(1, total)
    running = 0
    for value, weight in options:
        running += weight
        if pick <= running:
            return value
    return options[-1][0]


def iso_timestamp(base: datetime, minutes: int = 0) -> str:
    return (base + timedelta(minutes=minutes)).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def random_date(rng: random.Random, start: date, end: date) -> date:
    return start + timedelta(days=rng.randint(0, (end - start).days))


def random_timestamp(rng: random.Random, start: datetime, end: datetime) -> str:
    delta_seconds = int((end - start).total_seconds())
    offset = rng.randint(0, delta_seconds)
    return (start + timedelta(seconds=offset)).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def ensure_output_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def write_csv_gz(path: Path, fieldnames: list[str], rows: Iterable[dict]) -> None:
    with gzip.open(path, "wt", newline="", encoding="utf-8", compresslevel=3) as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def region_for_index(index: int) -> tuple[str, str, str]:
    return REGIONS[index % len(REGIONS)]


def add_asset(ctx: GenerationContext, asset_type: str, asset_id: str) -> None:
    ctx.assets_by_type[asset_type].append(asset_id)
    ctx.all_asset_refs.append((asset_type, asset_id))


def generate_substations(ctx: GenerationContext) -> None:
    fieldnames = [
        "substation_id",
        "name",
        "voltage_level_kv",
        "grid_supply_point",
        "region",
        "latitude",
        "longitude",
        "commissioned_date",
        "owner",
        "status",
        "max_demand_mva",
        "n_minus_1_rating",
    ]

    rows = []
    for index in range(ctx.counts["substations"]):
        region, code, _ = region_for_index(index)
        voltage = ctx.rng.choice([400, 275, 132, 33, 11])
        substation_id = f"SUB-{code}-{index + 1:05d}"
        is_gsp = index % 4 == 0
        row = {
            "substation_id": substation_id,
            "name": f"{PLACE_NAMES[index % len(PLACE_NAMES)]} {voltage}/{max(11, voltage // 2)}kV",
            "voltage_level_kv": voltage,
            "grid_supply_point": str(is_gsp).lower(),
            "region": region,
            "latitude": round(51.2 + (index % 30) * 0.14 + ctx.rng.random() * 0.03, 4),
            "longitude": round(-3.9 + (index % 30) * 0.11 + ctx.rng.random() * 0.03, 4),
            "commissioned_date": random_date(ctx.rng, date(1965, 1, 1), date(2021, 12, 31)).isoformat(),
            "owner": ctx.rng.choice(OWNERS),
            "status": weighted_choice(ctx.rng, [("operational", 92), ("planned", 5), ("decommissioned", 3)]),
            "max_demand_mva": round(ctx.rng.uniform(120.0, 1800.0), 1),
            "n_minus_1_rating": str(ctx.rng.random() < 0.86).lower(),
        }
        rows.append(row)
        ctx.substations.append(row)
        add_asset(ctx, "substation", substation_id)
        if is_gsp:
            ctx.gsp_ids.append(f"GSP-{code}-{len(ctx.gsp_ids) + 1:03d}")

    write_csv_gz(ctx.output_dir / "substations.csv.gz", fieldnames, rows)


def generate_circuits(ctx: GenerationContext) -> None:
    fieldnames = [
        "circuit_id",
        "asset_type",
        "from_substation_id",
        "to_substation_id",
        "voltage_kv",
        "length_km",
        "thermal_rating_mva",
        "conductor_type",
        "commissioning_year",
        "last_inspection_date",
        "condition_score",
        "route_geometry",
    ]

    rows = []
    for index in range(ctx.counts["circuits"]):
        from_sub = ctx.substations[index % len(ctx.substations)]
        region_substations = [sub for sub in ctx.substations if sub["region"] == from_sub["region"]]
        to_sub = region_substations[(index * 7 + 3) % len(region_substations)]
        if to_sub["substation_id"] == from_sub["substation_id"]:
            to_sub = ctx.substations[(index + 1) % len(ctx.substations)]
        asset_type = "overhead_line" if index % 5 else "underground_cable"
        circuit_id = f"{'OHL' if asset_type == 'overhead_line' else 'UGC'}-{from_sub['substation_id'][-5:]}-{to_sub['substation_id'][-5:]}-{index % 99 + 1:02d}"
        route_geometry = {
            "type": "LineString",
            "coordinates": [
                [float(from_sub["longitude"]), float(from_sub["latitude"])],
                [float(to_sub["longitude"]), float(to_sub["latitude"])],
            ],
        }
        row = {
            "circuit_id": circuit_id,
            "asset_type": asset_type,
            "from_substation_id": from_sub["substation_id"],
            "to_substation_id": to_sub["substation_id"],
            "voltage_kv": ctx.rng.choice([400, 275, 132, 33]),
            "length_km": round(ctx.rng.uniform(1.4, 82.0), 1),
            "thermal_rating_mva": round(ctx.rng.uniform(120.0, 2200.0), 1),
            "conductor_type": ctx.rng.choice(CONDUCTORS),
            "commissioning_year": ctx.rng.randint(1970, 2024),
            "last_inspection_date": random_date(ctx.rng, date(2024, 1, 1), date(2026, 5, 1)).isoformat(),
            "condition_score": ctx.rng.randint(1, 5),
            "route_geometry": json.dumps(route_geometry, separators=(",", ":")),
        }
        rows.append(row)
        ctx.circuits.append(row)
        add_asset(ctx, "circuit", circuit_id)

    write_csv_gz(ctx.output_dir / "circuits.csv.gz", fieldnames, rows)


def generate_transformers(ctx: GenerationContext) -> None:
    fieldnames = [
        "transformer_id",
        "substation_id",
        "rating_mva",
        "primary_voltage_kv",
        "secondary_voltage_kv",
        "vector_group",
        "oil_volume_litres",
        "manufactured_year",
        "manufacturer",
        "age_years",
        "health_index",
        "dissolved_gas_ppm",
        "risk_category",
    ]

    rows = []
    for index in range(ctx.counts["transformers"]):
        substation = ctx.substations[index % len(ctx.substations)]
        manufactured_year = ctx.rng.randint(1972, 2022)
        age_years = 2026 - manufactured_year
        health_index = round(max(0.8, 9.5 - age_years * 0.08 + ctx.rng.uniform(-0.9, 0.9)), 1)
        row = {
            "transformer_id": f"TXF-{substation['substation_id'][-5:]}-{index % 999 + 1:03d}",
            "substation_id": substation["substation_id"],
            "rating_mva": round(ctx.rng.uniform(60.0, 900.0), 1),
            "primary_voltage_kv": ctx.rng.choice([400, 275, 132]),
            "secondary_voltage_kv": ctx.rng.choice([275, 132, 33, 11]),
            "vector_group": ctx.rng.choice(["YNd11", "Dyn11", "YNyn0", "YNd1"]),
            "oil_volume_litres": ctx.rng.randint(7000, 52000),
            "manufactured_year": manufactured_year,
            "manufacturer": ctx.rng.choice(MANUFACTURERS),
            "age_years": age_years,
            "health_index": health_index,
            "dissolved_gas_ppm": round(ctx.rng.uniform(18.0, 340.0), 1),
            "risk_category": weighted_choice(ctx.rng, [("low", 25), ("medium", 45), ("high", 22), ("critical", 8)]),
        }
        rows.append(row)
        ctx.transformers.append(row)
        add_asset(ctx, "transformer", row["transformer_id"])

    write_csv_gz(ctx.output_dir / "transformers.csv.gz", fieldnames, rows)


def generate_scada_telemetry(ctx: GenerationContext) -> None:
    fieldnames = [
        "measurement_id",
        "timestamp",
        "substation_id",
        "circuit_id",
        "measurement_type",
        "value",
        "unit",
        "quality_flag",
        "source_system",
    ]
    base = datetime(2026, 1, 1, tzinfo=timezone.utc)
    measurement_specs = {
        "active_power": ("MW", 80.0, 1800.0),
        "reactive_power": ("MVAr", -220.0, 320.0),
        "voltage": ("kV", 10.5, 410.0),
        "current": ("A", 40.0, 2800.0),
        "frequency": ("Hz", 49.75, 50.25),
    }

    def rows() -> Iterable[dict]:
        for index in range(ctx.counts["scada_telemetry"]):
            circuit = ctx.circuits[index % len(ctx.circuits)]
            substation_id = circuit["from_substation_id"]
            measurement_type = list(measurement_specs)[index % len(measurement_specs)]
            unit, low, high = measurement_specs[measurement_type]
            yield {
                "measurement_id": f"meas-{index + 1:09d}",
                "timestamp": iso_timestamp(base, 5 * index),
                "substation_id": substation_id,
                "circuit_id": circuit["circuit_id"],
                "measurement_type": measurement_type,
                "value": round(ctx.rng.uniform(low, high), 3),
                "unit": unit,
                "quality_flag": weighted_choice(ctx.rng, [("good", 94), ("suspect", 4), ("bad", 1), ("missing", 1)]),
                "source_system": f"SCADA-{region_for_index(index)[1]}",
            }

    write_csv_gz(ctx.output_dir / "scada_telemetry.csv.gz", fieldnames, rows())


def generate_load_dispatch(ctx: GenerationContext) -> None:
    fieldnames = [
        "settlement_date",
        "settlement_period",
        "grid_supply_point_id",
        "demand_mw",
        "generation_mw",
        "net_demand_mw",
        "frequency_hz",
        "inertia_gws2",
        "data_source",
    ]
    start = date(2026, 1, 1)
    gsp_ids = ctx.gsp_ids or [f"GSP-FALLBACK-{index + 1:03d}" for index in range(10)]

    def rows() -> Iterable[dict]:
        for index in range(ctx.counts["load_dispatch"]):
            settlement_date = start + timedelta(days=index // 48)
            settlement_period = index % 48 + 1
            gsp_id = gsp_ids[index % len(gsp_ids)]
            demand = round(ctx.rng.uniform(250.0, 2400.0), 1)
            generation = round(ctx.rng.uniform(0.0, demand * 0.35), 1)
            yield {
                "settlement_date": settlement_date.isoformat(),
                "settlement_period": settlement_period,
                "grid_supply_point_id": gsp_id,
                "demand_mw": demand,
                "generation_mw": generation,
                "net_demand_mw": round(demand - generation, 1),
                "frequency_hz": round(ctx.rng.uniform(49.85, 50.10), 2),
                "inertia_gws2": round(ctx.rng.uniform(95.0, 220.0), 1),
                "data_source": weighted_choice(ctx.rng, [("metered", 72), ("forecast", 18), ("estimated", 10)]),
            }

    write_csv_gz(ctx.output_dir / "load_dispatch.csv.gz", fieldnames, rows())


def generate_frequency_events(ctx: GenerationContext) -> None:
    fieldnames = [
        "event_id",
        "event_timestamp",
        "nadir_hz",
        "recovery_timestamp",
        "cause",
        "automatic_frequency_response_mw",
        "dno_region",
        "severity",
    ]
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)

    rows = []
    for index in range(ctx.counts["frequency_events"]):
        event_time = start + timedelta(days=index * 2, minutes=ctx.rng.randint(0, 1440))
        recovery_seconds = ctx.rng.randint(12, 160)
        severity = weighted_choice(ctx.rng, [("low", 20), ("medium", 40), ("high", 30), ("critical", 10)])
        rows.append(
            {
                "event_id": f"FREQ-2026-{index + 1:05d}",
                "event_timestamp": event_time.isoformat().replace("+00:00", "Z"),
                "nadir_hz": round(ctx.rng.uniform(49.55, 49.95), 2),
                "recovery_timestamp": (event_time + timedelta(seconds=recovery_seconds)).isoformat().replace("+00:00", "Z"),
                "cause": ctx.rng.choice(["Large generator loss", "Interconnector trip", "Demand surge", "Protection mis-operation"]),
                "automatic_frequency_response_mw": round(ctx.rng.uniform(180.0, 1600.0), 1),
                "dno_region": "national" if index % 4 else region_for_index(index)[0],
                "severity": severity,
            }
        )

    write_csv_gz(ctx.output_dir / "frequency_events.csv.gz", fieldnames, rows)


def generate_smart_meters(ctx: GenerationContext) -> None:
    fieldnames = [
        "meter_id",
        "mpan",
        "meter_serial_number",
        "meter_type",
        "installation_date",
        "property_type",
        "address_postcode",
        "dno_region",
        "supplier_id",
        "comms_hub_firmware",
        "status",
        "hh_data_enabled",
    ]

    rows = []
    postcode_prefixes = ["TS", "NE", "LS", "B", "E", "SW", "CF", "M", "NR", "EX"]
    suppliers = ["SUP-EON", "SUP-OVO", "SUP-EDF", "SUP-OCT", "SUP-BG"]
    for index in range(ctx.counts["smart_meters"]):
        _, _, dno_region = region_for_index(index)
        mpan = f"10{index + 1:011d}"
        row = {
            "meter_id": f"MPAN-{mpan}",
            "mpan": mpan,
            "meter_serial_number": f"G4-{ctx.rng.choice('ABCDEFGH')}{ctx.rng.randint(10000, 99999)}",
            "meter_type": weighted_choice(ctx.rng, [("SMETS2", 80), ("SMETS1", 14), ("traditional", 6)]),
            "installation_date": random_date(ctx.rng, date(2018, 1, 1), date(2026, 4, 30)).isoformat(),
            "property_type": weighted_choice(ctx.rng, [("domestic", 78), ("SME", 16), ("industrial", 6)]),
            "address_postcode": f"{postcode_prefixes[index % len(postcode_prefixes)]}{ctx.rng.randint(1, 9)} {ctx.rng.randint(1, 9)}{ctx.rng.choice('ABCDEFGHJK')}{ctx.rng.choice('ABCDEFGHJK')}",
            "dno_region": dno_region,
            "supplier_id": ctx.rng.choice(suppliers),
            "comms_hub_firmware": f"CHv{ctx.rng.randint(1, 3)}.{ctx.rng.randint(0, 9)}.{ctx.rng.randint(0, 9)}",
            "status": weighted_choice(ctx.rng, [("active", 94), ("faulty", 4), ("decommissioned", 2)]),
            "hh_data_enabled": str(ctx.rng.random() < 0.88).lower(),
        }
        rows.append(row)
        ctx.smart_meters.append(row)

    write_csv_gz(ctx.output_dir / "smart_meters.csv.gz", fieldnames, rows)


def generate_hh_consumption(ctx: GenerationContext) -> None:
    fieldnames = [
        "reading_id",
        "meter_id",
        "settlement_date",
        "settlement_period",
        "consumption_kwh",
        "read_type",
        "quality_flag",
        "received_timestamp",
    ]
    base = datetime(2026, 1, 1, tzinfo=timezone.utc)
    load_profiles = {"domestic": (0.12, 2.8), "SME": (0.8, 11.0), "industrial": (3.5, 38.0)}

    def rows() -> Iterable[dict]:
        for index in range(ctx.counts["hh_consumption"]):
            meter = ctx.smart_meters[index % len(ctx.smart_meters)]
            settlement_date = date(2026, 1, 1) + timedelta(days=index // 48)
            settlement_period = index % 48 + 1
            low, high = load_profiles[meter["property_type"]]
            yield {
                "reading_id": f"rdg-{index + 1:09d}",
                "meter_id": meter["meter_id"],
                "settlement_date": settlement_date.isoformat(),
                "settlement_period": settlement_period,
                "consumption_kwh": round(ctx.rng.uniform(low, high), 3),
                "read_type": weighted_choice(ctx.rng, [("actual", 84), ("estimated", 11), ("substitute", 5)]),
                "quality_flag": weighted_choice(ctx.rng, [("valid", 91), ("gap_filled", 5), ("missing", 2), ("invalid", 2)]),
                "received_timestamp": iso_timestamp(base, 30 * index + ctx.rng.randint(1, 180)),
            }

    write_csv_gz(ctx.output_dir / "hh_consumption.csv.gz", fieldnames, rows())


def generate_incidents(ctx: GenerationContext) -> None:
    fieldnames = [
        "incident_id",
        "fault_timestamp",
        "asset_id",
        "asset_type",
        "fault_type",
        "fault_cause",
        "customers_affected",
        "supply_interrupted_timestamp",
        "supply_restored_timestamp",
        "duration_minutes",
        "energy_not_supplied_kwh",
        "saidi_contribution_minutes",
        "protection_operation",
        "network_voltage_kv",
        "region",
        "weather_conditions",
    ]
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)

    def rows() -> Iterable[dict]:
        for index in range(ctx.counts["network_incidents"]):
            asset_type, asset_id = ctx.all_asset_refs[index % len(ctx.all_asset_refs)]
            if asset_type == "substation":
                region = next(sub["region"] for sub in ctx.substations if sub["substation_id"] == asset_id)
            elif asset_type == "transformer":
                transformer = ctx.transformers[index % len(ctx.transformers)]
                region = next(sub["region"] for sub in ctx.substations if sub["substation_id"] == transformer["substation_id"])
            else:
                circuit = ctx.circuits[index % len(ctx.circuits)]
                region = next(sub["region"] for sub in ctx.substations if sub["substation_id"] == circuit["from_substation_id"])
            fault_time = start + timedelta(minutes=index * 15)
            duration_minutes = ctx.rng.randint(3, 420)
            customers_affected = ctx.rng.randint(20, 25000)
            yield {
                "incident_id": f"INC-2026-{index + 1:05d}",
                "fault_timestamp": fault_time.isoformat().replace("+00:00", "Z"),
                "asset_id": asset_id,
                "asset_type": "overhead_line" if asset_type == "circuit" else asset_type,
                "fault_type": weighted_choice(ctx.rng, [("transient", 45), ("sustained", 40), ("planned", 15)]),
                "fault_cause": ctx.rng.choice(FAULT_CAUSES),
                "customers_affected": customers_affected,
                "supply_interrupted_timestamp": fault_time.isoformat().replace("+00:00", "Z"),
                "supply_restored_timestamp": (fault_time + timedelta(minutes=duration_minutes)).isoformat().replace("+00:00", "Z"),
                "duration_minutes": duration_minutes,
                "energy_not_supplied_kwh": round(customers_affected * ctx.rng.uniform(0.8, 11.5), 1),
                "saidi_contribution_minutes": round(customers_affected / 245_000_000, 6),
                "protection_operation": f"PROT-{region_for_index(index)[1]}-{index % 999:03d}",
                "network_voltage_kv": ctx.rng.choice([400, 275, 132, 33, 11]),
                "region": region,
                "weather_conditions": ctx.rng.choice(WEATHER_CONDITIONS),
            }

    write_csv_gz(ctx.output_dir / "network_incidents.csv.gz", fieldnames, rows())


def generate_reliability_kpis(ctx: GenerationContext) -> None:
    fieldnames = [
        "kpi_id",
        "dno_region",
        "reporting_year",
        "reporting_quarter",
        "total_customers",
        "saidi_minutes",
        "saifi_interruptions",
        "caidi_minutes",
        "ci_count",
        "cml_minutes",
        "planned_cml",
        "unplanned_cml",
    ]

    rows = []
    years = list(range(2022, 2027))
    quarters = [1, 2, 3, 4]
    for year in years:
        for quarter in quarters:
            for _, _, dno_region in REGIONS:
                if len(rows) >= ctx.counts["reliability_kpis"]:
                    break
                total_customers = ctx.rng.randint(850_000, 1_950_000)
                saidi = round(ctx.rng.uniform(28.0, 62.0), 1)
                saifi = round(ctx.rng.uniform(0.35, 1.15), 2)
                cml = int(total_customers * saidi)
                planned = int(cml * ctx.rng.uniform(0.08, 0.24))
                rows.append(
                    {
                        "kpi_id": f"KPI-{dno_region[:2].upper()}-{year}-Q{quarter}",
                        "dno_region": dno_region,
                        "reporting_year": year,
                        "reporting_quarter": quarter,
                        "total_customers": total_customers,
                        "saidi_minutes": saidi,
                        "saifi_interruptions": saifi,
                        "caidi_minutes": round(saidi / max(saifi, 0.1), 1),
                        "ci_count": int(total_customers * saifi),
                        "cml_minutes": cml,
                        "planned_cml": planned,
                        "unplanned_cml": cml - planned,
                    }
                )
        if len(rows) >= ctx.counts["reliability_kpis"]:
            break

    write_csv_gz(ctx.output_dir / "reliability_kpis.csv.gz", fieldnames, rows)


def generate_engineers(ctx: GenerationContext) -> None:
    fieldnames = [
        "engineer_id",
        "name",
        "grade",
        "trade",
        "region",
        "team_id",
        "certifications",
        "date_of_last_safety_training",
        "available",
    ]

    first_names = ["James", "Priya", "Aisha", "Tom", "Lewis", "Sophie", "Amir", "Kate", "Daniel", "Megan"]
    last_names = ["Hartley", "Singh", "Lewis", "Davies", "Patel", "Roberts", "Turner", "Wilson", "Ali", "Morgan"]
    rows = []
    for index in range(ctx.counts["engineers"]):
        region, code, _ = region_for_index(index)
        team_id = f"TEAM-{code}-{index % 18 + 1:02d}"
        cert_count = ctx.rng.randint(2, 4)
        certifications = json.dumps(sorted(ctx.rng.sample(CERTIFICATIONS, cert_count)))
        row = {
            "engineer_id": f"ENG-{index + 1:05d}",
            "name": f"{first_names[index % len(first_names)]} {last_names[(index * 3) % len(last_names)]}",
            "grade": weighted_choice(ctx.rng, [("Apprentice", 6), ("Technician", 24), ("Engineer", 36), ("Senior Engineer", 24), ("Lead", 10)]),
            "trade": ctx.rng.choice(TRADES),
            "region": region,
            "team_id": team_id,
            "certifications": certifications,
            "date_of_last_safety_training": random_date(ctx.rng, date(2024, 1, 1), date(2026, 5, 1)).isoformat(),
            "available": str(ctx.rng.random() < 0.82).lower(),
        }
        rows.append(row)
        ctx.engineers.append(row)

    write_csv_gz(ctx.output_dir / "engineers.csv.gz", fieldnames, rows)


def generate_work_orders(ctx: GenerationContext) -> None:
    fieldnames = [
        "work_order_id",
        "work_type",
        "asset_id",
        "asset_type",
        "priority",
        "raised_date",
        "scheduled_start",
        "scheduled_end",
        "actual_start",
        "actual_end",
        "engineer_id",
        "team_id",
        "status",
        "outage_required",
        "description",
        "material_cost_gbp",
        "labour_hours",
    ]
    start = datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc)
    rows = []
    for index in range(ctx.counts["work_orders"]):
        asset_type, asset_id = ctx.all_asset_refs[index % len(ctx.all_asset_refs)]
        engineer = ctx.engineers[index % len(ctx.engineers)]
        scheduled_start = start + timedelta(hours=index % 6000)
        duration_hours = round(ctx.rng.uniform(2.0, 12.0), 2)
        actual_delay_minutes = ctx.rng.randint(0, 90)
        row = {
            "work_order_id": f"WO-2026-{index + 1:06d}",
            "work_type": ctx.rng.choice(WORK_TYPES),
            "asset_id": asset_id,
            "asset_type": "overhead_line" if asset_type == "circuit" else asset_type,
            "priority": weighted_choice(ctx.rng, [("P1", 10), ("P2", 28), ("P3", 38), ("P4", 24)]),
            "raised_date": (scheduled_start.date() - timedelta(days=ctx.rng.randint(1, 45))).isoformat(),
            "scheduled_start": scheduled_start.isoformat().replace("+00:00", "Z"),
            "scheduled_end": (scheduled_start + timedelta(hours=duration_hours)).isoformat().replace("+00:00", "Z"),
            "actual_start": (scheduled_start + timedelta(minutes=actual_delay_minutes)).isoformat().replace("+00:00", "Z"),
            "actual_end": (scheduled_start + timedelta(minutes=actual_delay_minutes) + timedelta(hours=duration_hours)).isoformat().replace("+00:00", "Z"),
            "engineer_id": engineer["engineer_id"],
            "team_id": engineer["team_id"],
            "status": weighted_choice(ctx.rng, [("completed", 62), ("in_progress", 12), ("planned", 18), ("draft", 4), ("cancelled", 4)]),
            "outage_required": str(ctx.rng.random() < 0.44).lower(),
            "description": f"{ctx.rng.choice(['Annual inspection', 'Protection test', 'Oil sample', 'Thermal imaging', 'Condition assessment'])} on {asset_id}",
            "material_cost_gbp": round(ctx.rng.uniform(150.0, 9500.0), 2),
            "labour_hours": duration_hours,
        }
        rows.append(row)
        ctx.work_orders.append(row)

    write_csv_gz(ctx.output_dir / "work_orders.csv.gz", fieldnames, rows)


def generate_customer_accounts(ctx: GenerationContext) -> None:
    fieldnames = [
        "customer_id",
        "customer_type",
        "supplier_id",
        "mpan",
        "postcode",
        "voltage_connection",
        "agreed_capacity_kva",
        "connection_date",
        "tariff_type",
        "vulnerable_customer",
        "ev_charger_registered",
    ]

    rows = []
    for index in range(ctx.counts["customer_accounts"]):
        meter = ctx.smart_meters[index % len(ctx.smart_meters)]
        customer_type = weighted_choice(ctx.rng, [("domestic", 78), ("SME", 15), ("I&C", 5), ("generation", 2)])
        row = {
            "customer_id": f"CUST-{index + 1:09d}",
            "customer_type": customer_type,
            "supplier_id": meter["supplier_id"],
            "mpan": meter["mpan"],
            "postcode": meter["address_postcode"],
            "voltage_connection": weighted_choice(ctx.rng, [("LV", 88), ("HV", 10), ("EHV", 2)]),
            "agreed_capacity_kva": round(ctx.rng.uniform(15.0, 800.0 if customer_type != "domestic" else 100.0), 1),
            "connection_date": random_date(ctx.rng, date(1995, 1, 1), date(2026, 1, 31)).isoformat(),
            "tariff_type": ctx.rng.choice(TARIFFS),
            "vulnerable_customer": str(customer_type == "domestic" and ctx.rng.random() < 0.12).lower(),
            "ev_charger_registered": str(customer_type == "domestic" and ctx.rng.random() < 0.19).lower(),
        }
        rows.append(row)
        ctx.customers.append(row)

    write_csv_gz(ctx.output_dir / "customer_accounts.csv.gz", fieldnames, rows)


def generate_market_settlements(ctx: GenerationContext) -> None:
    fieldnames = [
        "settlement_run_id",
        "settlement_date",
        "settlement_period",
        "bmu_id",
        "bmu_type",
        "fuel_type",
        "metered_volume_mwh",
        "bid_offer_accepted_volume_mwh",
        "system_buy_price_gbp_mwh",
        "system_sell_price_gbp_mwh",
        "imbalance_cost_gbp",
    ]
    start = date(2026, 1, 1)
    bmu_types = ["generation", "demand", "interconnector", "storage"]

    def rows() -> Iterable[dict]:
        for index in range(ctx.counts["market_settlements"]):
            settlement_date = start + timedelta(days=index // 48)
            settlement_period = index % 48 + 1
            bmu_type = bmu_types[index % len(bmu_types)]
            metered = round(ctx.rng.uniform(5.0, 420.0), 1)
            buy_price = round(ctx.rng.uniform(45.0, 180.0), 2)
            sell_price = round(max(30.0, buy_price - ctx.rng.uniform(0.5, 12.0)), 2)
            yield {
                "settlement_run_id": f"SF-{settlement_date.isoformat()}-{settlement_period:02d}",
                "settlement_date": settlement_date.isoformat(),
                "settlement_period": settlement_period,
                "bmu_id": f"{bmu_type[:1].upper()}_{index % 9999:04d}",
                "bmu_type": bmu_type,
                "fuel_type": ctx.rng.choice(FUEL_TYPES),
                "metered_volume_mwh": metered,
                "bid_offer_accepted_volume_mwh": round(ctx.rng.uniform(0.0, metered * 0.25), 1),
                "system_buy_price_gbp_mwh": buy_price,
                "system_sell_price_gbp_mwh": sell_price,
                "imbalance_cost_gbp": round(metered * (buy_price - sell_price), 2),
            }

    write_csv_gz(ctx.output_dir / "market_settlements.csv.gz", fieldnames, rows())


def generate_carbon_intensity(ctx: GenerationContext) -> None:
    fieldnames = [
        "record_id",
        "timestamp",
        "region",
        "forecast_intensity_gco2_kwh",
        "actual_intensity_gco2_kwh",
        "generation_mix_gas_pct",
        "generation_mix_nuclear_pct",
        "generation_mix_wind_pct",
        "generation_mix_solar_pct",
        "generation_mix_hydro_pct",
        "generation_mix_biomass_pct",
        "generation_mix_coal_pct",
        "generation_mix_imports_pct",
        "index",
    ]
    base = datetime(2026, 1, 1, tzinfo=timezone.utc)
    carbon_regions = ["North East England", "North West England", "Yorkshire", "South East England", "Wales"]

    def rows() -> Iterable[dict]:
        for index in range(ctx.counts["carbon_intensity"]):
            gas = ctx.rng.uniform(10.0, 38.0)
            nuclear = ctx.rng.uniform(8.0, 24.0)
            wind = ctx.rng.uniform(18.0, 52.0)
            solar = ctx.rng.uniform(2.0, 12.0)
            hydro = ctx.rng.uniform(0.0, 6.0)
            biomass = ctx.rng.uniform(1.0, 8.0)
            coal = ctx.rng.uniform(0.0, 1.5)
            imports = max(0.0, 100.0 - (gas + nuclear + wind + solar + hydro + biomass + coal))
            actual = int(ctx.rng.uniform(60.0, 260.0))
            yield {
                "record_id": f"ci-{index + 1:08d}",
                "timestamp": iso_timestamp(base, 30 * index),
                "region": carbon_regions[index % len(carbon_regions)],
                "forecast_intensity_gco2_kwh": actual + ctx.rng.randint(-12, 18),
                "actual_intensity_gco2_kwh": actual,
                "generation_mix_gas_pct": round(gas, 1),
                "generation_mix_nuclear_pct": round(nuclear, 1),
                "generation_mix_wind_pct": round(wind, 1),
                "generation_mix_solar_pct": round(solar, 1),
                "generation_mix_hydro_pct": round(hydro, 1),
                "generation_mix_biomass_pct": round(biomass, 1),
                "generation_mix_coal_pct": round(coal, 1),
                "generation_mix_imports_pct": round(imports, 1),
                "index": weighted_choice(ctx.rng, [("very_low", 8), ("low", 28), ("moderate", 36), ("high", 20), ("very_high", 8)]),
            }

    write_csv_gz(ctx.output_dir / "carbon_intensity.csv.gz", fieldnames, rows())


def generate_corporate_emissions(ctx: GenerationContext) -> None:
    fieldnames = [
        "emissions_id",
        "reporting_period",
        "emission_scope",
        "emission_source",
        "activity_data",
        "emission_factor",
        "emissions_tco2e",
        "methodology",
    ]
    scopes = ["Scope 1", "Scope 2", "Scope 3"]
    sources = ["SF6 leakage", "Fleet diesel", "Purchased electricity", "Business travel", "Contractor transport"]

    rows = []
    for index in range(ctx.counts["corporate_emissions"]):
        activity = round(ctx.rng.uniform(2.5, 240.0), 2)
        factor = round(ctx.rng.uniform(120.0, 22_800.0), 1)
        rows.append(
            {
                "emissions_id": f"EMIS-{2023 + index // 12}-Q{index % 4 + 1}-{index + 1:03d}",
                "reporting_period": f"{2023 + index // 12}-Q{index % 4 + 1}",
                "emission_scope": scopes[index % len(scopes)],
                "emission_source": sources[index % len(sources)],
                "activity_data": activity,
                "emission_factor": factor,
                "emissions_tco2e": round(activity * factor / 1000.0, 2),
                "methodology": "GHG Protocol Corporate Standard",
            }
        )

    write_csv_gz(ctx.output_dir / "corporate_emissions.csv.gz", fieldnames, rows)


def generate_riio_reporting(ctx: GenerationContext) -> None:
    fieldnames = [
        "report_id",
        "price_control",
        "reporting_year",
        "company",
        "totex_allowed_gbpm",
        "totex_actual_gbpm",
        "capex_gbpm",
        "opex_gbpm",
        "roe_pct",
        "incentive_revenue_gbpm",
        "network_output_measure",
        "nom_target",
        "nom_actual",
    ]
    measures = ["NOM-SAIDI", "NOM-SAIFI", "Connection-Timeliness", "Asset-Health", "Safety-Performance"]
    controls = ["RIIO-T2", "RIIO-ED2"]
    rows = []
    for year in range(2022, 2027):
        for measure in measures:
            if len(rows) >= ctx.counts["riio_reporting"]:
                break
            totex_allowed = round(ctx.rng.uniform(900.0, 2200.0), 1)
            totex_actual = round(totex_allowed * ctx.rng.uniform(0.88, 1.06), 1)
            rows.append(
                {
                    "report_id": f"RIIO-{controls[len(rows) % len(controls)]}-{year}-{measure[:3].upper()}",
                    "price_control": controls[len(rows) % len(controls)],
                    "reporting_year": year,
                    "company": "National Grid Electricity Transmission",
                    "totex_allowed_gbpm": totex_allowed,
                    "totex_actual_gbpm": totex_actual,
                    "capex_gbpm": round(totex_actual * ctx.rng.uniform(0.45, 0.62), 1),
                    "opex_gbpm": round(totex_actual * ctx.rng.uniform(0.35, 0.5), 1),
                    "roe_pct": round(ctx.rng.uniform(5.5, 10.8), 1),
                    "incentive_revenue_gbpm": round(ctx.rng.uniform(-20.0, 85.0), 1),
                    "network_output_measure": measure,
                    "nom_target": round(ctx.rng.uniform(20.0, 50.0), 1),
                    "nom_actual": round(ctx.rng.uniform(18.0, 60.0), 1),
                }
            )

    write_csv_gz(ctx.output_dir / "riio_reporting.csv.gz", fieldnames, rows)


def generate_capital_projects(ctx: GenerationContext) -> None:
    fieldnames = [
        "project_id",
        "project_name",
        "project_type",
        "category",
        "status",
        "region",
        "approved_budget_gbpm",
        "actual_spend_to_date_gbpm",
        "planned_completion_date",
        "riio_price_control",
    ]
    categories = ["network_reinforcement", "asset_replacement", "connection", "system_operability", "digital"]
    statuses = ["pipeline", "approved", "in_progress", "completed", "cancelled"]
    rows = []
    for index in range(ctx.counts["capital_projects"]):
        region, code, _ = region_for_index(index)
        budget = round(ctx.rng.uniform(8.0, 780.0), 1)
        spend = round(budget * ctx.rng.uniform(0.05, 0.98), 1)
        row = {
            "project_id": f"CAPEX-{code}-{index + 1:04d}",
            "project_name": f"{region} {ctx.rng.choice(['Grid Reinforcement', 'Substation Renewal', 'Cable Diversion', 'Digital Control Upgrade', 'BESS Connection'])}",
            "project_type": weighted_choice(ctx.rng, [("new_build", 22), ("refurbishment", 30), ("replacement", 38), ("decommissioning", 10)]),
            "category": ctx.rng.choice(categories),
            "status": ctx.rng.choice(statuses),
            "region": region,
            "approved_budget_gbpm": budget,
            "actual_spend_to_date_gbpm": spend,
            "planned_completion_date": random_date(ctx.rng, date(2026, 6, 1), date(2030, 12, 31)).isoformat(),
            "riio_price_control": ctx.rng.choice(["RIIO-T2", "RIIO-ED2"]),
        }
        rows.append(row)
        ctx.projects.append(row)

    write_csv_gz(ctx.output_dir / "capital_projects.csv.gz", fieldnames, rows)


def generate_renewable_sites(ctx: GenerationContext) -> None:
    fieldnames = [
        "site_id",
        "site_name",
        "technology_type",
        "installed_capacity_mw",
        "connection_voltage_kv",
        "connection_substation_id",
        "commissioning_date",
        "developer",
        "cfd_contract_id",
        "strike_price_gbp_mwh",
        "annual_generation_target_gwh",
        "latitude",
        "longitude",
    ]
    developers = ["Orsted", "SSE Renewables", "RWE", "ScottishPower Renewables", "EDF Renewables"]
    rows = []
    for index in range(ctx.counts["renewable_sites"]):
        substation = ctx.substations[index % len(ctx.substations)]
        technology_type = ctx.rng.choice(RENEWABLE_TYPES)
        capacity = round(ctx.rng.uniform(8.0, 1600.0), 1)
        row = {
            "site_id": f"REN-{technology_type[:4].upper()}-{index + 1:05d}",
            "site_name": f"{PLACE_NAMES[index % len(PLACE_NAMES)]} {technology_type.replace('_', ' ').title()}",
            "technology_type": technology_type,
            "installed_capacity_mw": capacity,
            "connection_voltage_kv": ctx.rng.choice([33, 66, 132, 275, 400]),
            "connection_substation_id": substation["substation_id"],
            "commissioning_date": random_date(ctx.rng, date(2008, 1, 1), date(2026, 5, 1)).isoformat(),
            "developer": ctx.rng.choice(developers),
            "cfd_contract_id": f"CfD-AR{ctx.rng.randint(1, 6)}-{index + 1:05d}",
            "strike_price_gbp_mwh": round(ctx.rng.uniform(42.0, 92.0), 2),
            "annual_generation_target_gwh": round(capacity * ctx.rng.uniform(1.8, 4.6), 1),
            "latitude": round(float(substation["latitude"]) + ctx.rng.uniform(-0.45, 0.45), 4),
            "longitude": round(float(substation["longitude"]) + ctx.rng.uniform(-0.45, 0.45), 4),
        }
        rows.append(row)
        ctx.renewable_sites.append(row)
        add_asset(ctx, "renewable_site", row["site_id"])

    write_csv_gz(ctx.output_dir / "renewable_sites.csv.gz", fieldnames, rows)


def generate_bess_sites(ctx: GenerationContext) -> None:
    fieldnames = [
        "bess_id",
        "site_id",
        "rated_power_mw",
        "usable_capacity_mwh",
        "technology",
        "state_of_charge_pct",
        "cycle_count",
        "efficiency_pct",
        "services",
        "connection_substation_id",
    ]
    rows = []
    services = ["FFR", "DC", "BM", "Constraint Management", "Capacity Market"]
    for index in range(ctx.counts["bess_sites"]):
        renewable = ctx.renewable_sites[index % len(ctx.renewable_sites)]
        row = {
            "bess_id": f"BESS-{index + 1:05d}",
            "site_id": renewable["site_id"],
            "rated_power_mw": round(ctx.rng.uniform(10.0, 160.0), 1),
            "usable_capacity_mwh": round(ctx.rng.uniform(20.0, 320.0), 1),
            "technology": ctx.rng.choice(BESS_TECH),
            "state_of_charge_pct": round(ctx.rng.uniform(8.0, 98.0), 1),
            "cycle_count": ctx.rng.randint(50, 3200),
            "efficiency_pct": round(ctx.rng.uniform(82.0, 96.0), 1),
            "services": json.dumps(sorted(ctx.rng.sample(services, ctx.rng.randint(2, 3)))),
            "connection_substation_id": renewable["connection_substation_id"],
        }
        rows.append(row)
        ctx.bess_sites.append(row)
        add_asset(ctx, "bess_site", row["bess_id"])

    write_csv_gz(ctx.output_dir / "bess_sites.csv.gz", fieldnames, rows)


def generate_weather_observations(ctx: GenerationContext) -> None:
    fieldnames = [
        "obs_id",
        "station_id",
        "timestamp",
        "latitude",
        "longitude",
        "temperature_c",
        "wind_speed_ms",
        "wind_gust_ms",
        "wind_direction_deg",
        "precipitation_mm",
        "visibility_m",
        "lightning_strikes_5km",
        "heat_demand_index",
    ]
    base = datetime(2026, 1, 1, tzinfo=timezone.utc)
    station_count = max(1, ctx.counts["weather_observations"] // 8_760)
    stations = []
    for index in range(station_count):
        region_name, code, _ = region_for_index(index)
        subst = ctx.substations[index % len(ctx.substations)]
        stations.append((f"MET-{code}-{index + 1:03d}", region_name, subst["latitude"], subst["longitude"]))

    def rows() -> Iterable[dict]:
        for index in range(ctx.counts["weather_observations"]):
            station_id, _, lat, lon = stations[index % len(stations)]
            hour_offset = index // len(stations)
            wind_speed = round(ctx.rng.uniform(0.5, 23.0), 1)
            yield {
                "obs_id": f"WX-{station_id}-{hour_offset:05d}",
                "station_id": station_id,
                "timestamp": (base + timedelta(hours=hour_offset)).isoformat().replace("+00:00", "Z"),
                "latitude": lat,
                "longitude": lon,
                "temperature_c": round(ctx.rng.uniform(-6.0, 28.0), 1),
                "wind_speed_ms": wind_speed,
                "wind_gust_ms": round(wind_speed + ctx.rng.uniform(0.0, 14.0), 1),
                "wind_direction_deg": ctx.rng.randint(0, 359),
                "precipitation_mm": round(max(0.0, ctx.rng.gauss(0.8, 1.3)), 1),
                "visibility_m": ctx.rng.randint(500, 20_000),
                "lightning_strikes_5km": ctx.rng.randint(0, 3 if wind_speed > 15 else 1),
                "heat_demand_index": round(ctx.rng.uniform(15.0, 95.0), 1),
            }

    write_csv_gz(ctx.output_dir / "weather_observations.csv.gz", fieldnames, rows())


def generate_document_register(ctx: GenerationContext) -> None:
    fieldnames = [
        "document_id",
        "document_title",
        "document_type",
        "source_system",
        "file_name",
        "file_format",
        "mime_type",
        "language",
        "created_timestamp",
        "last_modified_timestamp",
        "author_owner",
        "version_label",
        "approval_status",
        "effective_date",
        "review_due_date",
        "confidentiality",
        "retention_class",
        "business_unit",
        "site_or_asset_id",
        "linked_project_id",
        "linked_work_order_id",
        "storage_url",
        "file_size_bytes",
        "page_count",
        "ocr_required",
    ]
    start = datetime(2022, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 5, 1, tzinfo=timezone.utc)
    business_units = ["Electricity Transmission", "Distribution Operations", "Grid Control", "Commercial", "Regulatory Affairs"]
    owners = [
        "Grid Operations Engineering",
        "Asset Strategy",
        "Capital Delivery",
        "Commercial Management",
        "Regulatory Reporting",
    ]

    rows = []
    for index in range(ctx.counts["document_register"]):
        document_type = weighted_choice(
            ctx.rng,
            [
                ("procedure", 25),
                ("manual", 16),
                ("drawing", 14),
                ("contract", 12),
                ("policy", 8),
                ("report", 11),
                ("correspondence", 9),
                ("permit", 5),
            ],
        )
        file_format, mime_type = ctx.rng.choice(DOC_FORMATS)
        created = random_timestamp(ctx.rng, start, end)
        effective = random_date(ctx.rng, date(2022, 1, 1), date(2026, 5, 1))
        asset_type, asset_id = ctx.all_asset_refs[index % len(ctx.all_asset_refs)]
        linked_project = ctx.projects[index % len(ctx.projects)]["project_id"] if index % 3 == 0 else ""
        linked_work_order = ctx.work_orders[index % len(ctx.work_orders)]["work_order_id"] if index % 4 == 0 else ""
        doc_id = f"DOC-{document_type[:3].upper()}-{index + 1:08d}"
        title_object = asset_id if asset_id else PLACE_NAMES[index % len(PLACE_NAMES)]
        row = {
            "document_id": doc_id,
            "document_title": f"{document_type.replace('_', ' ').title()} for {title_object}",
            "document_type": document_type,
            "source_system": ctx.rng.choice(DOC_SYSTEMS),
            "file_name": f"{doc_id.lower()}.{file_format}",
            "file_format": file_format,
            "mime_type": mime_type,
            "language": "en-GB",
            "created_timestamp": created,
            "last_modified_timestamp": random_timestamp(ctx.rng, datetime.fromisoformat(created.replace('Z', '+00:00')), end),
            "author_owner": ctx.rng.choice(owners),
            "version_label": f"v{ctx.rng.randint(1, 7)}.{ctx.rng.randint(0, 9)}",
            "approval_status": weighted_choice(ctx.rng, [("approved", 58), ("draft", 10), ("under_review", 14), ("superseded", 12), ("expired", 6)]),
            "effective_date": effective.isoformat(),
            "review_due_date": (effective + timedelta(days=365 * ctx.rng.randint(1, 3))).isoformat(),
            "confidentiality": weighted_choice(ctx.rng, [("internal", 68), ("confidential", 20), ("public", 8), ("market_sensitive", 4)]),
            "retention_class": f"{document_type.title()}-{ctx.rng.choice([3, 5, 7, 10])}Y",
            "business_unit": ctx.rng.choice(business_units),
            "site_or_asset_id": asset_id if index % 5 != 0 else "",
            "linked_project_id": linked_project,
            "linked_work_order_id": linked_work_order,
            "storage_url": f"https://example.sharepoint.com/sites/foundryiq/{doc_id}",
            "file_size_bytes": ctx.rng.randint(48_000, 15_000_000),
            "page_count": ctx.rng.randint(1, 220),
            "ocr_required": str(file_format in {"tiff", "msg"} or ctx.rng.random() < 0.18).lower(),
        }
        rows.append(row)
        ctx.documents.append(row)
        ctx.documents_by_type[document_type].append(doc_id)

    write_csv_gz(ctx.output_dir / "document_register.csv.gz", fieldnames, rows)


def generate_document_chunks(ctx: GenerationContext) -> None:
    fieldnames = [
        "chunk_id",
        "document_id",
        "chunk_index",
        "section_heading",
        "page_number",
        "start_char_offset",
        "end_char_offset",
        "text_content",
        "contains_tables",
        "contains_diagram_reference",
        "entity_tags",
        "sensitivity_labels",
        "embedding_vector",
        "extraction_confidence",
        "extraction_method",
    ]
    headings = [
        "Scope and Purpose",
        "Isolation and Earthing Sequence",
        "Maintenance Requirements",
        "Safety Controls",
        "Commercial Terms",
        "Regulatory Obligations",
        "Inspection Findings",
        "Appendix",
    ]
    extraction_methods = ["native_pdf_text", "ocr", "email_parse", "docx_parse"]

    def rows() -> Iterable[dict]:
        for index in range(ctx.counts["semantic_document_chunks"]):
            document = ctx.documents[index % len(ctx.documents)]
            chunk_index = index // len(ctx.documents) + 1
            start_offset = (index % 40) * 750
            end_offset = start_offset + ctx.rng.randint(420, 980)
            tag_seed = [document["document_type"], "operations" if index % 2 == 0 else "compliance", "asset"]
            yield {
                "chunk_id": f"chunk-{index + 1:09d}",
                "document_id": document["document_id"],
                "chunk_index": chunk_index,
                "section_heading": headings[index % len(headings)],
                "page_number": index % max(1, int(document["page_count"])) + 1,
                "start_char_offset": start_offset,
                "end_char_offset": end_offset,
                "text_content": f"{document['document_type'].title()} guidance for {document['site_or_asset_id'] or document['linked_project_id'] or 'utility operations'} covering control steps, responsibilities, and evidence requirements.",
                "contains_tables": str(index % 5 == 0).lower(),
                "contains_diagram_reference": str(index % 7 == 0).lower(),
                "entity_tags": json.dumps(tag_seed),
                "sensitivity_labels": json.dumps([document["confidentiality"]]),
                "embedding_vector": json.dumps([round(ctx.rng.uniform(-1.0, 1.0), 4) for _ in range(4)]),
                "extraction_confidence": round(ctx.rng.uniform(0.82, 0.999), 3),
                "extraction_method": extraction_methods[index % len(extraction_methods)],
            }

    write_csv_gz(ctx.output_dir / "semantic_document_chunks.csv.gz", fieldnames, rows())


def generate_document_relationships(ctx: GenerationContext) -> None:
    fieldnames = [
        "document_link_id",
        "document_id",
        "related_entity_type",
        "related_entity_id",
        "relationship_type",
        "link_confidence",
        "linked_by",
        "valid_from",
        "valid_to",
        "regulatory_relevance",
    ]
    relation_targets = {
        "substation": ctx.assets_by_type["substation"],
        "transformer": ctx.assets_by_type["transformer"],
        "circuit": ctx.assets_by_type["circuit"],
        "incident": [f"INC-2026-{index + 1:05d}" for index in range(ctx.counts["network_incidents"])],
        "work_order": [work_order["work_order_id"] for work_order in ctx.work_orders],
        "project": [project["project_id"] for project in ctx.projects],
        "customer": [customer["customer_id"] for customer in ctx.customers],
        "supplier": [supplier for supplier in {meter["supplier_id"] for meter in ctx.smart_meters}],
    }
    target_types = list(relation_targets)

    def rows() -> Iterable[dict]:
        for index in range(ctx.counts["document_relationships"]):
            document = ctx.documents[index % len(ctx.documents)]
            target_type = target_types[index % len(target_types)]
            target_id = relation_targets[target_type][index % len(relation_targets[target_type])]
            valid_from = random_date(ctx.rng, date(2022, 1, 1), date(2026, 5, 1))
            yield {
                "document_link_id": f"DLINK-{index + 1:09d}",
                "document_id": document["document_id"],
                "related_entity_type": target_type,
                "related_entity_id": target_id,
                "relationship_type": ctx.rng.choice(RELATIONSHIP_TYPES),
                "link_confidence": round(ctx.rng.uniform(0.65, 0.99), 2),
                "linked_by": weighted_choice(ctx.rng, [("metadata_rule_engine", 48), ("ai_extraction", 34), ("manual", 18)]),
                "valid_from": valid_from.isoformat(),
                "valid_to": (valid_from + timedelta(days=365 * ctx.rng.randint(1, 5))).isoformat(),
                "regulatory_relevance": str(ctx.rng.random() < 0.26).lower(),
            }

    write_csv_gz(ctx.output_dir / "document_relationships.csv.gz", fieldnames, rows())


def generate_contract_correspondence_metadata(ctx: GenerationContext) -> None:
    fieldnames = [
        "record_id",
        "document_id",
        "counterparty_name",
        "agreement_type",
        "contract_start_date",
        "contract_end_date",
        "notice_period_days",
        "contract_value_gbp",
        "sla_response_hours",
        "jurisdiction",
        "signed_date",
        "expiry_risk",
        "obligation_summary",
    ]
    counterparties = [
        "Siemens Energy Ltd",
        "Hitachi Energy UK",
        "Northern Civils Group",
        "Ofgem",
        "RWE Renewables",
        "Balfour Beatty Power Networks",
    ]
    eligible_doc_ids = (
        ctx.documents_by_type["contract"]
        + ctx.documents_by_type["correspondence"]
        + ctx.documents_by_type["permit"]
    )
    if not eligible_doc_ids:
        eligible_doc_ids = [document["document_id"] for document in ctx.documents]

    def rows() -> Iterable[dict]:
        for index in range(ctx.counts["contract_correspondence_metadata"]):
            start_date = random_date(ctx.rng, date(2023, 1, 1), date(2026, 5, 1))
            end_date = start_date + timedelta(days=365 * ctx.rng.randint(1, 5))
            agreement_type = ctx.rng.choice(AGREEMENT_TYPES)
            yield {
                "record_id": f"COMM-{index + 1:09d}",
                "document_id": eligible_doc_ids[index % len(eligible_doc_ids)],
                "counterparty_name": ctx.rng.choice(counterparties),
                "agreement_type": agreement_type,
                "contract_start_date": start_date.isoformat(),
                "contract_end_date": end_date.isoformat(),
                "notice_period_days": ctx.rng.choice([30, 60, 90, 180]),
                "contract_value_gbp": round(ctx.rng.uniform(12_000.0, 25_000_000.0), 2),
                "sla_response_hours": round(ctx.rng.choice([1.0, 2.0, 4.0, 8.0, 24.0]), 1),
                "jurisdiction": ctx.rng.choice(["England and Wales", "Scotland", "United Kingdom"]),
                "signed_date": (start_date - timedelta(days=ctx.rng.randint(5, 90))).isoformat(),
                "expiry_risk": weighted_choice(ctx.rng, [("low", 38), ("medium", 34), ("high", 20), ("critical", 8)]),
                "obligation_summary": f"{agreement_type.replace('_', ' ').title()} obligations for service continuity, reporting, and response performance.",
            }

    write_csv_gz(ctx.output_dir / "contract_correspondence_metadata.csv.gz", fieldnames, rows())


def write_manifest(ctx: GenerationContext, profile: str, seed: int) -> None:
    manifest = {
        "profile": profile,
        "seed": seed,
        "generated_at": datetime.now(tz=timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "files": {f"{name}.csv.gz": count for name, count in ctx.counts.items()},
    }
    (ctx.output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def run_generation(profile: str, output_dir: Path, seed: int) -> None:
    counts = FULL_COUNTS if profile == "full" else SMOKE_COUNTS
    ctx = GenerationContext(rng=random.Random(seed), counts=counts, output_dir=output_dir)
    ensure_output_dir(output_dir)

    steps = [
        ("substations", generate_substations),
        ("circuits", generate_circuits),
        ("transformers", generate_transformers),
        ("scada_telemetry", generate_scada_telemetry),
        ("load_dispatch", generate_load_dispatch),
        ("frequency_events", generate_frequency_events),
        ("smart_meters", generate_smart_meters),
        ("hh_consumption", generate_hh_consumption),
        ("network_incidents", generate_incidents),
        ("reliability_kpis", generate_reliability_kpis),
        ("engineers", generate_engineers),
        ("work_orders", generate_work_orders),
        ("customer_accounts", generate_customer_accounts),
        ("market_settlements", generate_market_settlements),
        ("carbon_intensity", generate_carbon_intensity),
        ("corporate_emissions", generate_corporate_emissions),
        ("riio_reporting", generate_riio_reporting),
        ("capital_projects", generate_capital_projects),
        ("renewable_sites", generate_renewable_sites),
        ("bess_sites", generate_bess_sites),
        ("weather_observations", generate_weather_observations),
        ("document_register", generate_document_register),
        ("semantic_document_chunks", generate_document_chunks),
        ("document_relationships", generate_document_relationships),
        ("contract_correspondence_metadata", generate_contract_correspondence_metadata),
    ]

    for name, step in steps:
        print(f"Generating {name}...", flush=True)
        step(ctx)

    write_manifest(ctx, profile, seed)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate cross-linked synthetic energy utility datasets.")
    parser.add_argument("--profile", choices=["smoke", "full"], default="full")
    parser.add_argument("--output-dir", default=None, help="Target directory for generated files.")
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_dir = Path(args.output_dir or Path("generated_data") / args.profile)
    run_generation(args.profile, output_dir, args.seed)
    print(f"Generated {args.profile} dataset under {output_dir}")


if __name__ == "__main__":
    main()