import socket
import subprocess
import platform
import re
import psutil
from typing import List, Dict, Any, Optional

def get_local_ip() -> str:
    """
    Detects the primary local IP address of the host machine.
    Works dynamically across Fedora Linux and Windows without hardcoded values.
    """
    # Method 1: UDP routing table resolution
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        # 10.255.255.255 doesn't need to be reachable; the OS selects interface
        s.connect(("10.255.255.255", 1))
        ip = s.getsockname()[0]
        s.close()
        if ip and not ip.startswith("127."):
            return ip
    except Exception:
        pass

    # Method 2: Inspect interfaces via psutil
    try:
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        # Prefer active Wi-Fi or Hotspot interfaces
        preferred_names = ["wl", "wlan", "wifi", "hotspot", "ap", "eth", "en"]
        candidates = []
        for iface_name, iface_addrs in addrs.items():
            is_up = stats.get(iface_name, None) and stats[iface_name].isup
            for addr in iface_addrs:
                if addr.family == socket.AF_INET and not addr.address.startswith("127."):
                    candidates.append((iface_name, addr.address, is_up))

        # Check preferred interface names that are UP
        for pref in preferred_names:
            for iface_name, ip_val, is_up in candidates:
                if is_up and pref in iface_name.lower():
                    return ip_val

        # Fallback to any UP interface
        for iface_name, ip_val, is_up in candidates:
            if is_up:
                return ip_val

        # Fallback to first non-loopback
        if candidates:
            return candidates[0][1]
    except Exception:
        pass

    # Method 3: Standard gethostbyname
    try:
        hostname = socket.gethostname()
        ip = socket.gethostbyname(hostname)
        if ip and not ip.startswith("127."):
            return ip
    except Exception:
        pass

    return "127.0.0.1"

def get_network_interfaces() -> List[Dict[str, Any]]:
    """Returns details of all detected network interfaces."""
    interfaces = []
    try:
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        io_counters = psutil.net_io_counters(pernic=True)

        for name, addr_list in addrs.items():
            stat = stats.get(name)
            io = io_counters.get(name)
            ipv4 = None
            netmask = None
            mac = None

            for addr in addr_list:
                if addr.family == socket.AF_INET:
                    ipv4 = addr.address
                    netmask = addr.netmask
                elif hasattr(psutil, "AF_LINK") and addr.family == psutil.AF_LINK:
                    mac = addr.address

            interfaces.append({
                "name": name,
                "is_up": stat.isup if stat else False,
                "speed_mbps": stat.speed if stat else 0,
                "ipv4": ipv4,
                "netmask": netmask,
                "mac": mac,
                "bytes_sent": io.bytes_sent if io else 0,
                "bytes_recv": io.bytes_recv if io else 0
            })
    except Exception as e:
        interfaces.append({"error": str(e)})
    return interfaces

def get_active_interface(local_ip: str) -> Optional[str]:
    """Finds interface name that owns the active local IP."""
    try:
        addrs = psutil.net_if_addrs()
        for name, addr_list in addrs.items():
            for addr in addr_list:
                if addr.family == socket.AF_INET and addr.address == local_ip:
                    return name
    except Exception:
        pass
    return None

def scan_network_devices() -> List[Dict[str, Any]]:
    """
    Supplementary local network discovery using ARP / neighbor cache.
    Note: These are OS-level physical network entries, NOT authenticated CloudArena clients.
    """
    devices = []
    current_os = platform.system().lower()

    if "linux" in current_os:
        # Use ip neigh show on Fedora/Linux
        try:
            res = subprocess.run(["ip", "neigh", "show"], capture_output=True, text=True, timeout=2.0)
            for line in res.stdout.strip().splitlines():
                parts = line.split()
                if len(parts) >= 4:
                    ip = parts[0]
                    # Format: 192.168.1.5 dev wlan0 lladdr 00:11:22:33:44:55 REACHABLE
                    mac = "unknown"
                    state = parts[-1]
                    dev = "unknown"
                    if "dev" in parts:
                        dev = parts[parts.index("dev") + 1]
                    if "lladdr" in parts:
                        mac = parts[parts.index("lladdr") + 1]
                    
                    # Filter out multicast/broadcast or incomplete
                    if not ip.startswith("224.") and not ip.startswith("239.") and state != "FAILED":
                        devices.append({
                            "ip": ip,
                            "mac": mac,
                            "interface": dev,
                            "state": state,
                            "type": "Network Neighbor (ARP)"
                        })
        except Exception:
            pass

    # Windows fallback or secondary
    if not devices:
        try:
            res = subprocess.run(["arp", "-a"], capture_output=True, text=True, timeout=2.0)
            # Lines like: 192.168.1.100      00-11-22-33-44-55     dynamic
            for line in res.stdout.strip().splitlines():
                line = line.strip()
                match = re.search(r"(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F-]+)\s+(\w+)", line)
                if match:
                    ip, mac, arp_type = match.groups()
                    if not ip.startswith("224.") and not ip.startswith("239.") and not ip.endswith(".255"):
                        devices.append({
                            "ip": ip,
                            "mac": mac.replace("-", ":").lower(),
                            "interface": "arp-table",
                            "state": arp_type,
                            "type": "Network Neighbor (ARP)"
                        })
        except Exception:
            pass

    return devices

def get_system_resources() -> Dict[str, Any]:
    """Returns real-time CPU, RAM, and disk resource metrics."""
    cpu_percent = psutil.cpu_percent(interval=None)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage(".")

    return {
        "cpu_percent": cpu_percent,
        "ram": {
            "total_mb": round(mem.total / (1024 * 1024), 1),
            "available_mb": round(mem.available / (1024 * 1024), 1),
            "used_mb": round(mem.used / (1024 * 1024), 1),
            "percent": mem.percent
        },
        "disk": {
            "total_gb": round(disk.total / (1024**3), 2),
            "free_gb": round(disk.free / (1024**3), 2),
            "percent": disk.percent
        }
    }
