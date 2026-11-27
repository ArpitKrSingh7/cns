#!/usr/bin/env python3
"""
packet_crafting_demo.py - Scapy Packet Crafting & Manipulation Demonstration
Laboratory: Computer Network Security (CS23I1022 - Arpit Kumar Singh)
IIITDM Kancheepuram - Department of Computer Science and Engineering

Tasks Demonstrated:
  - C1: Interactive/Programmatic Packet Creation (IP, TCP, UDP, ICMP)
  - C3: Advanced Packet Manipulation (Fragmentation, Custom Payloads, TTL/Window Tuning, Spoofing)
"""

import sys
import argparse
from scapy.all import IP, TCP, UDP, ICMP, Raw, fragment, ls, conf, wrpcap

def demo_basic_packets(target_ip):
    """Demonstrates creation and inspection of fundamental L3/L4 protocol layers."""
    print("\n" + "=" * 65)
    print("[*] Task C1: Basic Packet Creation & Field Modification")
    print("=" * 65)
    
    # 1. Custom ICMP Echo Request
    icmp_pkt = IP(dst=target_ip, ttl=64)/ICMP(type=8, code=0, id=0x1022, seq=1)/Raw(load="CNS_LAB_PING_CS23I1022")
    print("\n[+] Created ICMP Echo Request Packet:")
    icmp_pkt.show()
    
    # 2. Custom TCP SYN Packet with customized Window Size & Options
    tcp_syn = IP(dst=target_ip, ttl=128, id=54321)/TCP(sport=49152, dport=80, flags="S", seq=1000000, window=8192)
    print("\n[+] Created TCP SYN Packet with Custom Window (8192) and ID (54321):")
    tcp_syn.show()

    # 3. Custom UDP Datagram with Application Payload
    udp_pkt = IP(dst=target_ip, ttl=32)/UDP(sport=53000, dport=5202)/Raw(load=b"EXEMPLARY_UDP_PAYLOAD_DATA_BURST")
    print("\n[+] Created UDP Datagram with Custom Payload:")
    udp_pkt.show()
    
    return [icmp_pkt, tcp_syn, udp_pkt]

def demo_fragmentation(target_ip):
    """Demonstrates IP fragmentation for payloads exceeding MTU limits."""
    print("\n" + "=" * 65)
    print("[*] Task C3.1: IP Packet Fragmentation Demonstration")
    print("=" * 65)
    
    # Create large payload (3000 bytes > typical 1500 byte MTU)
    payload_data = b"X" * 2800
    large_packet = IP(dst=target_ip, id=4242)/UDP(sport=12345, dport=9999)/Raw(load=payload_data)
    
    print(f"[+] Original unfragmented packet size: {len(large_packet)} bytes")
    
    # Fragment packet using Scapy's fragment() function (fragment size 1000 bytes)
    frags = fragment(large_packet, fragsize=1000)
    print(f"[+] Successfully split into {len(frags)} IP fragments:")
    
    for i, frag in enumerate(frags):
        mf_flag = bool(frag.flags & 1)  # MF (More Fragments) bit
        offset = frag.frag * 8          # Offset in bytes (frag field is units of 8 bytes)
        print(f"    - Fragment {i+1}: Length={len(frag)} bytes | MF={mf_flag} | Offset={offset} bytes | ID={frag.id}")
        
    return frags

def demo_advanced_flags_and_spoofing(target_ip, spoof_ip="192.168.56.99"):
    """Demonstrates abnormal flag combinations (XMAS, NULL) and source IP spoofing within lab subnet."""
    print("\n" + "=" * 65)
    print("[*] Task C3.2: Flag Manipulation & Safe Source IP Spoofing")
    print("=" * 65)
    
    # Abnormal TCP flag combinations
    xmas_pkt = IP(dst=target_ip)/TCP(dport=80, flags="FPU", seq=777)  # FIN, PSH, URG
    null_pkt = IP(dst=target_ip)/TCP(dport=80, flags="", seq=888)     # No flags set (NULL)
    
    print("[+] XMAS Packet Flags:", xmas_pkt[TCP].flags)
    print("[+] NULL Packet Flags:", null_pkt[TCP].flags if null_pkt[TCP].flags else "0 (NULL)")
    
    # Safe IP Spoofing within isolated lab subnet (192.168.56.0/24)
    spoofed_pkt = IP(src=spoof_ip, dst=target_ip)/TCP(dport=80, flags="S", seq=99999)
    print(f"[+] Crafted Spoofed Packet: Source={spoofed_pkt[IP].src} -> Dest={spoofed_pkt[IP].dst}")
    
    return [xmas_pkt, null_pkt, spoofed_pkt]

def main():
    parser = argparse.ArgumentParser(
        description="Scapy Packet Crafting Demo - Exp 5 (CS23I1022 - Arpit Kumar Singh)"
    )
    parser.add_argument("-t", "--target", default="192.168.56.20", help="Target IP address (default: 192.168.56.20)")
    parser.add_argument("-s", "--spoof", default="192.168.56.99", help="Spoofed Source IP (default: 192.168.56.99)")
    parser.add_argument("-o", "--output-pcap", default="scapy_crafted_demo.pcap", help="Output PCAP file name")
    
    args = parser.parse_args()
    conf.verb = 0
    
    print(f"Starting Packet Crafting Demo for target: {args.target}")
    
    pkts1 = demo_basic_packets(args.target)
    pkts2 = demo_fragmentation(args.target)
    pkts3 = demo_advanced_flags_and_spoofing(args.target, spoof_ip=args.spoof)
    
    all_packets = pkts1 + pkts2 + pkts3
    wrpcap(args.output_pcap, all_packets)
    print(f"\n[+] Successfully exported {len(all_packets)} crafted packets to {args.output_pcap}")

if __name__ == "__main__":
    main()
