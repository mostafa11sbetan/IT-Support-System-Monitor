"""Read-only system diagnostics. No repair commands or privileged operations."""
from datetime import datetime, timezone
import os
import platform
import socket
import time
import psutil


def snapshot():
    memory = psutil.virtual_memory()
    root = os.environ.get("SystemDrive", "C:") + "\\" if platform.system() == "Windows" else os.sep
    disk = psutil.disk_usage(root)
    counters = psutil.net_io_counters()
    return {
        'timestamp': datetime.now(timezone.utc).isoformat(),
        'os': platform.system(), 'os_release': platform.release(),
        'cpu_percent': psutil.cpu_percent(interval=0.25),
        'memory_percent': memory.percent,
        'memory_total_gib': round(memory.total / 1024**3, 2),
        'disk_percent': disk.percent,
        'disk_free_gib': round(disk.free / 1024**3, 2),
        'uptime_hours': round((time.time() - psutil.boot_time()) / 3600, 2),
        'active_interfaces': sum(1 for x in psutil.net_if_stats().values() if x.isup),
        'sent_mib': round(counters.bytes_sent / 1024**2, 2) if counters else None,
        'received_mib': round(counters.bytes_recv / 1024**2, 2) if counters else None,
    }


def network_check():
    """A bounded, opt-in TCP test and DNS lookup. No scanning or ICMP."""
    result = {'dns': 'unknown', 'tcp': 'unknown', 'tcp_latency_ms': None}
    # A daemon worker in the UI keeps the interface responsive; OS DNS timeouts vary.
    try:
        socket.getaddrinfo('example.com', 443, type=socket.SOCK_STREAM)
        result['dns'] = 'pass'
    except OSError:
        result['dns'] = 'fail'
    start = time.monotonic()
    try:
        with socket.create_connection(('1.1.1.1', 443), timeout=3):
            result['tcp'] = 'pass'
            result['tcp_latency_ms'] = round((time.monotonic() - start) * 1000, 1)
    except OSError:
        result['tcp'] = 'fail'
    return result


def diagnose(metrics, network=None):
    findings = []
    def add(level, area, message, action):
        findings.append(dict(level=level, area=area, message=message, action=action))
    for key, area, warn, high, action in [
        ('cpu_percent', 'CPU', 80, 95, 'Check Task Manager for sustained CPU usage; close unnecessary apps safely.'),
        ('memory_percent', 'Memory', 80, 95, 'Review memory-heavy apps and save work before closing them.'),
        ('disk_percent', 'System disk', 80, 95, 'Review storage usage and back up important files before cleanup.'),
    ]:
        value = metrics.get(key)
        if value is not None and value >= warn:
            add('High' if value >= high else 'Warning', area, f'Usage is {value:.1f}%.', action)
    if metrics.get('active_interfaces') == 0:
        add('Warning', 'Network', 'No active network interfaces reported.', 'Check Wi-Fi or Ethernet settings and cable connections.')
    if network:
        if network.get('dns') == 'fail' and network.get('tcp') == 'pass':
            add('Warning', 'DNS', 'DNS lookup failed while TCP connectivity succeeded.', 'Review DNS configuration, VPN and resolver availability.')
        elif network.get('tcp') == 'fail':
            add('Warning', 'Connectivity', 'TCP test endpoint was unreachable.', 'Check connectivity, firewall or proxy rules; endpoint failure alone does not prove an outage.')
        if network.get('dns') == 'fail' and network.get('tcp') != 'pass':
            add('Warning', 'DNS', 'DNS lookup failed.', 'Check network and DNS settings; repeat the test.')
    if not findings:
        add('Info', 'Summary', 'No threshold-based issue detected in this sample.', 'Continue monitoring; this is not a complete health assessment.')
    return findings
