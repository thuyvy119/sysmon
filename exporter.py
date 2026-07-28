from fastapi import FastAPI
from prometheus_client import Gauge, generate_latest, start_http_server
from starlette.responses import Response
import psutil
import time

app = FastAPI()

CPU_PERCENT = Gauge('cpu_usage_percent', 'CPU usage %')
MEMORY_PERCENT = Gauge('memory_usage_percent', 'Memory usage %')  
MEMORY_USED_GB = Gauge('memory_used_gb', 'Memory used in GB') 
DISK = Gauge('disk_usage_percent', 'Disk usage %')
NET_SENT_MB = Gauge('network_sent_mb', 'Network sent in MB')
NET_RECV_MB = Gauge('network_received_mb', 'Network received in MB')


@app.get("/metrics")
def collect():
    CPU_PERCENT.set(psutil.cpu_percent(interval=1))
    mem = psutil.virtual_memory()
    MEMORY_PERCENT.set(mem.percent)
    MEMORY_USED_GB.set(round(mem.used / 1e9, 2))
    DISK.set(psutil.disk_usage('/').percent)
    net = psutil.net_io_counters()
    NET_SENT_MB.set(round(net.bytes_sent / 1e6, 2))
    NET_RECV_MB.set(round(net.bytes_recv / 1e6, 2))

if __name__ == "__main__":
    port = 9091
    start_http_server(port)
    print(f"sysmon exporter running on http://localhost:{port}/metrics")
    while True:
        collect()
        time.sleep(3)