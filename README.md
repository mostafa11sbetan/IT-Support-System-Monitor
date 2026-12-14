# IT Support & System Monitor

[![Diagnostic tests](https://github.com/mostafa11sbetan/IT-Support-System-Monitor/actions/workflows/tests.yml/badge.svg)](https://github.com/mostafa11sbetan/IT-Support-System-Monitor/actions/workflows/tests.yml)

A read-only desktop diagnostic tool and AI-assisted learning portfolio for entry-level IT support. Built with Python, Tkinter and psutil.

## Features
- Live CPU, memory and system disk usage; uptime, RAM and active interface counts.
- Opt-in DNS resolution and TCP port 443 connectivity checks (external test endpoints).
- Threshold-based findings and actionable troubleshooting suggestions.
- Local HTML and JSON report export. No usernames, IP addresses or credentials collected by the reporting logic.
- Background sampling with a responsive desktop interface.
- Automated diagnostic and report tests; Windows/Linux CI configuration.

## Run
Python 3.10+ with Tkinter (on Linux, install your distribution's python3-tk package if absent).

```sh
git clone https://github.com/mostafa11sbetan/IT-Support-System-Monitor.git
cd IT-Support-System-Monitor
python -m pip install -r requirements.txt
python app.py
```

Run tests: `python -m pytest -v`.

## Troubleshooting logic
CPU, RAM and disk warnings begin at 80%; high usage begins at 95%. A single reading cannot establish a persistent issue. DNS checks use example.com; TCP checks connect to 1.1.1.1:443 only after consent. A failed probe may be due to filtering, VPN, endpoint availability or local connectivity. Reports are stored only where selected by the user. Review before sharing, as aggregate OS and usage data may still be sensitive.

## Project structure
- `app.py`: Tkinter dashboard and background tasks.
- `diagnostics.py`: system metrics and heuristic findings.
- `reports.py`: HTML/JSON report generation.
- `tests/`: diagnostic and export tests.
- `.github/workflows/tests.yml`: CI configuration.

## Verified automated tests

The [Windows and Linux CI run](https://github.com/mostafa11sbetan/IT-Support-System-Monitor/actions/runs/49274470442) completed successfully: 14 tests passed on each operating system (28 executions in total). Coverage includes resource thresholds, diagnostic rules, report export and live system sampling. This does not verify the graphical interface or external network endpoints on both platforms.

## Practical support scenarios

See the [troubleshooting playbook](docs/troubleshooting.md) for a repeatable diagnostic workflow and example support scenarios.

## Learning scope
This project is an AI-assisted practice scaffold for hands-on learning, not professional IT experience or an enterprise monitoring solution. It does not change system settings, repair faults automatically, scan networks, or require administrator rights. No Active Directory or PowerShell experience is implied. GUI and external network probes should be tested on the user's own machine. Follow the CI badge for automated test results.
