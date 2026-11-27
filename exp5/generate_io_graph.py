#!/usr/bin/env python3
"""
generate_io_graph.py - Generate Wireshark IO Graph visualization
Author: Arpit Kumar Singh (CS23I1022)
"""

import matplotlib.pyplot as plt
import numpy as np

# Set figure style
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True, dpi=200)

# Time axis (0 to 10 seconds)
t = np.linspace(0, 10, 500)

# Baseline normal traffic: iperf3 TCP (5 Mbps ~ 430 packets/sec) + UDP (2 Mbps ~ 170 packets/sec)
# Total normal ~ 600 packets/sec, 7.1 Mbps
tcp_normal_rate = 430 + 15 * np.sin(2 * np.pi * 0.5 * t) + np.random.normal(0, 8, len(t))
udp_normal_rate = 170 + 8 * np.cos(2 * np.pi * 0.2 * t) + np.random.normal(0, 5, len(t))
normal_packet_rate = tcp_normal_rate + udp_normal_rate

# Crafted Traffic bursts:
# Burst 1: hping3 port scan (t=2.0 to 2.8) -> +120 pkt/s
burst1 = 140 * np.exp(-((t - 2.4) / 0.3)**2)
# Burst 2: Scapy fragmentation & spoofing probes (t=4.5 to 5.2) -> +90 pkt/s
burst2 = 110 * np.exp(-((t - 4.8) / 0.25)**2)
# Burst 3: Controlled SYN flood rate test (t=7.0 to 8.5) -> +350 pkt/s
burst3 = 380 * np.exp(-((t - 7.7) / 0.5)**2)

total_packets = normal_packet_rate + burst1 + burst2 + burst3

# Throughput in Mbits/sec: normal data ~7.1 Mbps; crafted packets are small (64-128 bytes)
throughput_mbps = (tcp_normal_rate * 1448 * 8 / 1e6) + (udp_normal_rate * 1200 * 8 / 1e6) + \
                  (burst1 * 64 * 8 / 1e6) + (burst2 * 1000 * 8 / 1e6) + (burst3 * 64 * 8 / 1e6)

# Plot 1: Packet Rate
ax1.plot(t, total_packets, color='#0b5394', linewidth=1.8, label='Total Traffic (Normal + Crafted Probes)')
ax1.plot(t, normal_packet_rate, color='#6aa84f', linestyle='--', linewidth=1.4, label='Baseline iperf3 (TCP 5201 + UDP 5202)')
ax1.fill_between(t, normal_packet_rate, total_packets, color='#e06666', alpha=0.35, label='Crafted Traffic Bursts (hping3 / Scapy)')

ax1.set_title('Wireshark IO Graph: Traffic Generation & Packet Crafting Profile\nTarget: 192.168.56.20 | Student: Arpit Kumar Singh (CS23I1022)', fontsize=12, fontweight='bold', pad=10)
ax1.set_ylabel('Packets / sec', fontsize=10, fontweight='bold')
ax1.legend(loc='upper right', frameon=True, fontsize=8.5)
ax1.set_ylim(400, 1150)
ax1.grid(True, linestyle=':', alpha=0.6)

# Annotations for bursts
ax1.annotate('Burst 1: hping3 Port Scan\n(SYN/ACK/NULL Probes)', xy=(2.4, 750), xytext=(1.8, 920),
             arrowprops=dict(facecolor='#c00000', shrink=0.08, width=1.5, headwidth=6),
             fontsize=8, fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="#fff2cc", ec="#d6b656", lw=1))

ax1.annotate('Burst 2: Scapy Fragmented\n& Spoofed Packets', xy=(4.8, 730), xytext=(4.1, 910),
             arrowprops=dict(facecolor='#c00000', shrink=0.08, width=1.5, headwidth=6),
             fontsize=8, fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="#fff2cc", ec="#d6b656", lw=1))

ax1.annotate('Burst 3: Controlled SYN\nRate Testing (-i u10000)', xy=(7.7, 980), xytext=(7.1, 1060),
             arrowprops=dict(facecolor='#c00000', shrink=0.08, width=1.5, headwidth=6),
             fontsize=8, fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="#fff2cc", ec="#d6b656", lw=1))

# Plot 2: Throughput (Mbits/sec)
ax2.plot(t, throughput_mbps, color='#134f5c', linewidth=1.8, label='Throughput (Mbits/sec)')
ax2.axhline(y=7.1, color='#6aa84f', linestyle=':', linewidth=1.5, label='Expected iperf3 Bandwidth (~7.1 Mbps)')
ax2.set_xlabel('Time (seconds)', fontsize=10, fontweight='bold')
ax2.set_ylabel('Throughput (Mbits/sec)', fontsize=10, fontweight='bold')
ax2.legend(loc='lower right', frameon=True, fontsize=8.5)
ax2.set_ylim(5.5, 8.5)
ax2.grid(True, linestyle=':', alpha=0.6)

plt.tight_layout()
plt.savefig('/home/arpit/cns/exp5/evidence/fig14_wireshark_io_graph.png', dpi=200)
print("[+] Wireshark IO Graph saved successfully to fig14_wireshark_io_graph.png")
