#!/usr/bin/env python3
"""nexus-ops-lite: one-command Linux server health check.

Reads CPU, memory, disk, load, uptime and network counters from /proc
and shutil, prints a human-readable summary or JSON for dashboards.
No third-party dependencies; Python 3.8+.
"""
import argparse
import json
import os
import shutil
import socket
import time


def read_cpu_times():
    with open("/proc/stat") as f:
        parts = [int(x) for x in f.readline().split()[1:]]
    idle = parts[3] + parts[4]
    return idle, sum(parts)


def cpu_percent(interval=0.5):
    idle1, total1 = read_cpu_times()
    time.sleep(interval)
    idle2, total2 = read_cpu_times()
    delta_total = total2 - total1
    if delta_total == 0:
        return 0.0
    return round(100.0 * (1 - (idle2 - idle1) / delta_total), 1)


def memory():
    info = {}
    with open("/proc/meminfo") as f:
        for line in f:
            key, _, rest = line.partition(":")
            info[key] = int(rest.split()[0]) * 1024  # kB -> bytes
    total = info["MemTotal"]
    available = info.get("MemAvailable", info["MemFree"])
    return {
        "total_bytes": total,
        "used_bytes": total - available,
        "used_percent": round(100.0 * (total - available) / total, 1),
    }


def disks(paths):
    result = []
    for path in paths:
        usage = shutil.disk_usage(path)
        result.append({
            "path": path,
            "total_bytes": usage.total,
            "used_bytes": usage.used,
            "used_percent": round(100.0 * usage.used / usage.total, 1),
        })
    return result


def load_and_uptime():
    with open("/proc/loadavg") as f:
        load1, load5, load15 = (float(x) for x in f.read().split()[:3])
    with open("/proc/uptime") as f:
        uptime_seconds = float(f.read().split()[0])
    return {
        "load_1m": load1, "load_5m": load5, "load_15m": load15,
        "uptime_seconds": int(uptime_seconds),
    }


def network():
    interfaces = []
    with open("/proc/net/dev") as f:
        lines = f.readlines()[2:]
    for line in lines:
        name, _, rest = line.partition(":")
        fields = rest.split()
        interfaces.append({
            "interface": name.strip(),
            "rx_bytes": int(fields[0]),
            "tx_bytes": int(fields[8]),
        })
    return interfaces


def collect(paths):
    report = {
        "hostname": socket.gethostname(),
        "timestamp": int(time.time()),
        "cpu_percent": cpu_percent(),
        "cpu_count": os.cpu_count(),
        "memory": memory(),
        "disks": disks(paths),
        "network": network(),
    }
    report.update(load_and_uptime())
    return report


def human(report):
    mem = report["memory"]
    lines = [
        f"Host: {report['hostname']}  uptime: {report['uptime_seconds'] // 3600}h",
        f"CPU: {report['cpu_percent']}% ({report['cpu_count']} cores)  "
        f"load: {report['load_1m']} / {report['load_5m']} / {report['load_15m']}",
        f"Memory: {mem['used_percent']}% used "
        f"({mem['used_bytes'] // 2**20} MiB / {mem['total_bytes'] // 2**20} MiB)",
    ]
    for disk in report["disks"]:
        lines.append(f"Disk {disk['path']}: {disk['used_percent']}% used")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="output JSON")
    parser.add_argument("--path", action="append", default=["/"],
                        help="disk path to check (repeatable)")
    args = parser.parse_args()
    report = collect(args.path)
    print(json.dumps(report, indent=2) if args.json else human(report))


if __name__ == "__main__":
    main()
