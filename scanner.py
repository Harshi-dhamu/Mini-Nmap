#   Mini-Nmap Port Scanner
#   Built while learning cybersecurity on TryHackMe
#   Author : HArshikhaa Dass
#   GitHub : github.com/Harshi-dhamu
#   Started : March 2026

import socket
import argparse
import threading
import sys
import os
from datetime import datetime
from queue import Queue

#Try to import colorama (colored terminal output)
try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    COLOR = True
except ImportError:
    COLOR = False

#  COLOUR HELPERS  (fall back to plain text if no colorama)

def green(text):
    return Fore.GREEN + text + Style.RESET_ALL if COLOR else text

def red(text):
    return Fore.RED + text + Style.RESET_ALL if COLOR else text

def yellow(text):
    return Fore.YELLOW + text + Style.RESET_ALL if COLOR else text

def cyan(text):
    return Fore.CYAN + text + Style.RESET_ALL if COLOR else text

def bold(text):
    return Style.BRIGHT + text + Style.RESET_ALL if COLOR else text


#  BANNER

def print_banner():
    banner = r"""
  __  __ _       _   _   _
 |  \/  (_)_ __ (_) | \ | |_ __ ___   __ _ _ __
 | |\/| | | '_ \| | |  \| | '_ ` _ \ / _` | '_ \
 | |  | | | | | | | | |\  | | | | | | (_| | |_) |
 |_|  |_|_|_| |_|_| |_| \_|_| |_| |_|\__,_| .__/
                                             |_|
    """
    print(cyan(banner))
    print(cyan("  A Simple Port Scanner built in Python"))
    print(cyan("  For educational & CTF use only\n"))

#  STEP 1 — Resolve domain name → IP

def resolve_target(target):
    """Convert domain name to IP address."""
    try:
        ip = socket.gethostbyname(target)
        return ip
    except socket.gaierror:
        print(red(f"[ERROR] Cannot resolve '{target}'. Check the hostname."))
        sys.exit(1)


#  STEP 2 — Get service name for a port  (e.g. 80 → HTTP)

def get_service(port):
    """Return the service name running on a port."""
    try:
        return socket.getservbyport(port).upper()
    except OSError:
        return "UNKNOWN"


#  STEP 3 — Banner grabbing (detect software on the port)

def grab_banner(ip, port, timeout=1):
    """
    Try to connect and grab a banner from the service.
    Returns a string like 'SSH-2.0-OpenSSH_8.9' or empty string.
    """
    try:
        s = socket.socket()
        s.settimeout(timeout)
        s.connect((ip, port))
        # Send a generic HTTP request so web servers respond
        s.send(b"HEAD / HTTP/1.0\r\n\r\n")
        banner = s.recv(1024).decode(errors="ignore").strip()
        s.close()
        # Return only the first line of the banner
        return banner.split("\n")[0][:60]
    except Exception:
        return ""


#  STEP 4 — Scan a single port

def scan_port(ip, port, results, lock, banner_grab=False):
    """
    Try to connect to ip:port.
    If open → store result in the shared `results` list.
    Thread-safe via lock.
    """
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1)
        # took me a while to figure out why connect_ex returns 0 for open ports lol
        conn = s.connect_ex((ip, port))   # 0 = open, non-zero = closed
        s.close()

        if conn == 0:                     # Port is OPEN
            service = get_service(port)
            banner  = grab_banner(ip, port) if banner_grab else ""
            with lock:
                results.append((port, service, banner))
    except Exception:
        pass


#  STEP 5 — Threaded scanner (scans many ports in parallel)

def threaded_scan(ip, start_port, end_port, threads=100, banner_grab=False):
    """
    Scan ports from start_port to end_port using multiple threads.
    Returns a sorted list of (port, service, banner) tuples.
    """
    results = []
    lock    = threading.Lock()
    queue   = Queue()

    # Fill the queue with every port number we want to scan
    for port in range(start_port, end_port + 1):
        queue.put(port)

    total   = end_port - start_port + 1
    scanned = [0]                         # mutable so worker can update it

    def worker():
        while not queue.empty():
            try:
                port = queue.get_nowait()
            except Exception:
                break
            scan_port(ip, port, results, lock, banner_grab)
            with lock:
                scanned[0] += 1
                # ── Progress bar ───────────────────────────
                pct  = int(scanned[0] / total * 40)
                bar  = "#" * pct + "-" * (40 - pct)
                perc = int(scanned[0] / total * 100)
                # this progress bar was the hardest part ngl
                print(f"\r  [{bar}] {perc}%  ", end="", flush=True)
            queue.task_done()

    # Spawn worker threads
    thread_list = []
    for _ in range(min(threads, total)):
        t = threading.Thread(target=worker, daemon=True)
        t.start()
        thread_list.append(t)

    for t in thread_list:
        t.join()

    print()  # newline after progress bar
    return sorted(results)                # sort by port number


#  STEP 6 — Save results to a text file

def save_results(filename, target, ip, start_port, end_port,
                 open_ports, elapsed):
    """Write scan results to a .txt file."""
    with open(filename, "w") as f:
        f.write("=" * 55 + "\n")
        f.write("  Mini-Nmap Scan Results\n")
        f.write("=" * 55 + "\n")
        f.write(f"  Target     : {target}\n")
        f.write(f"  IP Address : {ip}\n")
        f.write(f"  Port Range : {start_port} – {end_port}\n")
        f.write(f"  Scan Date  : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"  Scan Time  : {elapsed:.2f} seconds\n")
        f.write("=" * 55 + "\n\n")

        if open_ports:
            f.write(f"  Open Ports ({len(open_ports)} found):\n\n")
            for port, service, banner in open_ports:
                line = f"  {port:<6}  →  {service:<12}"
                if banner:
                    line += f"  [{banner}]"
                f.write(line + "\n")
        else:
            f.write("  No open ports found.\n")

        f.write("\n" + "=" * 55 + "\n")
    print(green(f"\n  [✔] Results saved to '{filename}'"))


#  STEP 7 — Print results to terminal

def print_results(target, ip, start_port, end_port, open_ports, elapsed):
    print()
    print(bold("=" * 55))
    print(bold("  SCAN RESULTS"))
    print(bold("=" * 55))
    print(f"  Target     : {cyan(target)}")
    print(f"  IP Address : {cyan(ip)}")
    print(f"  Port Range : {start_port} – {end_port}")
    print(f"  Scan Time  : {elapsed:.2f} seconds")
    print(bold("=" * 55))

    if open_ports:
        print(f"\n  {green(f'[✔] {len(open_ports)} Open Port(s) Found:')}\n")
        print(f"  {'PORT':<7}  {'SERVICE':<14}  BANNER")
        print("  " + "-" * 50)
        for port, service, banner in open_ports:
            line = f"  {green(str(port)):<20}  {yellow(service):<22}"
            if banner:
                line += f"  {banner}"
            print(line)
    else:
        print(red("\n  [✘] No open ports found in this range."))

    print(bold("\n" + "=" * 55))


#  STEP 8 — Argument parser  (command-line interface)

def parse_args():
    parser = argparse.ArgumentParser(
        description="Mini-Nmap — Simple Python Port Scanner",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
Examples:
  python3 scanner.py -t scanme.nmap.org
  python3 scanner.py -t 192.168.1.1 -s 1 -e 1000
  python3 scanner.py -t example.com -s 1 -e 65535 --threads 200
  python3 scanner.py -t 10.0.0.1 -s 20 -e 100 --banner --output results.txt
        """
    )
    parser.add_argument("-t", "--target",
                        required=True,
                        help="Target IP or domain  (e.g. scanme.nmap.org)")
    parser.add_argument("-s", "--start",
                        type=int, default=1,
                        help="Start port  (default: 1)")
    parser.add_argument("-e", "--end",
                        type=int, default=1024,
                        help="End port    (default: 1024)")
    parser.add_argument("--threads",
                        type=int, default=100,
                        help="Number of threads (default: 100)")
    parser.add_argument("--banner",
                        action="store_true",
                        help="Enable banner grabbing")
    parser.add_argument("--output",
                        type=str, default="",
                        help="Save results to this file  (e.g. results.txt)")
    return parser.parse_args()


#  MAIN

def main():
    print_banner()
    args = parse_args()

    target     = args.target.strip()
    start_port = max(1, args.start)
    end_port   = min(65535, args.end)

    if start_port > end_port:
        print(red("[ERROR] Start port must be less than or equal to end port."))
        sys.exit(1)

    # ── Resolve the target ──────────────────────────────────
    ip = resolve_target(target)

    print(f"  {bold('Target')}     : {cyan(target)}")
    print(f"  {bold('IP Address')} : {cyan(ip)}")
    print(f"  {bold('Port Range')} : {start_port} – {end_port}")
    print(f"  {bold('Threads')}    : {args.threads}")
    print(f"  {bold('Banner Grab')}: {'Yes' if args.banner else 'No'}")
    print(f"\n  Started at {datetime.now().strftime('%H:%M:%S')}")
    print(yellow("\n  Scanning ports... please wait\n"))

    # ── Start scan ──────────────────────────────────────────
    start_time = datetime.now()

    open_ports = threaded_scan(
        ip, start_port, end_port,
        threads=args.threads,
        banner_grab=args.banner
    )

    elapsed = (datetime.now() - start_time).total_seconds()

    # ── Show results ────────────────────────────────────────
    print_results(target, ip, start_port, end_port, open_ports, elapsed)

    # ── Save to file if requested ───────────────────────────
    if args.output:
        save_results(args.output, target, ip,
                     start_port, end_port, open_ports, elapsed)


if __name__ == "__main__":
    main()