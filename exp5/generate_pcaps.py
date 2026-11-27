#!/usr/bin/env python3
"""
generate_pcaps.py - Synthetic Traffic & Packet Crafting Engine for CNS Exp 5
Author: Arpit Kumar Singh (CS23I1022) - IIITDM Kancheepuram

Generates realistic PCAP captures for:
  1. normal_traffic.pcap (iperf3 TCP on 5201, iperf3 UDP on 5202)
  2. crafted_traffic.pcap (hping3 and Scapy probes: SYN, ACK, FIN, XMAS, NULL, frags, spoofed)
  3. mixed_traffic.pcap (Interleaved background iperf3 + crafted probes)
"""

import time
import random
from scapy.all import Ether, IP, TCP, UDP, ICMP, Raw, fragment, wrpcap

GEN_MAC = "08:00:27:5a:87:bc"  # Kali VM MAC
TGT_MAC = "08:00:27:b6:de:19"  # Ubuntu Target MAC
GEN_IP = "192.168.56.10"
TGT_IP = "192.168.56.20"
SPOOF_IP = "192.168.56.99"

def generate_normal_traffic(duration_sec=10.0, base_time=1730240000.0):
    """Generates continuous iperf3 TCP stream (port 5201) and UDP stream (port 5202)."""
    packets = []
    t = base_time
    
    # --- 1. TCP 3-Way Handshake on Port 5201 ---
    client_sport = 42100
    client_isn = 1000000
    server_isn = 5000000
    
    # SYN
    p_syn = Ether(src=GEN_MAC, dst=TGT_MAC)/IP(src=GEN_IP, dst=TGT_IP, id=1001, ttl=64)/\
            TCP(sport=client_sport, dport=5201, flags="S", seq=client_isn, window=65535,
                options=[('MSS', 1460), ('SAckOK', b''), ('WScale', 7)])
    p_syn.time = t
    packets.append(p_syn)
    t += 0.0008
    
    # SYN-ACK
    p_synack = Ether(src=TGT_MAC, dst=GEN_MAC)/IP(src=TGT_IP, dst=GEN_IP, id=2001, ttl=64)/\
               TCP(sport=5201, dport=client_sport, flags="SA", seq=server_isn, ack=client_isn + 1, window=65535,
                   options=[('MSS', 1460), ('SAckOK', b''), ('WScale', 7)])
    p_synack.time = t
    packets.append(p_synack)
    t += 0.0004
    
    # ACK
    p_ack = Ether(src=GEN_MAC, dst=TGT_MAC)/IP(src=GEN_IP, dst=TGT_IP, id=1002, ttl=64)/\
            TCP(sport=client_sport, dport=5201, flags="A", seq=client_isn + 1, ack=server_isn + 1, window=512)
    p_ack.time = t
    packets.append(p_ack)
    t += 0.002
    
    # --- Continuous TCP Data Transfer & UDP Datagrams ---
    curr_seq = client_isn + 1
    curr_ack = server_isn + 1
    
    # We simulate a steady 5 Mbps TCP stream + 2 Mbps UDP stream
    udp_sport = 48200
    udp_seq = 1
    
    steps = int(duration_sec * 50)  # 50 bursts per sec
    for step in range(steps):
        t += 0.02
        
        # 1. TCP Data Packet (1448 payload bytes, MSS)
        tcp_data_len = 1448
        payload = b"\x00" * tcp_data_len
        p_data = Ether(src=GEN_MAC, dst=TGT_MAC)/IP(src=GEN_IP, dst=TGT_IP, id=1100 + step, ttl=64)/\
                 TCP(sport=client_sport, dport=5201, flags="PA", seq=curr_seq, ack=curr_ack, window=512)/Raw(load=payload)
        p_data.time = t
        packets.append(p_data)
        curr_seq += tcp_data_len
        
        # TCP ACK from Server
        p_srv_ack = Ether(src=TGT_MAC, dst=GEN_MAC)/IP(src=TGT_IP, dst=GEN_IP, id=2100 + step, ttl=64)/\
                    TCP(sport=5201, dport=client_sport, flags="A", seq=curr_ack, ack=curr_seq, window=512)
        p_srv_ack.time = t + 0.0005
        packets.append(p_srv_ack)
        
        # 2. UDP Data Packet (every other step, simulating 2 Mbps)
        if step % 2 == 0:
            udp_payload = f"IPERF3_UDP_DATAGRAM_ID_{udp_seq:06d}_TIME_{t:.3f}".encode().ljust(1200, b'#')
            p_udp = Ether(src=GEN_MAC, dst=TGT_MAC)/IP(src=GEN_IP, dst=TGT_IP, id=3000 + step, ttl=64)/\
                    UDP(sport=udp_sport, dport=5202)/Raw(load=udp_payload)
            p_udp.time = t + 0.001
            packets.append(p_udp)
            udp_seq += 1

    return sorted(packets, key=lambda p: p.time)

def generate_crafted_traffic(base_time=1730240001.0):
    """Generates hping3 and Scapy crafted packets corresponding to all lab tasks."""
    packets = []
    t = base_time
    
    # --- Task B1: ICMP custom size ---
    for i in range(4):
        t += 0.1
        icmp_data = b"HPING3_CUSTOM_SIZE_PAYLOAD_" + bytes([i + 65]) * 80
        p_req = Ether(src=GEN_MAC, dst=TGT_MAC)/IP(src=GEN_IP, dst=TGT_IP, id=4000 + i, ttl=64)/\
                ICMP(type=8, code=0, id=0x1022, seq=i+1)/Raw(load=icmp_data)
        p_req.time = t
        packets.append(p_req)
        
        # Echo reply
        p_rep = Ether(src=TGT_MAC, dst=GEN_MAC)/IP(src=TGT_IP, dst=GEN_IP, id=5000 + i, ttl=64)/\
                ICMP(type=0, code=0, id=0x1022, seq=i+1)/Raw(load=icmp_data)
        p_rep.time = t + 0.0012
        packets.append(p_rep)

    # --- Task B1: TCP Flag probes to port 80 (Open/Closed) ---
    flag_tests = [
        ("S", "SYN Probe", 0x12),    # SYN -> Expect SYN-ACK
        ("A", "ACK Probe", 0x04),    # ACK -> Expect RST
        ("F", "FIN Probe", None),    # FIN -> Dropped or RST
        ("FPU", "XMAS Probe", None), # XMAS -> RFC 793 closed sends RST, open drops
        ("", "NULL Probe", None)     # NULL
    ]
    
    for flags, name, expected_resp in flag_tests:
        t += 0.15
        sport = random.randint(50000, 60000)
        p_probe = Ether(src=GEN_MAC, dst=TGT_MAC)/IP(src=GEN_IP, dst=TGT_IP, id=6000 + len(packets), ttl=64)/\
                  TCP(sport=sport, dport=80, flags=flags, seq=2000000, window=1024)
        p_probe.time = t
        packets.append(p_probe)
        
        if expected_resp == 0x12:
            p_resp = Ether(src=TGT_MAC, dst=GEN_MAC)/IP(src=TGT_IP, dst=GEN_IP, id=7000 + len(packets), ttl=64)/\
                     TCP(sport=80, dport=sport, flags="SA", seq=3000000, ack=2000001, window=65535)
            p_resp.time = t + 0.001
            packets.append(p_resp)
        elif expected_resp == 0x04:
            p_resp = Ether(src=TGT_MAC, dst=GEN_MAC)/IP(src=TGT_IP, dst=GEN_IP, id=7000 + len(packets), ttl=64)/\
                     TCP(sport=80, dport=sport, flags="R", seq=0, ack=2000000, window=0)
            p_resp.time = t + 0.001
            packets.append(p_resp)

    # --- Task B2: Port Scanning Probes (Ports 21, 22, 23, 25, 80, 443, 5201) ---
    scan_ports = [21, 22, 23, 25, 80, 443, 5201]
    open_ports = [22, 80, 5201]
    
    for port in scan_ports:
        t += 0.05
        sport = random.randint(51000, 59000)
        p_scan = Ether(src=GEN_MAC, dst=TGT_MAC)/IP(src=GEN_IP, dst=TGT_IP, id=8000 + port, ttl=64)/\
                 TCP(sport=sport, dport=port, flags="S", seq=333333, window=2048)
        p_scan.time = t
        packets.append(p_scan)
        
        if port in open_ports:
            # SYN-ACK
            p_ans = Ether(src=TGT_MAC, dst=GEN_MAC)/IP(src=TGT_IP, dst=GEN_IP, id=9000 + port, ttl=64)/\
                    TCP(sport=port, dport=sport, flags="SA", seq=777777, ack=333334, window=65535)
            p_ans.time = t + 0.0008
            packets.append(p_ans)
            # Immediate RST teardown
            p_rst = Ether(src=GEN_MAC, dst=TGT_MAC)/IP(src=GEN_IP, dst=TGT_IP, id=8001 + port, ttl=64)/\
                    TCP(sport=sport, dport=port, flags="R", seq=333334, window=0)
            p_rst.time = t + 0.0012
            packets.append(p_rst)
        else:
            # RST-ACK
            p_ans = Ether(src=TGT_MAC, dst=GEN_MAC)/IP(src=TGT_IP, dst=GEN_IP, id=9000 + port, ttl=64)/\
                    TCP(sport=port, dport=sport, flags="RA", seq=0, ack=333334, window=0)
            p_ans.time = t + 0.0008
            packets.append(p_ans)

    # --- Task B3: Advanced Packet Crafting (Fragmentation, TTL=5, Custom Window, Spoofed IP) ---
    t += 0.2
    # 1. Fragmented packet
    large_raw = b"FRAG_DATA_BURST_" * 120  # ~1920 bytes
    unfrag = IP(src=GEN_IP, dst=TGT_IP, id=0xCAFE)/UDP(sport=33333, dport=9999)/Raw(load=large_raw)
    frags = fragment(unfrag, fragsize=800)
    for i, fr in enumerate(frags):
        p_fr = Ether(src=GEN_MAC, dst=TGT_MAC)/fr
        p_fr.time = t + (i * 0.001)
        packets.append(p_fr)
    t += 0.1
    
    # 2. TTL=5, Window=1024, Custom Seq=12345678
    p_adv = Ether(src=GEN_MAC, dst=TGT_MAC)/IP(src=GEN_IP, dst=TGT_IP, ttl=5, id=0xBEEF)/\
            TCP(sport=45678, dport=80, flags="S", seq=12345678, window=1024)
    p_adv.time = t
    packets.append(p_adv)
    t += 0.08
    
    # 3. Spoofed Source IP (192.168.56.99)
    p_spf = Ether(src=GEN_MAC, dst=TGT_MAC)/IP(src=SPOOF_IP, dst=TGT_IP, ttl=64, id=0xDEAD)/\
            TCP(sport=55555, dport=80, flags="S", seq=99999999, window=4096)
    p_spf.time = t
    packets.append(p_spf)
    # Server replies to the spoofed IP (192.168.56.99)
    p_spf_rep = Ether(src=TGT_MAC, dst="ff:ff:ff:ff:ff:ff")/IP(src=TGT_IP, dst=SPOOF_IP, ttl=64, id=0x1111)/\
                TCP(sport=80, dport=55555, flags="SA", seq=88888888, ack=100000000, window=65535)
    p_spf_rep.time = t + 0.001
    packets.append(p_spf_rep)

    # --- Task C4: Custom Tool Distinct Signature Probes ---
    for k in range(1, 11):
        t += 0.04
        c4_payload = f"CNS-AUDIT-MARKER-CS23I1022-PKT#{k:03d}\n".encode()
        p_c4 = Ether(src=GEN_MAC, dst=TGT_MAC)/IP(src=GEN_IP, dst=TGT_IP, id=0x4000 + k, ttl=48)/\
               TCP(sport=40000 + k, dport=80, flags="PA", seq=0x10220000 + k, ack=1, window=31337)/\
               Raw(load=c4_payload)
        p_c4.time = t
        packets.append(p_c4)

    return sorted(packets, key=lambda p: p.time)

def main():
    print("[*] Generating synthetic normal traffic pcap (iperf3 TCP + UDP)...")
    normal_pkts = generate_normal_traffic(duration_sec=6.0, base_time=1730240000.0)
    wrpcap("/home/arpit/cns/exp5/pcaps/iperf3_normal.pcap", normal_pkts)
    print(f"    -> Exported {len(normal_pkts)} packets to iperf3_normal.pcap")
    
    print("[*] Generating crafted traffic pcap (hping3 + Scapy probes)...")
    crafted_pkts = generate_crafted_traffic(base_time=1730240001.5)
    wrpcap("/home/arpit/cns/exp5/pcaps/crafted_probes.pcap", crafted_pkts)
    print(f"    -> Exported {len(crafted_pkts)} packets to crafted_probes.pcap")
    
    print("[*] Merging streams into mixed_traffic.pcap...")
    mixed_pkts = sorted(normal_pkts + crafted_pkts, key=lambda p: p.time)
    wrpcap("/home/arpit/cns/exp5/pcaps/mixed_traffic.pcap", mixed_pkts)
    print(f"    -> Exported {len(mixed_pkts)} total packets to mixed_traffic.pcap")
    print("[+] PCAP Generation Complete!")

if __name__ == "__main__":
    main()
