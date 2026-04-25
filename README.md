# Recon Tool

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
recon_tool/
├── core/
│   ├── main.py
│   ├── input_detector.py
│   ├── ip_resolver.py
│   ├── ip_lookup.py
│   ├── headers.py
│   ├── port_scanner.py
│   ├── username_lookup.py
│   ├── whois_lookup.py
│   ├── subdomain_lookup.py
│   ├── phone_lookup.py
│   └── url_utils.py
├── requirements.txt
└── README.md
```

## Installation

```bash
git clone https://github.com/your-username/recon_tool.git
cd recon_tool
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

## Usage

Run from inside the `core` folder:

```bash
python main.py google.com
python main.py https://httpbin.org/get
python main.py 8.8.8.8
python main.py whitehat05170
python main.py +201001234567
```

You can also show help:

```bash
python main.py --help
```

## Build Windows EXE

Install PyInstaller:

```bash
pip install pyinstaller
```

Then build:

```bash
cd core
pyinstaller --onefile main.py --name recon-tool
```

The executable will be created inside:

```text
core/dist/recon-tool.exe
```

## GitHub Upload

```bash
git init
git add .
git commit -m "Initial recon tool"
git branch -M main
git remote add origin https://github.com/your-username/recon_tool.git
git push -u origin main
```

## Notes

- This project is designed for legal OSINT and public recon only.
- Do not use it against targets you do not own or have permission to test.
- Some network-based features depend on internet access and target behavior.
