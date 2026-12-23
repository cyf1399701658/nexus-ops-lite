# nexus-ops-lite

A lightweight, zero-dependency Linux server health-check CLI.
One command reports CPU, memory, disk, load average, uptime and
network counters — as a readable summary for humans, or JSON for
dashboards and monitoring scripts.

Born from running a small personal server and wanting a quick
"is everything OK?" check without installing a full monitoring stack.

## Usage

```bash
python3 nexus_ops_lite.py            # human-readable summary
python3 nexus_ops_lite.py --json     # JSON, for dashboards/scripts
python3 nexus_ops_lite.py --path / --path /data   # check extra disks
```

Example output:

```
Host: my-server  uptime: 312h
CPU: 4.2% (2 cores)  load: 0.18 / 0.24 / 0.21
Memory: 61.3% used (1180 MiB / 1925 MiB)
Disk /: 47.9% used
```

## Requirements

- Linux (reads `/proc`)
- Python 3.8+ — no third-party packages

## Roadmap

- [ ] Threshold warnings with non-zero exit codes (for cron/alerts)
- [ ] Service status checks (systemd units)
- [ ] Optional tiny HTTP endpoint serving the JSON report

## License

MIT
