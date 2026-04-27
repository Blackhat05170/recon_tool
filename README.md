# Black Recon

Black Recon is a modular public-OSINT framework with four layers:

- a CLI analyzer
- an AI recon planning agent
- an autonomous one-click recon pipeline
- a web dashboard backed by plugins

## Core Capabilities

- Domain enrichment:
  WHOIS, DNS records, certificate transparency, passive subdomains, headers, resolution
- IP enrichment:
  ASN, ISP, reverse DNS, approximate geolocation, common-port visibility
- URL enrichment:
  hostname extraction, headers, linked IP enrichment
- Username intelligence:
  safe username expansion, public profile checks, public profile media enrichment, safe avatar similarity, graph mapping
- Phone metadata:
  normalization and public numbering hints only
- Output:
  structured JSON, confidence levels, evidence, graph JSON, Graphviz DOT

## Architecture

```text
black_recon/
|-- black_recon.py
|-- core/
|   |-- engine.py
|   |-- planner.py
|   |-- main.py
|   |-- result_utils.py
|   `-- ...
|-- plugins/
|   |-- dns/
|   |-- domain/
|   |-- ip/
|   |-- phone/
|   |-- url/
|   `-- username/
|-- web/
|   |-- app.py
|   |-- run.py
|   `-- static/
|-- pyproject.toml
|-- requirements.txt
`-- README.md
```

## Install

```bash
git clone https://github.com/Blackhat05170/black_recon.git
cd black_recon
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
pip install -r requirements.txt
```

Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## CLI

Run analysis:

```bash
python black_recon.py google.com
python black_recon.py --json 8.8.8.8
python black_recon.py --json whitehat05170
```

Run autonomous mode:

```bash
python black_recon.py --autonomous google.com
python black_recon.py --autonomous --json whitehat05170
```

Run planning mode:

```bash
python black_recon.py --plan google.com
python black_recon.py --plan --autonomous google.com
```

Install as a terminal command:

```bash
pip install -e .
black_recon --json google.com
```

## Web Dashboard

Start the dashboard:

```bash
uvicorn web.app:app --reload
```

Then open:

```text
http://127.0.0.1:8000
```

API endpoints:

```text
GET /api/recon?query=google.com
GET /api/plan?query=google.com
GET /api/plan?query=google.com&autonomous=true
GET /api/autonomous?query=google.com
```

Dashboard highlights:

- interactive profile cards
- public image preview modal
- confidence-scored details panel
- safe avatar similarity percentages for public images only

## Output Model

Every analysis returns:

```json
{
  "entity": "",
  "type": "",
  "results": [],
  "graph": {},
  "enrichment": {},
  "summary": ""
}
```

Each result includes:

- `source`
- `url`
- `evidence`
- `confidence_score`
- `confidence_level`
- `explanation`
- `limitations`
- `profile`
- `media`

The report also includes:

- `media.profile_images`
- `media.public_profiles`
- `cards`
- `avatar_comparisons`

## Safety

- Public data only
- No login bypass
- No password guessing
- No private account access
- No identity certainty claims without strong public proof
- No phone-to-identity linking
