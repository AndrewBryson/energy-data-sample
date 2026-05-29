# Energy industry data for use in Foundry IQ

## Synthetic data generator

The repository now includes [generate_fake_data.py](d:/source/energy-data-foundry-iq/generate_fake_data.py), a deterministic Python generator that creates the demo-scale datasets described in the summary table in [data-types-report.md](d:/source/energy-data-foundry-iq/data-types-report.md).

Key characteristics:

- Generates one gzip-compressed CSV per entity plus a `manifest.json`
- Preserves cross-entity references where the report defines them
- Covers both structured utility data and enterprise document metadata/chunks
- Supports a small `smoke` profile and the full demo-sized `full` profile

Example commands:

```powershell
python .\generate_fake_data.py --profile smoke --output-dir .\generated_data\smoke
python .\generate_fake_data.py --profile full --output-dir .\generated_data\full
```

Generated files are written beneath [generated_data](d:/source/energy-data-foundry-iq/generated_data) when those folders exist.