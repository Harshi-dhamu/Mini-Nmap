#  Mini-Nmap — Python Port Scanner

A beginner-friendly port scanner built in Python while learning cybersecurity.
Inspired by Nmap — built from scratch to understand how port scanning actually works.

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Windows%20%7C%20Mac-lightgrey)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

---

##  Why I Built This

I was learning network security and kept using Nmap without really understanding
what was happening behind it. So I decided to build my own version in Python from
scratch to actually understand how port scanning works at the code level.

Along the way I learned about TCP sockets, threading, banner grabbing, and how
services are detected on open ports. This is one of my first cybersecurity tools
and I plan to keep improving it.

---

##  Features

-  **Custom Port Range** — Scan any range from 1 to 65535
-  **Domain Support** — Works with both IPs and domain names like google.com
-  **Threaded Scanning** — Scans multiple ports at the same time (super fast)
-  **Service Detection** — Shows SSH, HTTP, FTP etc. on each open port
-  **Banner Grabbing** — Detects the software version running on open ports
-  **Risky Port Warnings** — Automatically flags commonly exploited ports
-  **Progress Bar** — Shows live progress while scanning
-  **Save to File** — Export full results to a .txt file
-  **Colored Output** — Clean and readable terminal output
-  **CLI Arguments** — Works like a real professional security tool

---

## Installation

**Step 1 — Clone this repository**
```bash
git clone https://github.com/Harshi-dhamu/Mini-Nmap.git
```

**Step 2 — Go into the folder**
```bash
cd mini-nmap
```

**Step 3 — Install requirements**
```bash
pip install -r requirements.txt
```

---

## How to Use

**Basic scan (ports 1 to 1024)**
```bash
python scanner.py -t scanme.nmap.org
```

**Scan a custom port range**
```bash
python scanner.py -t 192.168.1.1 -s 1 -e 500
```

**Faster scan using more threads**
```bash
python scanner.py -t scanme.nmap.org --threads 200
```

**With banner grabbing**
```bash
python scanner.py -t scanme.nmap.org --banner
```

**Save results to a file**
```bash
python scanner.py -t scanme.nmap.org --output results.txt
```

**Full scan with everything**
```bash
python scanner.py -t scanme.nmap.org -s 1 -e 1024 --threads 200 --banner --output results.txt
```

---

## Example Output

```
  Target     : scanme.nmap.org
  IP Address : 45.33.32.156
  Port Range : 1 to 1024
  Threads    : 100

  Scanning... [########################################] 100%

  ═══════════════════════════════════════
  SCAN RESULTS
  ═══════════════════════════════════════
  Target     : scanme.nmap.org
  Scan Time  : 4.31 seconds
  ═══════════════════════════════════════

  Open Ports Found: 3

  PORT     SERVICE        BANNER
  22       SSH            SSH-2.0-OpenSSH_6.6.1p1
  80       HTTP           HTTP/1.1 200 OK
  9929     UNKNOWN

  Summary:
  Total Scanned : 1024 ports
  Open          : 3
  Closed        : 1021

  SECURITY WARNINGS:
  Port 23  → Telnet sends data in plaintext, very insecure
  Port 445 → SMB is a common ransomware target
```

---

## Arguments

**`-t` or `--target`** (required)
The IP address or domain name you want to scan.
Example: `-t scanme.nmap.org` or `-t 192.168.1.1`

**`-s` or `--start`** (optional, default is 1)
The port number to start scanning from.
Example: `-s 20`

**`-e` or `--end`** (optional, default is 1024)
The port number to stop scanning at.
Example: `-e 500`

**`--threads`** (optional, default is 100)
How many ports to scan at the same time. Higher = faster.
Example: `--threads 200`

**`--banner`** (optional, off by default)
Try to detect the software running on each open port.
Example: `--banner`

**`--output`** (optional)
Save the results to a text file.
Example: `--output results.txt`

---

## What I Learned Building This

- How TCP connections work at the socket level
- Why threading matters — scanning 1000 ports 100x faster than one by one
- What banner grabbing is and how real security tools use it
- How to build a proper command line tool using argparse
- Why certain ports like 23 (Telnet) and 445 (SMB) are considered dangerous

---

## What I Plan to Add Next

- [ ] JSON output format
- [ ] Scan multiple targets from a list
- [ ] UDP port scanning
- [ ] Simple GUI using tkinter
- [ ] Vulnerability lookup for detected services

---

## Legal Disclaimer

This tool is for educational purposes only.
Only scan systems you own or have explicit written permission to scan.
Unauthorized port scanning may be illegal in your country.
The author takes no responsibility for any misuse of this tool.

Use scanme.nmap.org for safe and legal practice.
It is a server set up by the Nmap team specifically for people to scan and learn.

---

## Built With

- **Python 3** — main language
- **socket** — for making TCP connections
- **threading** — for scanning multiple ports at the same time
- **argparse** — for the command line interface
- **colorama** — for colored terminal output
- **queue** — for safely sharing work between threads

---

## About Me

Harshikhaa Dass 
CSE Student | Cybersecurity Learner

I am a CSE student interested in cybersecurity and ethical hacking.
Currently building tools hands-on to understand concepts deeply
rather than just reading about them.

GitHub: https://github.com/Harshi-dhamu
LinkedIn: https://linkedin.com/in/harshikhaa-dass09

---

## 📄 License

This project is under the MIT License — see the LICENSE file for details.
Free to use, modify, and share with credit.