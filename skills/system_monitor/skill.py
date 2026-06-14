"""
System Monitor Skill
=====================
Real-time system information (CPU, RAM, disk, battery, processes) using
`psutil` -- a free, standard, cross-platform Python library. No external
API needed.
"""

import psutil
import platform
import datetime

MANIFEST = {
    "name": "system_monitor",
    "description": "Report CPU, memory, disk, battery, and process stats (local, free).",
    "triggers": ["system status", "cpu usage", "memory usage", "ram usage",
                  "disk usage", "battery", "system info", "uptime", "running processes"],
}


def match(text: str) -> bool:
    return any(t in text for t in MANIFEST["triggers"])


def handle(text: str, kernel) -> str:
    if "process" in text:
        return _top_processes()
    if "battery" in text:
        return _battery()
    if "disk" in text:
        return _disk()
    if "uptime" in text:
        return _uptime()
    if "cpu" in text:
        return f"CPU usage: {psutil.cpu_percent(interval=1)}% across {psutil.cpu_count()} cores"
    if "memory" in text or "ram" in text:
        return _memory()
    return _full_status()


def _memory():
    mem = psutil.virtual_memory()
    return (f"RAM: {mem.percent}% used "
            f"({mem.used / 1e9:.2f} GB / {mem.total / 1e9:.2f} GB)")


def _disk():
    disk = psutil.disk_usage("/")
    return (f"Disk: {disk.percent}% used "
            f"({disk.used / 1e9:.2f} GB / {disk.total / 1e9:.2f} GB)")


def _battery():
    batt = psutil.sensors_battery()
    if batt is None:
        return "No battery detected (likely a desktop/server)."
    status = "charging" if batt.power_plugged else "discharging"
    return f"Battery: {batt.percent}% ({status})"


def _uptime():
    boot = datetime.datetime.fromtimestamp(psutil.boot_time())
    delta = datetime.datetime.now() - boot
    hours, rem = divmod(int(delta.total_seconds()), 3600)
    minutes = rem // 60
    return f"System uptime: {hours}h {minutes}m (booted at {boot.strftime('%Y-%m-%d %H:%M:%S')})"


def _top_processes(limit=5):
    procs = []
    for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
        try:
            procs.append(p.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    procs.sort(key=lambda x: x.get("cpu_percent") or 0, reverse=True)
    lines = [f"  PID {p['pid']:>6}  {p['name'][:25]:<25} CPU:{p['cpu_percent'] or 0:.1f}%"
             for p in procs[:limit]]
    return "Top processes by CPU:\n" + "\n".join(lines)


def _full_status():
    return (
        f"System: {platform.system()} {platform.release()} ({platform.machine()})\n"
        f"{_memory()}\n"
        f"CPU usage: {psutil.cpu_percent(interval=0.5)}% ({psutil.cpu_count()} cores)\n"
        f"{_disk()}\n"
        f"{_battery()}\n"
        f"{_uptime()}"
    )
