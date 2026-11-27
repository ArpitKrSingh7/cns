#!/usr/bin/env python3
"""
syn_scanner.py - Scapy-based TCP SYN Port Scanner
Laboratory: Computer Network Security (CS23I1022 - Arpit Kumar Singh)
IIITDM Kancheepuram - Department of Computer Science and Engineering

Usage:
    python3 syn_scanner.py -t <target_ip> -p <start_port>-<end_port> [--timeout <seconds>]

Description:
    Performs a TCP SYN (half-open) scan across a range of ports against a target.
    Analyzes TCP flags:
      - SYN-ACK (0x12): Port OPEN (sends RST to close connection gracefully)
      - RST-ACK (0x14): Port CLOSED
      - No response:    Port FILTERED
"""

import sys
import time
import argparse
from scapy.all import IP, TCP, sr1, conf

def parse_port_range(port_arg):
    """Parse port range strings like '20-100' or single ports like '80'."""
    try:
        if '-' in port_arg:
            start_str, end_str = port_arg.split('-')
            start_port = int(start_str.strip())
            end_port = int(end_str.strip())
            if start_port < 1 or end_port > 65535 or start_port > end_port:
                raise ValueError
            return list(range(start_port, end_port + 1))
        elif ',' in port_arg:
            ports = [int(p.strip()) for p in port_arg.split(',') if p.strip()]
            return [p for p in ports if 1 <= p <= 65535]
        else:
            port = int(port_arg.strip())
            if 1 <= port <= 65535:
                return [port]
            raise ValueError
    except Exception:
        print(f"[-] Invalid port specification: '{port_arg}'. Use format like '20-100', '80,443', or '80'")
        sys.exit(1)

def scan_syn_port(target_ip, port, timeout=1.0):
    """
    Sends a TCP SYN packet to target_ip:port and evaluates the response.
    Returns: ('OPEN' | 'CLOSED' | 'FILTERED', details)
    """
    src_port = 50000 + (port % 10000)
    syn_pkt = IP(dst=target_ip)/TCP(sport=src_port, dport=port, flags="S", seq=1000)
    
    resp = sr1(syn_pkt, timeout=timeout, verbose=0)
    
    if resp is None:
        return 'FILTERED', 'No response (Dropped / Firewall filtered)'
    
    if resp.haslayer(TCP):
        tcp_flags = resp.getlayer(TCP).flags
        # 0x12 = SYN + ACK (Open)
        if tcp_flags == 0x12 or tcp_flags == 'SA':
            # Send RST to tear down half-open connection cleanly (defensive etiquette)
            rst_pkt = IP(dst=target_ip)/TCP(sport=src_port, dport=port, flags="R", seq=resp.ack)
            sr1(rst_pkt, timeout=0.1, verbose=0)
            return 'OPEN', f"SYN-ACK received (flags=0x{int(tcp_flags):02X})"
        # 0x14 = RST + ACK or RST (Closed)
        elif tcp_flags & 0x04:  # RST flag set
            return 'CLOSED', f"RST received (flags=0x{int(tcp_flags):02X})"
        else:
            return 'UNKNOWN', f"Unexpected flags: 0x{int(tcp_flags):02X}"
            
    return 'FILTERED', 'Non-TCP response received'

def main():
    parser = argparse.ArgumentParser(
        description="Scapy TCP SYN Port Scanner - Exp 5 (CS23I1022 - Arpit Kumar Singh)"
    )
    parser.add_argument("-t", "--target", required=True, help="Target IP address (e.g., 192.168.56.20)")
    parser.add_argument("-p", "--ports", required=True, help="Port or port range (e.g., 20-100 or 22,80,443,5201)")
    parser.add_argument("--timeout", type=float, default=1.0, help="Packet timeout in seconds (default: 1.0)")
    
    args = parser.parse_args()
    
    target_ip = args.target
    ports = parse_port_range(args.ports)
    
    conf.verb = 0  # Suppress Scapy verbose output
    
    print("=" * 65)
    print(f"Scapy TCP SYN Port Scanner | IIITDM Kancheepuram CNS Lab")
    print(f"Student: Arpit Kumar Singh (CS23I1022)")
    print(f"Target IP   : {target_ip}")
    print(f"Port Count  : {len(ports)} ports ({ports[0]} to {ports[-1]})")
    print(f"Timeout     : {args.timeout}s per probe")
    print("=" * 65)
    
    start_time = time.time()
    open_ports = []
    closed_ports = []
    filtered_ports = []
    
    print(f"{'PORT':<10} {'STATE':<12} {'SERVICE / DETAILS':<35}")
    print("-" * 65)
    
    # Common service dictionary for readable output
    services = {
        21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
        80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS",
        3306: "MySQL", 5201: "iperf3 (TCP)", 5202: "iperf3 (UDP)",
        8080: "HTTP-Proxy", 8443: "HTTPS-Alt"
    }
    
    for port in ports:
        status, details = scan_syn_port(target_ip, port, timeout=args.timeout)
        svc_name = services.get(port, "unknown")
        
        if status == 'OPEN':
            open_ports.append(port)
            print(f"{port:<10} \033[92m{status:<12}\033[0m {svc_name:<15} ({details})")
        elif status == 'CLOSED':
            closed_ports.append(port)
            # Only print closed ports if scanning a small list to prevent clutter
            if len(ports) <= 20:
                print(f"{port:<10} \033[91m{status:<12}\033[0m {svc_name:<15} ({details})")
        else:
            filtered_ports.append(port)
            if len(ports) <= 20:
                print(f"{port:<10} \033[93m{status:<12}\033[0m {svc_name:<15} ({details})")
                
    elapsed = time.time() - start_time
    
    print("-" * 65)
    print(f"Scan Complete in {elapsed:.2f} seconds.")
    print(f"Summary: {len(open_ports)} OPEN, {len(closed_ports)} CLOSED, {len(filtered_ports)} FILTERED.")
    if open_ports:
        print(f"[+] Open Ports Identified: {', '.join(str(p) for p in open_ports)}")
    else:
        print("[-] No open ports discovered.")
    print("=" * 65)

if __name__ == "__main__":
    main()
