#!/usr/bin/env python3
"""
mixed_traffic_tester.py - Controlled Traffic Generator & Signature Probe
Laboratory: Computer Network Security (CS23I1022 - Arpit Kumar Singh)
IIITDM Kancheepuram - Department of Computer Science and Engineering

Usage:
    python3 mixed_traffic_tester.py -t <target_ip> -p <target_port> [-c <count>] [-d <delay_sec>] [--pcap <filename>]

Description:
    Task C4: Custom Tool Development & Mixed Traffic Testing.
    Generates controlled probe bursts designed to be readily distinguishable from
    continuous background normal traffic (iperf3). Injects specific TCP sequence
    number markers and identifiable application payload signatures to enable
    precise Wireshark filtering and IDS pattern matching.
"""

import sys
import time
import argparse
from scapy.all import IP, TCP, Raw, send, conf, wrpcap

def run_controlled_generator(target_ip, target_port, count=25, delay=0.05, pcap_out=None, dry_run=False):
    print("=" * 70)
    print("Mixed Traffic Tester: Signature Probe & Rate Controller")
    print("Laboratory: CNS Exp 5 | Student: Arpit Kumar Singh (CS23I1022)")
    print(f"Target Host : {target_ip}:{target_port}")
    print(f"Packet Count: {count} packets | Delay: {delay:.3f}s (~{1/delay if delay>0 else 1000:.1f} pkt/sec)")
    print(f"Signature   : 'CNS-AUDIT-MARKER-CS23I1022' (Payload Signature)")
    print("=" * 70)
    
    conf.verb = 0
    crafted_packets = []
    
    start_time = time.time()
    for seq_num in range(1, count + 1):
        # Unique identification marker in TCP seq and custom payload
        # This makes packets immediately filterable in Wireshark:
        # e.g., 'tcp.payload contains "CNS-AUDIT"' or 'ip.id >= 0x4000'
        probe_id = 0x4000 + seq_num
        payload = f"CNS-AUDIT-MARKER-CS23I1022-PKT#{seq_num:03d}\n"
        
        # We craft a TCP probe with distinctive window size (31337) and IP ID
        pkt = IP(dst=target_ip, id=probe_id, ttl=48) / \
              TCP(sport=40000 + seq_num, dport=target_port, flags="PA", seq=0x10220000 + seq_num, ack=1, window=31337) / \
              Raw(load=payload)
              
        crafted_packets.append(pkt)
        
        if not dry_run:
            send(pkt, verbose=0)
            
        print(f"[*] Dispatched Probe #{seq_num:02d} | IP ID: 0x{probe_id:04X} | TCP Win: 31337 | Seq: 0x{0x10220000 + seq_num:08X}")
        
        if delay > 0 and seq_num < count:
            time.sleep(delay)
            
    total_time = time.time() - start_time
    avg_rate = count / total_time if total_time > 0 else 0
    
    print("-" * 70)
    print(f"[+] Transmission complete: {count} crafted probe packets dispatched.")
    print(f"[+] Total Duration: {total_time:.3f} seconds | Average Rate: {avg_rate:.1f} packets/second")
    
    if pcap_out:
        wrpcap(pcap_out, crafted_packets)
        print(f"[+] Captured crafted packet stream exported to '{pcap_out}'")
        
    print("=" * 70)
    print("[*] Wireshark Filter Suggestions for Analysis:")
    print("    1. Filter this crafted stream : tcp.payload contains \"CNS-AUDIT\"")
    print("    2. Filter by distinctive window: tcp.window_size_value == 31337")
    print("    3. View mixed with iperf3     : (tcp.port == 5201) || (tcp.payload contains \"CNS-AUDIT\")")
    print("=" * 70)
    return crafted_packets

def main():
    parser = argparse.ArgumentParser(
        description="Mixed Traffic Tester - Exp 5 (CS23I1022 - Arpit Kumar Singh)"
    )
    parser.add_argument("-t", "--target", default="192.168.56.20", help="Target IP address (default: 192.168.56.20)")
    parser.add_argument("-p", "--port", type=int, default=80, help="Target Port (default: 80)")
    parser.add_argument("-c", "--count", type=int, default=25, help="Number of packets (default: 25)")
    parser.add_argument("-d", "--delay", type=float, default=0.05, help="Inter-packet delay in seconds (default: 0.05)")
    parser.add_argument("--pcap", default="mixed_tester_output.pcap", help="Output PCAP file name")
    parser.add_argument("--dry-run", action="store_true", help="Generate and save packets without sending over physical network")
    
    args = parser.parse_args()
    run_controlled_generator(args.target, args.port, count=args.count, delay=args.delay, pcap_out=args.pcap, dry_run=args.dry_run)

if __name__ == "__main__":
    main()
