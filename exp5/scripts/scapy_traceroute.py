#!/usr/bin/env python3
"""
scapy_traceroute.py - Scapy-based Network Path Discovery (Traceroute)
Laboratory: Computer Network Security (CS23I1022 - Arpit Kumar Singh)
IIITDM Kancheepuram - Department of Computer Science and Engineering

Usage:
    python3 scapy_traceroute.py -t <target_ip> [--max-hops <int>] [--protocol <icmp|tcp>] [--dport <port>]

Description:
    Performs layer-3 path discovery using Scapy by manipulating the IP Time-To-Live (TTL) field.
    Intermediate hops decrement TTL and emit ICMP Type 11 (Time Exceeded in Transit).
    When the target responds directly (ICMP Echo Reply or TCP SYN-ACK/RST), trace finishes.
"""

import sys
import time
import argparse
from scapy.all import IP, ICMP, TCP, sr1, conf

def traceroute(target_ip, max_hops=20, timeout=1.5, protocol="icmp", dport=80):
    print("=" * 65)
    print(f"Scapy Traceroute | IIITDM Kancheepuram CNS Lab")
    print(f"Student: Arpit Kumar Singh (CS23I1022)")
    print(f"Target      : {target_ip}")
    print(f"Max Hops    : {max_hops}")
    print(f"Protocol    : {protocol.upper()}" + (f" (Port {dport})" if protocol == "tcp" else ""))
    print("=" * 65)
    print(f"{'HOP':<5} {'IP ADDRESS':<22} {'RTT (ms)':<12} {'DETAILS':<25}")
    print("-" * 65)
    
    conf.verb = 0
    
    for ttl in range(1, max_hops + 1):
        # Build probe packet based on chosen protocol
        if protocol.lower() == "tcp":
            pkt = IP(dst=target_ip, ttl=ttl)/TCP(dport=dport, flags="S", seq=1000 + ttl)
        else:
            pkt = IP(dst=target_ip, ttl=ttl)/ICMP(id=0x1022, seq=ttl)
            
        t_start = time.time()
        resp = sr1(pkt, timeout=timeout, verbose=0)
        t_end = time.time()
        
        rtt_ms = (t_end - t_start) * 1000.0
        
        if resp is None:
            print(f"{ttl:<5} {'* * *':<22} {'*':<12} {'Request timed out'}")
            continue
            
        src_ip = resp.src
        
        # Check response layer
        if resp.haslayer(ICMP):
            icmp_layer = resp.getlayer(ICMP)
            # Type 11 = Time Exceeded (Intermediate Router)
            if icmp_layer.type == 11:
                print(f"{ttl:<5} {src_ip:<22} {rtt_ms:>7.2f} ms     ICMP Time-To-Live Exceeded")
            # Type 0 = Echo Reply (Destination Reached via ICMP)
            elif icmp_layer.type == 0:
                print(f"{ttl:<5} \033[92m{src_ip:<22}\033[0m {rtt_ms:>7.2f} ms     ICMP Echo Reply [Target Reached]")
                break
            # Type 3 = Destination Unreachable
            elif icmp_layer.type == 3:
                print(f"{ttl:<5} {src_ip:<22} {rtt_ms:>7.2f} ms     ICMP Dest Unreachable (Code {icmp_layer.code})")
                break
            else:
                print(f"{ttl:<5} {src_ip:<22} {rtt_ms:>7.2f} ms     ICMP (Type {icmp_layer.type})")
        elif resp.haslayer(TCP):
            tcp_layer = resp.getlayer(TCP)
            if tcp_layer.flags == 0x12 or tcp_layer.flags == 'SA':
                print(f"{ttl:<5} \033[92m{src_ip:<22}\033[0m {rtt_ms:>7.2f} ms     TCP SYN-ACK [Target Reached]")
                break
            elif tcp_layer.flags & 0x04:
                print(f"{ttl:<5} \033[92m{src_ip:<22}\033[0m {rtt_ms:>7.2f} ms     TCP RST [Target Reached]")
                break
            else:
                print(f"{ttl:<5} {src_ip:<22} {rtt_ms:>7.2f} ms     TCP (Flags: {tcp_layer.flags})")
        else:
            print(f"{ttl:<5} {src_ip:<22} {rtt_ms:>7.2f} ms     Response received")
            
        if src_ip == target_ip:
            print(f"[+] Reached destination host {target_ip} at hop {ttl}.")
            break
            
    print("=" * 65)

def main():
    parser = argparse.ArgumentParser(
        description="Scapy Traceroute Tool - Exp 5 (CS23I1022 - Arpit Kumar Singh)"
    )
    parser.add_argument("-t", "--target", required=True, help="Target host IP (e.g., 192.168.56.20)")
    parser.add_argument("--max-hops", type=int, default=20, help="Maximum number of hops (default: 20)")
    parser.add_argument("--timeout", type=float, default=1.5, help="Probe timeout in seconds (default: 1.5)")
    parser.add_argument("--protocol", choices=["icmp", "tcp"], default="icmp", help="Probe protocol: icmp or tcp")
    parser.add_argument("--dport", type=int, default=80, help="Target port for TCP probes (default: 80)")
    
    args = parser.parse_args()
    traceroute(args.target, max_hops=args.max_hops, timeout=args.timeout, protocol=args.protocol, dport=args.dport)

if __name__ == "__main__":
    main()
