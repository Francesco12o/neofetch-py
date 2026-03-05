#!/usr/bin/env python3
import os, sys, platform, subprocess, shutil, argparse, getpass, socket, time
from pathlib import Path

try:
    import distro
except ImportError:
    distro = None
try:
    from colorama import init as color_init, Fore, Style
except ImportError:
    print("Missing colorama. Run: pip install colorama"); sys.exit(1)
try:
    from termcolor import colored
except ImportError:
    print("Missing termcolor. Run: pip install termcolor"); sys.exit(1)
try:
    import pyfiglet
except ImportError:
    print("Missing pyfiglet. Run: pip install pyfiglet"); sys.exit(1)
try:
    import ascii_magic
except ImportError:
    print("Missing ascii_magic. Run: pip install ascii_magic"); sys.exit(1)

color_init()
VERSION = "3.1.0"
LOGOS_DIR = Path("logos")
GENERIC_LINUX_LOGO = LOGOS_DIR / "linux.png"

DISTRO_LOGOS = {
    "debian": LOGOS_DIR / "debian.png",
    "ubuntu": LOGOS_DIR / "ubuntu.png",
    "arch": LOGOS_DIR / "arch.png",
    "fedora": LOGOS_DIR / "fedora.png",
    "manjaro": LOGOS_DIR / "manjaro.png",
    "gentoo": LOGOS_DIR / "gentoo.png"
}

# --------------------------------------------------
def clear_screen(): os.system("cls" if os.name=="nt" else "clear")

def run_cmd(cmd):
    try: return subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode().strip()
    except: return "N/A"

def format_bytes(b):
    for unit in ['B','KB','MB','GB','TB']:
        if b<1024: return f"{b:.2f}{unit}"; b/=1024
    return f"{b:.2f}PB"

def get_user(): 
    try: return getpass.getuser()
    except: return "N/A"

def get_host(): 
    try: return socket.gethostname()
    except: return "N/A"

def get_os():
    if distro:
        try: return distro.name(pretty=True)
        except: pass
    return f"{platform.system()} {platform.release()}"

def get_kernel(): return platform.version()

def get_uptime():
    if platform.system()=="Linux":
        try:
            with open("/proc/uptime","r") as f:
                uptime_seconds=float(f.readline().split()[0])
            mins, sec=divmod(uptime_seconds,60)
            hrs, mins=divmod(mins,60)
            days, hrs=divmod(hrs,24)
            return f"{int(days)}d {int(hrs)}h {int(mins)}m"
        except: return "N/A"
    elif platform.system()=="Windows":
        out=run_cmd("net stats workstation")
        for l in out.splitlines():
            if "Statistics since" in l: return l.split("since")[-1].strip()
        return "N/A"
    elif platform.system()=="Darwin": return run_cmd("uptime")
    return "N/A"

def get_shell():
    sh = os.environ.get("SHELL") or os.environ.get("COMSPEC")
    return sh if sh else "N/A"

def get_cpu():
    if platform.system()=="Linux": return run_cmd("lscpu | grep 'Model name' | awk -F: '{print $2}'").strip()
    elif platform.system()=="Windows":
        out=run_cmd("wmic cpu get name"); parts=out.splitlines(); return parts[1].strip() if len(parts)>1 else "N/A"
    elif platform.system()=="Darwin": return run_cmd("sysctl -n machdep.cpu.brand_string")
    return "N/A"

def get_ram():
    if platform.system()=="Linux":
        out=run_cmd("free -b | grep Mem"); parts=out.split()
        try: total=int(parts[1]); used=int(parts[2]); return f"{format_bytes(used)}/{format_bytes(total)}"
        except: return "N/A"
    elif platform.system()=="Windows":
        mem=run_cmd("wmic OS get TotalVisibleMemorySize,FreePhysicalMemory /Value"); total=free=0
        for l in mem.splitlines():
            if l.startswith("TotalVisibleMemorySize"): total=int(l.split("=")[1])*1024
            elif l.startswith("FreePhysicalMemory"): free=int(l.split("=")[1])*1024
        used=total-free; return f"{format_bytes(used)}/{format_bytes(total)}"
    elif platform.system()=="Darwin":
        out=run_cmd("sysctl hw.memsize"); parts=out.split()
        try: total=int(parts[-1]); return f"{format_bytes(total)}/{format_bytes(total)}"
        except: return "N/A"
    return "N/A"

def get_disk():
    total, used, free = shutil.disk_usage("/")
    return f"{format_bytes(used)}/{format_bytes(total)}"

def get_gpu():
    if platform.system()=="Linux": return run_cmd("lspci | grep VGA")
    elif platform.system()=="Windows":
        out=run_cmd("wmic path win32_videocontroller get name"); parts=out.splitlines(); return parts[1] if len(parts)>1 else "N/A"
    elif platform.system()=="Darwin": return run_cmd("system_profiler SPDisplaysDataType | grep 'Chipset Model'")
    return "N/A"

# --------------------------------------------------
def get_logo_file(distro_name):
    logo_path = DISTRO_LOGOS.get(distro_name.lower())
    if logo_path and logo_path.exists(): return logo_path
    if GENERIC_LINUX_LOGO.exists(): return GENERIC_LINUX_LOGO
    return None

def render_logo(path_file):
    if path_file:
        try:
            return ascii_magic.from_image(str(path_file),columns=30,char="#")
        except: return None
    return None

def print_classic(distro_name):
    logo_file = get_logo_file(distro_name)
    logo_ascii = render_logo(logo_file)
    if logo_ascii is None:
        try: logo_ascii = pyfiglet.figlet_format(distro_name,font="slant")
        except: logo_ascii=distro_name
    info=[colored(f"User: {get_user()}","yellow"),
          colored(f"Host: {get_host()}","cyan"),
          colored(f"OS: {get_os()}","green"),
          colored(f"Kernel: {get_kernel()}","magenta"),
          colored(f"Uptime: {get_uptime()}","yellow"),
          colored(f"Shell: {get_shell()}","cyan"),
          colored(f"CPU: {get_cpu()}","green"),
          colored(f"GPU: {get_gpu()}","magenta"),
          colored(f"RAM: {get_ram()}","yellow"),
          colored(f"Disk: {get_disk()}","cyan")]
    lines_logo = logo_ascii.splitlines() if isinstance(logo_ascii,str) else []
    max_len = max(len(lines_logo),len(info))
    for i in range(max_len):
        left = lines_logo[i] if i<len(lines_logo) else ""
        right = info[i] if i<len(info) else ""
        print(f"{left:<35}  {right}")

def parse_args():
    parser=argparse.ArgumentParser(add_help=False)
    parser.add_argument("-v","--version",action="store_true")
    parser.add_argument("-h","--help",action="store_true")
    parser.add_argument("-d","--distro",type=str)
    return parser.parse_args()

def main():
    if not LOGOS_DIR.exists(): LOGOS_DIR.mkdir(parents=True)
    args=parse_args()
    if args.help:
        print("""Python Neofetch Clone
Usage:
    ./neofetch.py           Show system info
    ./neofetch.py -v        Version
    ./neofetch.py -h        Help
    ./neofetch.py -d NAME   Force distro"""); sys.exit()
    if args.version: print(f"NeofetchPy Version: {VERSION}"); sys.exit()
    if args.distro: name=args.distro
    else: name=distro.id() if distro else platform.system()
    clear_screen()
    print_classic(name)

if __name__=="__main__":
    main()
