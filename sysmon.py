import argparse
import os
import time
import csv
import psutil
from datetime import datetime

def collect():
    return {
        "timestamp": datetime.now().isoformat(),
        "cpu_usage_percent": psutil.cpu_percent(interval=1),
        "memory_usage_percent": psutil.virtual_memory().percent,
        "memory_used_gb": round(psutil.virtual_memory().used / 1e9, 2),
        "disk_usage_percent": psutil.disk_usage('/').percent,
        "network_sent_mb": round(psutil.net_io_counters().bytes_sent / 1e6, 2),
        "network_received_mb": round(psutil.net_io_counters().bytes_recv / 1e6, 2)
    }

def report():
    m = collect()
    print(f"\n{'-'*40}")
    print(f"        System Health Report    -    {m['timestamp']}")
    print(f"{'-'*40}")
    print(f"    CPU Usage: {m['cpu_usage_percent']}%")
    print(f"    Memory Usage: {m['memory_usage_percent']}% ({m['memory_used_gb']} GB used)")
    print(f"    Disk Usage: {m['disk_usage_percent']}%")
    print(f"    Network Sent: {m['network_sent_mb']} MB")
    print(f"    Network Received: {m['network_received_mb']} MB")
    print(f"{'-'*40}\n")
    
def watch(interval):
    print(f"Watching system health every {interval} seconds. Press Ctrl+C to stop.")
    try:
        while True:
            report()
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nStopped watching system health.")

def export(output, interval):
    print(f"Logging to {output} every {interval}s — Ctrl+C to stop")
    try:
        while True:
            m = collect()
            file_exists = os.path.exists(output)
            with open(output, 'a', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=m.keys())
                    if not file_exists:
                        writer.writeheader()
                    writer.writerow(m)
            print(f"[{m['timestamp']}] CPU: {m['cpu_usage_percent']}%, MEM: {m['memory_usage_percent']}%")
            time.sleep(interval)
    except KeyboardInterrupt:
        print(f"Stopped, results saved to {output}")

def main():
    parser = argparse.ArgumentParser(description="System Health Monitoring Tool")
    sub = parser.add_subparsers(dest='command')
    sub.add_parser('report', help="Print a snapshot of the current system health")
    w = sub.add_parser('watch', help="Continuously monitor system health at specified intervals")
    w.add_argument('--interval', type=int, default = 5)
    e = sub.add_parser('export', help="Continuously log to CSV file at specified intervals")
    e.add_argument('--output', default='sysmon_report.csv')
    e.add_argument('--interval', type=int, default=3)

    args = parser.parse_args()
    if args.command == 'report':
        report()
    elif args.command == 'watch':
        watch(args.interval)
    elif args.command == 'export':
        export(args.output, args.interval)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()