# IT Support Troubleshooting Playbook

Use this tool on your own computer or an authorized device. All diagnostics are read-only; recommendations require human review.

| Symptom | Evidence to collect | Suggested next step |
| --- | --- | --- |
| Slow application | CPU and memory readings across several samples | Check Task Manager or the system monitor for sustained usage; save work before closing apps |
| Low storage | System disk usage and free space | Review large files and backups; follow approved cleanup policies |
| Websites fail to open | DNS lookup and TCP connection result | Check whether other apps are affected; inspect DNS, VPN and proxy configuration |
| No active interfaces | Active interface count | Check cable, Wi-Fi and adapter settings |
| TCP probe fails | DNS result and TCP result | Check connection, firewall and endpoint availability; do not assume an outage |
| Intermittent problem | Time and repeated readings | Export separate timestamped reports and compare observations |

## Practice workflow

1. Start the dashboard and observe resource readings.
2. Open an ordinary application and compare several samples.
3. Run the opt-in DNS/TCP diagnostic on an authorized network.
4. Read findings and recommendations; avoid destructive changes.
5. Export HTML and JSON reports to a local folder.
6. Write a short support case: symptom, observations, suspected cause, safe next step and verification.
7. Run `python -m pytest -v` and review the results.

The thresholds are heuristics, not definitive diagnoses. Never include credentials or private customer information in a shared report.
