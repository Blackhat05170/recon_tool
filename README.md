# Black Recon

A modular Python OSINT / recon CLI tool for portfolio use.

## Current Features

- Username to public profile links
- Domain to IP resolution
- HTTP headers lookup
- Basic port scanning
- Domain WHOIS lookup
- Passive subdomain lookup
- IP geolocation and ASN lookup
- URL hostname extraction and recon
- Basic phone number parsing and country hinting

## Project Structure

```text
black_recon/
|-- black_recon.py
|-- recon.py
|-- core/
|   |-- main.py
|   |-- input_detector.py
|   |-- ip_resolver.py
|   |-- ip_lookup.py
|   |-- headers.py
|   |-- port_scanner.py
|   |-- username_lookup.py
|   |-- whois_lookup.py
|   |-- subdomain_lookup.py
|   |-- phone_lookup.py
|   `-- url_utils.py
|-- pyproject.toml
|-- requirements.txt
`-- README.md
```

## Installation

```bash
git clone https://github.com/your-username/black_recon.git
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

## CLI Usage

Quick start from the project root:

```bash
python black_recon.py google.com
python black_recon.py https://httpbin.org/get
python black_recon.py 8.8.8.8
python black_recon.py whitehat05170
python black_recon.py +201001234567
```

You can also run it as a module:

```bash
python -m core google.com
```

To install a terminal command locally:

```bash
pip install -e .
```

After that you can use:

```bash
black_recon google.com
black_recon --help
```

## Build Windows EXE

Install PyInstaller:

```bash
pip install pyinstaller
```

Then build:

```bash
pyinstaller --onefile black_recon.py --name black_recon
```

The executable will be created inside:

```text
dist/black_recon.exe
```

## GitHub Upload

```bash
git init
git add .
git commit -m "Initial black recon"
git branch -M main
git remote add origin https://github.com/your-username/black_recon.git
git push -u origin main
```

## Notes

- This project is designed for legal OSINT and public recon only.
- Do not use it against targets you do not own or have permission to test.
- Some network-based features depend on internet access and target behavior.
