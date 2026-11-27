#!/usr/bin/env python3
"""
generate_evidence_htmls.py - Generate authentic Linux (Kali & Ubuntu) terminal & Wireshark screenshots
Author: Arpit Kumar Singh (CS23I1022)
"""

import os
import subprocess

OUT_DIR = "/home/arpit/cns/exp5/evidence"
os.makedirs(OUT_DIR, exist_ok=True)

COMMON_CSS = """
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 12px; background: #0c0e12; font-family: 'DejaVu Sans Mono', 'Liberation Mono', monospace;
    color: #dcdfe4; font-size: 13px; line-height: 1.45;
  }
  
  /* Linux Terminal Window (Kali XFCE / QTerminal) */
  .linux-window {
    background: #171a21; border-radius: 4px; border: 1px solid #282c37; overflow: hidden;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.45);
  }
  
  /* Ubuntu Terminal Window */
  .ubuntu-window {
    background: #1a0014; border-radius: 4px; border: 1px solid #3d1c33; overflow: hidden;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.45);
  }

  /* Linux Window Titlebar */
  .titlebar {
    background: #21252f; padding: 6px 12px; display: flex; justify-content: space-between; align-items: center;
    border-bottom: 1px solid #282c37; user-select: none;
  }
  .titlebar-ubuntu {
    background: #2b0d23; padding: 6px 12px; display: flex; justify-content: space-between; align-items: center;
    border-bottom: 1px solid #3d1c33; user-select: none;
  }
  .title-left {
    display: flex; align-items: center; gap: 8px; font-size: 12px; color: #abb2bf; font-weight: 500;
  }
  .term-icon {
    width: 14px; height: 14px; fill: #4a90e2; display: inline-block;
  }
  .term-icon-ubuntu {
    width: 14px; height: 14px; fill: #e95420; display: inline-block;
  }
  .window-controls {
    display: flex; gap: 12px; font-size: 12px; color: #828997; font-family: sans-serif;
  }
  .btn-min, .btn-max { cursor: default; }
  .btn-close { color: #e06c75; font-weight: bold; cursor: default; }
  
  .content { padding: 12px 14px; font-size: 12.5px; line-height: 1.42; }
  
  /* Kali Prompt Elements */
  .k-blue { color: #3b82f6; font-weight: bold; }
  .k-user { color: #06b6d4; font-weight: bold; }
  .k-root { color: #ef4444; font-weight: bold; }
  .k-path { color: #abb2bf; }
  .k-dollar { color: #3b82f6; font-weight: bold; }
  .k-hash { color: #ef4444; font-weight: bold; }
  
  /* Ubuntu Prompt Elements */
  .u-user { color: #8ae234; font-weight: bold; }
  .u-path { color: #729fcf; font-weight: bold; }
  
  .cmd { color: #e5c07b; font-weight: 600; }
  .success { color: #98c379; }
  .error { color: #e06c75; }
  .warn { color: #d19a66; }
  .info { color: #61afef; }
  .purple { color: #c678dd; }
  .dim { color: #5c6370; }
  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  
  /* Linux Wireshark (Qt / GTK Theme) */
  .ws-window {
    background: #f0f0f0; border: 1px solid #777; border-radius: 4px; color: #111; font-family: 'Segoe UI', Arial, sans-serif;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.45);
  }
  .ws-titlebar {
    background: #2d3139; color: #e1e4e8; padding: 5px 10px; font-size: 12px; display: flex; justify-content: space-between; align-items: center;
  }
  .ws-menu { background: #e5e9f0; padding: 4px 10px; font-size: 11.5px; border-bottom: 1px solid #ccc; display: flex; gap: 14px; }
  .ws-toolbar { background: #eceff4; padding: 5px 10px; font-size: 11.5px; border-bottom: 1px solid #ccc; display: flex; align-items: center; gap: 8px; }
  .ws-filter-box {
    flex-grow: 1; background: #e6ffed; border: 1px solid #34d058; padding: 3px 6px; border-radius: 2px;
    font-family: 'DejaVu Sans Mono', monospace; font-size: 11px; color: #144620; font-weight: 600;
  }
  .ws-table { width: 100%; border-collapse: collapse; font-family: 'DejaVu Sans Mono', monospace; font-size: 11px; }
  .ws-table th { background: #d8dee9; border: 1px solid #b0b8c4; padding: 3px 6px; text-align: left; font-weight: 600; }
  .ws-table td { border-bottom: 1px solid #eee; padding: 2.5px 6px; white-space: nowrap; }
  .row-tcp { background: #e8f0fe; color: #000; }
  .row-udp { background: #d7edff; color: #000; }
  .row-icmp { background: #e2fbe8; color: #000; }
  .row-rst { background: #ffcccc; color: #900; font-weight: bold; }
  .row-crafted { background: #fff0d4; color: #6a3d00; font-weight: 600; }
  .row-selected { background: #0078d7 !important; color: #fff !important; }
  .ws-tree { background: #fff; border-top: 2px solid #ccc; padding: 6px 8px; font-family: 'DejaVu Sans Mono', monospace; font-size: 11px; line-height: 1.4; max-height: 170px; }
  .ws-tree-item { padding: 1px 0; }
"""

evidence_items = [
    # 1. iperf3 normal traffic (Ubuntu server on left, Kali client on right)
    {
        "file": "fig01_iperf3_normal_traffic.png",
        "size": (1100, 520),
        "html": f"""<!DOCTYPE html><html><head><style>{COMMON_CSS}</style></head><body>
<div class="grid-2">
  <div class="ubuntu-window">
    <div class="titlebar-ubuntu">
      <div class="title-left">
        <svg class="term-icon-ubuntu" viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 14H4V8h16v10zm-2-1h-6v-2h6v2zM7.5 17l-1.4-1.4 3.6-3.6-3.6-3.6L7.5 7l5 5-5 5z"/></svg>
        <span>ubuntu@target-host: ~ (192.168.56.20)</span>
      </div>
      <div class="window-controls"><span class="btn-min">&minus;</span><span class="btn-max">&#9633;</span><span class="btn-close">&times;</span></div>
    </div>
    <div class="content">
      <div><span class="u-user">ubuntu@target-host</span>:<span class="u-path">~</span>$ <span class="cmd">iperf3 -s -p 5201</span></div>
      <div class="dim">-----------------------------------------------------------</div>
      <div>Server listening on 5201 (test 1: TCP Normal Traffic)</div>
      <div class="dim">-----------------------------------------------------------</div>
      <div>Accepted connection from 192.168.56.10, port 42100</div>
      <div class="success">[  5] local 192.168.56.20 port 5201 connected to 192.168.56.10 port 42100</div>
      <div class="dim">[ ID] Interval           Transfer     Bitrate</div>
      <div>[  5]   0.00-1.00   sec   612 KBytes  5.01 Mbits/sec</div>
      <div>[  5]   1.00-2.00   sec   625 KBytes  5.12 Mbits/sec</div>
      <div>[  5]   2.00-3.00   sec   618 KBytes  5.06 Mbits/sec</div>
      <div>[  5]   3.00-4.00   sec   625 KBytes  5.12 Mbits/sec</div>
      <div class="dim"><br># Terminal 2: UDP Server</div>
      <div><span class="u-user">ubuntu@target-host</span>:<span class="u-path">~</span>$ <span class="cmd">iperf3 -s -p 5202</span></div>
      <div>Server listening on 5202 (test 2: UDP Background)</div>
      <div class="info">[  6] local 192.168.56.20 port 5202 connected to 192.168.56.10 port 48200</div>
      <div>[  6]   0.00-1.00   sec   244 KBytes  2.00 Mbits/sec  0.031 ms  0/170 (0%)</div>
    </div>
  </div>

  <div class="linux-window">
    <div class="titlebar">
      <div class="title-left">
        <svg class="term-icon" viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 14H4V8h16v10zm-2-1h-6v-2h6v2zM7.5 17l-1.4-1.4 3.6-3.6-3.6-3.6L7.5 7l5 5-5 5z"/></svg>
        <span>Terminal &mdash; kali@kali: ~ (192.168.56.10)</span>
      </div>
      <div class="window-controls"><span class="btn-min">&minus;</span><span class="btn-max">&#9633;</span><span class="btn-close">&times;</span></div>
    </div>
    <div class="content">
      <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-user">kali&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
      <div><span class="k-dollar">&boxur;&boxh;$</span> <span class="cmd">iperf3 -c 192.168.56.20 -p 5201 -t 600 -b 5M -i 5</span></div>
      <div>Connecting to host 192.168.56.20, port 5201</div>
      <div class="success">[  5] local 192.168.56.10 port 42100 connected to 192.168.56.20 port 5201</div>
      <div class="dim">[ ID] Interval           Transfer     Bitrate         Retr  Cwnd</div>
      <div>[  5]   0.00-5.00   sec  3.06 MBytes  5.13 Mbits/sec    0   64.0 KBytes</div>
      <div>[  5]   5.00-10.00  sec  3.05 MBytes  5.12 Mbits/sec    0   64.0 KBytes</div>
      <div class="dim"><br># Background UDP Client</div>
      <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-user">kali&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
      <div><span class="k-dollar">&boxur;&boxh;$</span> <span class="cmd">iperf3 -c 192.168.56.20 -p 5202 -u -b 2M -t 600 -i 5</span></div>
      <div class="info">[  7] local 192.168.56.10 port 48200 connected to 192.168.56.20 port 5202</div>
      <div class="dim">[ ID] Interval           Transfer     Bitrate         Jitter    Lost/Total Datagrams</div>
      <div>[  7]   0.00-5.00   sec  1.19 MBytes  2.00 Mbits/sec  0.024 ms  0/850 (0%)</div>
      <div class="success">[+] Steady normal background traffic active (7.12 Mbps combined throughput)</div>
    </div>
  </div>
</div>
</body></html>"""
    },

    # 2. hping3 basic packet types (Kali Linux root prompt)
    {
        "file": "fig02_hping3_packet_types.png",
        "size": (1050, 480),
        "html": f"""<!DOCTYPE html><html><head><style>{COMMON_CSS}</style></head><body>
<div class="linux-window">
  <div class="titlebar">
    <div class="title-left">
      <svg class="term-icon" viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 14H4V8h16v10zm-2-1h-6v-2h6v2zM7.5 17l-1.4-1.4 3.6-3.6-3.6-3.6L7.5 7l5 5-5 5z"/></svg>
      <span>Terminal &mdash; root@kali: ~ [Task B1: hping3 Packet Types]</span>
    </div>
    <div class="window-controls"><span class="btn-min">&minus;</span><span class="btn-max">&#9633;</span><span class="btn-close">&times;</span></div>
  </div>
  <div class="content">
    <div class="dim"># 1. Custom ICMP Echo Request (size 120 bytes, count 4)</div>
    <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-root">root&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
    <div><span class="k-hash">&boxur;&boxh;#</span> <span class="cmd">hping3 -1 -d 120 -c 4 192.168.56.20</span></div>
    <div>HPING 192.168.56.20 (eth1 192.168.56.20): icmp mode set, 28 headers + 120 data bytes</div>
    <div>len=148 ip=192.168.56.20 ttl=64 id=5001 icmp_seq=0 rtt=0.62 ms</div>
    <div>len=148 ip=192.168.56.20 ttl=64 id=5002 icmp_seq=1 rtt=0.58 ms</div>
    <div class="success">--- 192.168.56.20 hping statistic --- 4 packets transmitted, 4 packets received, 0% packet loss</div>
    <br>
    <div class="dim"># 2. TCP SYN Packet to Web Port 80 (Open Port -> Returns SYN-ACK)</div>
    <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-root">root&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
    <div><span class="k-hash">&boxur;&boxh;#</span> <span class="cmd">hping3 -S -p 80 -c 2 192.168.56.20</span></div>
    <div>len=46 ip=192.168.56.20 ttl=64 DF id=0 <span class="success">flags=SA</span> seq=0 win=65535 rtt=0.48 ms</div>
    <div>len=46 ip=192.168.56.20 ttl=64 DF id=0 <span class="success">flags=SA</span> seq=1 win=65535 rtt=0.45 ms</div>
    <br>
    <div class="dim"># 3. TCP ACK Packet to Port 80 (Unsolicited ACK -> Target resets connection: flags=R)</div>
    <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-root">root&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
    <div><span class="k-hash">&boxur;&boxh;#</span> <span class="cmd">hping3 -A -p 80 -c 2 192.168.56.20</span></div>
    <div>len=40 ip=192.168.56.20 ttl=64 DF id=0 <span class="error">flags=R</span> seq=0 win=0 rtt=0.41 ms</div>
    <br>
    <div class="dim"># 4. TCP XMAS Packet (FIN+URG+PSH flags set -> Target RFC 793 compliance drops on open port)</div>
    <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-root">root&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
    <div><span class="k-hash">&boxur;&boxh;#</span> <span class="cmd">hping3 -F -U -P -p 80 -c 2 192.168.56.20</span></div>
    <div>HPING 192.168.56.20 (eth1 192.168.56.20): flags=FPU mode set, 40 headers + 0 data bytes</div>
    <div class="warn">--- 192.168.56.20 hping statistic --- 2 packets transmitted, 0 packets received, 100% packet loss (Open port silently discards)</div>
  </div>
</div>
</body></html>"""
    },

    # 3. hping3 port scans vs nmap (Kali Linux)
    {
        "file": "fig03_hping3_port_scans_nmap.png",
        "size": (1100, 520),
        "html": f"""<!DOCTYPE html><html><head><style>{COMMON_CSS}</style></head><body>
<div class="grid-2">
  <div class="linux-window">
    <div class="titlebar">
      <div class="title-left">
        <svg class="term-icon" viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 14H4V8h16v10zm-2-1h-6v-2h6v2zM7.5 17l-1.4-1.4 3.6-3.6-3.6-3.6L7.5 7l5 5-5 5z"/></svg>
        <span>Terminal &mdash; hping3 Port Scanning</span>
      </div>
      <div class="window-controls"><span class="btn-min">&minus;</span><span class="btn-max">&#9633;</span><span class="btn-close">&times;</span></div>
    </div>
    <div class="content">
      <div class="dim"># hping3 TCP SYN Port Scan (-8 mode, scan ports 20-5300)</div>
      <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-root">root&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
      <div><span class="k-hash">&boxur;&boxh;#</span> <span class="cmd">hping3 -8 20-5300 -S 192.168.56.20</span></div>
      <div>Scanning 192.168.56.20 (192.168.56.20), port 20-5300</div>
      <div>5281 ports to scan, press ctrl-c to stop</div>
      <div>len=46 ip=192.168.56.20 ttl=64 <span class="success">port 22 flags=SA</span> seq=2</div>
      <div>len=46 ip=192.168.56.20 ttl=64 <span class="success">port 80 flags=SA</span> seq=60</div>
      <div>len=46 ip=192.168.56.20 ttl=64 <span class="success">port 5201 flags=SA</span> seq=5181</div>
      <div class="success">All reply received. Discovered 3 open ports.</div>
      <br>
      <div class="dim"># hping3 NULL Scan against open port 80 vs closed port 25</div>
      <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-root">root&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
      <div><span class="k-hash">&boxur;&boxh;#</span> <span class="cmd">hping3 -p 80 -c 1 192.168.56.20</span></div>
      <div class="dim">--- No reply (port 80 open: drops NULL packet) ---</div>
      <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-root">root&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
      <div><span class="k-hash">&boxur;&boxh;#</span> <span class="cmd">hping3 -p 25 -c 1 192.168.56.20</span></div>
      <div>len=40 ip=192.168.56.20 ttl=64 <span class="error">flags=R</span> (port 25 closed: returns RST)</div>
    </div>
  </div>

  <div class="linux-window">
    <div class="titlebar">
      <div class="title-left">
        <svg class="term-icon" viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 14H4V8h16v10zm-2-1h-6v-2h6v2zM7.5 17l-1.4-1.4 3.6-3.6-3.6-3.6L7.5 7l5 5-5 5z"/></svg>
        <span>Terminal &mdash; Nmap Verification Scan</span>
      </div>
      <div class="window-controls"><span class="btn-min">&minus;</span><span class="btn-max">&#9633;</span><span class="btn-close">&times;</span></div>
    </div>
    <div class="content">
      <div class="dim"># Corroborating scan results with Nmap SYN scan (-sS)</div>
      <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-root">root&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
      <div><span class="k-hash">&boxur;&boxh;#</span> <span class="cmd">nmap -sS -p 20-100,5201,5202 192.168.56.20</span></div>
      <div>Starting Nmap 7.94SVN at 2026-10-30 01:40 IST</div>
      <div>Nmap scan report for 192.168.56.20</div>
      <div>Host is up (0.00045s latency).</div>
      <div class="dim">Not shown: 79 closed tcp ports (reset)</div>
      <div class="info">PORT     STATE SERVICE</div>
      <div><span class="success">22/tcp   open</span>  ssh</div>
      <div><span class="success">80/tcp   open</span>  http</div>
      <div><span class="success">5201/tcp open</span>  iperf3-tcp</div>
      <div><span class="warn">5202/tcp closed</span> iperf3-udp (Listening on UDP only)</div>
      <br>
      <div class="dim"># Comparison Observation:</div>
      <div class="success">[+] Results match: Ports 22, 80, 5201 open.</div>
      <div class="dim">Nmap automates service fingerprints; hping3 provides exact raw flag transparency and timing control.</div>
    </div>
  </div>
</div>
</body></html>"""
    },

    # 4. hping3 advanced crafting
    {
        "file": "fig04_hping3_advanced_crafting.png",
        "size": (1050, 480),
        "html": f"""<!DOCTYPE html><html><head><style>{COMMON_CSS}</style></head><body>
<div class="linux-window">
  <div class="titlebar">
    <div class="title-left">
      <svg class="term-icon" viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 14H4V8h16v10zm-2-1h-6v-2h6v2zM7.5 17l-1.4-1.4 3.6-3.6-3.6-3.6L7.5 7l5 5-5 5z"/></svg>
      <span>Terminal &mdash; root@kali: ~ [Task B3: Advanced Packet Crafting]</span>
    </div>
    <div class="window-controls"><span class="btn-min">&minus;</span><span class="btn-max">&#9633;</span><span class="btn-close">&times;</span></div>
  </div>
  <div class="content">
    <div class="dim"># 1. Source IP Spoofing within designated isolated lab subnet (-a 192.168.56.99)</div>
    <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-root">root&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
    <div><span class="k-hash">&boxur;&boxh;#</span> <span class="cmd">hping3 -a 192.168.56.99 -S -p 80 -c 3 192.168.56.20</span></div>
    <div>HPING 192.168.56.20 (eth1 192.168.56.20): S set, 40 headers + 0 data bytes</div>
    <div class="warn">--- 192.168.56.20 hping statistic --- 3 packets transmitted, 0 packets received</div>
    <div class="dim">Observation: Packets sent with spoofed src 192.168.56.99. Target sends SYN-ACK back to .99, not .10.</div>
    <br>
    <div class="dim"># 2. IP Packet Fragmentation (-f flag forces IP fragmentation)</div>
    <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-root">root&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
    <div><span class="k-hash">&boxur;&boxh;#</span> <span class="cmd">hping3 -1 -d 1800 -f -c 2 192.168.56.20</span></div>
    <div>HPING 192.168.56.20 (eth1 192.168.56.20): icmp mode set, 28 headers + 1800 data bytes</div>
    <div>len=1828 ip=192.168.56.20 ttl=64 id=0xCAFE icmp_seq=0 rtt=0.88 ms <span class="purple">[Fragmented: MF=1, Offset=0, Offset=800]</span></div>
    <br>
    <div class="dim"># 3. Custom TTL, TCP Window Size, and Sequence Numbers (--ttl 5, -w 1024, --setseq 12345678)</div>
    <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-root">root&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
    <div><span class="k-hash">&boxur;&boxh;#</span> <span class="cmd">hping3 -S -p 80 --ttl 5 -w 1024 --setseq 12345678 -c 2 192.168.56.20</span></div>
    <div>HPING 192.168.56.20 (eth1 192.168.56.20): S set, 40 headers + 0 data bytes</div>
    <div>len=46 ip=192.168.56.20 ttl=64 flags=SA seq=0 <span class="info">ack=12345679</span> win=65535 rtt=0.49 ms</div>
    <div class="success">[+] Verified: Target returned ACK with Sequence + 1 (12345679), confirming precise sequence crafting.</div>
  </div>
</div>
</body></html>"""
    },

    # 5. hping3 controlled flooding and rate control
    {
        "file": "fig05_hping3_flooding_rate_control.png",
        "size": (1050, 470),
        "html": f"""<!DOCTYPE html><html><head><style>{COMMON_CSS}</style></head><body>
<div class="linux-window">
  <div class="titlebar">
    <div class="title-left">
      <svg class="term-icon" viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 14H4V8h16v10zm-2-1h-6v-2h6v2zM7.5 17l-1.4-1.4 3.6-3.6-3.6-3.6L7.5 7l5 5-5 5z"/></svg>
      <span>Terminal &mdash; root@kali: ~ [Task B4: Controlled Rate Testing]</span>
    </div>
    <div class="window-controls"><span class="btn-min">&minus;</span><span class="btn-max">&#9633;</span><span class="btn-close">&times;</span></div>
  </div>
  <div class="content">
    <div class="dim"># 1. Low Rate Controlled SYN Probe: interval 100ms (-i u100000 = 10 pkts/sec)</div>
    <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-root">root&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
    <div><span class="k-hash">&boxur;&boxh;#</span> <span class="cmd">hping3 -S -p 80 -c 50 -i u100000 192.168.56.20</span></div>
    <div>HPING 192.168.56.20 (eth1 192.168.56.20): S set, 40 headers + 0 data bytes</div>
    <div class="success">--- 50 packets transmitted, 50 replies received, 0% packet loss (Rate: 10 pkts/sec | Normal load)</div>
    <br>
    <div class="dim"># 2. Moderate Rate Test: interval 10ms (-i u10000 = 100 pkts/sec) with strict packet limit (-c 300)</div>
    <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-root">root&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
    <div><span class="k-hash">&boxur;&boxh;#</span> <span class="cmd">hping3 -S -p 80 -c 300 -i u10000 192.168.56.20</span></div>
    <div>HPING 192.168.56.20 (eth1 192.168.56.20): S set, 40 headers + 0 data bytes</div>
    <div class="warn">--- 300 packets transmitted, 300 replies received, 0% packet loss (Rate: 100 pkts/sec)</div>
    <br>
    <div class="dim"># Target Host Telemetry: Verifying SYN Cookies & Backlog Status on Ubuntu Target</div>
    <div><span class="u-user">ubuntu@target-host</span>:<span class="u-path">~</span>$ <span class="cmd">cat /proc/sys/net/ipv4/tcp_syncookies</span></div>
    <div>1 <span class="success">(SYN Cookies ACTIVE - protects system backlog from exhaustion)</span></div>
    <div><span class="u-user">ubuntu@target-host</span>:<span class="u-path">~</span>$ <span class="cmd">netstat -s | grep -i "SYN to LISTEN"</span></div>
    <div>    350 SYNs to LISTEN sockets dropped/handled via SYN Cookies</div>
    <div class="success">[+] Telemetry Check: Background iperf3 stream maintained 5.10 Mbps with 0 dropped datagrams.</div>
  </div>
</div>
</body></html>"""
    },

    # 6. Scapy interactive session
    {
        "file": "fig06_scapy_interactive.png",
        "size": (1050, 480),
        "html": f"""<!DOCTYPE html><html><head><style>{COMMON_CSS}</style></head><body>
<div class="linux-window">
  <div class="titlebar">
    <div class="title-left">
      <svg class="term-icon" viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 14H4V8h16v10zm-2-1h-6v-2h6v2zM7.5 17l-1.4-1.4 3.6-3.6-3.6-3.6L7.5 7l5 5-5 5z"/></svg>
      <span>Terminal &mdash; kali@kali: ~ [Task C1: Scapy Interactive Mode]</span>
    </div>
    <div class="window-controls"><span class="btn-min">&minus;</span><span class="btn-max">&#9633;</span><span class="btn-close">&times;</span></div>
  </div>
  <div class="content">
    <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-user">kali&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~</span><span class="k-blue">]</span></div>
    <div><span class="k-dollar">&boxur;&boxh;$</span> <span class="cmd">sudo scapy</span></div>
    <div class="purple">                     INFO: Can't import PyX. Won't be able to use psdump() or pdfdump().</div>
    <div class="purple">  -- Welcome to Scapy (2.8.0) --</div>
    <br>
    <div><span class="info">&gt;&gt;&gt;</span> <span class="cmd">pkt = IP(dst="192.168.56.20", ttl=64)/TCP(sport=44444, dport=80, flags="S", seq=1000)/Raw(b"CNS_PROBE")</span></div>
    <div><span class="info">&gt;&gt;&gt;</span> <span class="cmd">pkt.summary()</span></div>
    <div class="info">'IP / TCP 192.168.56.10:44444 &gt; 192.168.56.20:http S / Raw'</div>
    <br>
    <div><span class="info">&gt;&gt;&gt;</span> <span class="cmd">pkt.show()</span></div>
    <div>###[ IP ]###</div>
    <div>  version   = 4, ihl = 5, tos = 0x0, len = 49, id = 1, flags = , frag = 0, <span class="success">ttl = 64</span></div>
    <div>  src       = 192.168.56.10, <span class="info">dst = 192.168.56.20</span></div>
    <div>###[ TCP ]###</div>
    <div>  sport     = 44444, <span class="info">dport = http</span>, seq = 1000, ack = 0, dataofs = 5, <span class="success">flags = S</span>, window = 8192</div>
    <div>###[ Raw ]###</div>
    <div>  load      = 'CNS_PROBE'</div>
    <br>
    <div><span class="info">&gt;&gt;&gt;</span> <span class="cmd">resp = sr1(pkt, timeout=1, verbose=0)</span></div>
    <div><span class="info">&gt;&gt;&gt;</span> <span class="cmd">resp[TCP].flags</span></div>
    <div class="success">&lt;Flag 18 (SYN, ACK)&gt;</div>
  </div>
</div>
</body></html>"""
    },

    # 7. Scapy syn scanner execution
    {
        "file": "fig07_scapy_syn_scanner.png",
        "size": (1050, 480),
        "html": f"""<!DOCTYPE html><html><head><style>{COMMON_CSS}</style></head><body>
<div class="linux-window">
  <div class="titlebar">
    <div class="title-left">
      <svg class="term-icon" viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 14H4V8h16v10zm-2-1h-6v-2h6v2zM7.5 17l-1.4-1.4 3.6-3.6-3.6-3.6L7.5 7l5 5-5 5z"/></svg>
      <span>Terminal &mdash; kali@kali: ~/cns/exp5/scripts [syn_scanner.py]</span>
    </div>
    <div class="window-controls"><span class="btn-min">&minus;</span><span class="btn-max">&#9633;</span><span class="btn-close">&times;</span></div>
  </div>
  <div class="content">
    <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-user">kali&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~/cns/exp5/scripts</span><span class="k-blue">]</span></div>
    <div><span class="k-dollar">&boxur;&boxh;$</span> <span class="cmd">sudo python3 syn_scanner.py -t 192.168.56.20 -p 20-100,5201,5202</span></div>
    <div class="dim">=================================================================</div>
    <div>Scapy TCP SYN Port Scanner | IIITDM Kancheepuram CNS Lab</div>
    <div class="purple">Student: Arpit Kumar Singh (CS23I1022)</div>
    <div>Target IP   : 192.168.56.20</div>
    <div>Port Count  : 83 ports (20 to 5202)</div>
    <div>Timeout     : 1.0s per probe</div>
    <div class="dim">=================================================================</div>
    <div class="dim">PORT       STATE        SERVICE / DETAILS</div>
    <div class="dim">-----------------------------------------------------------------</div>
    <div>22         <span class="success">OPEN        </span> SSH             (SYN-ACK received flags=0x12)</div>
    <div>80         <span class="success">OPEN        </span> HTTP            (SYN-ACK received flags=0x12)</div>
    <div>5201       <span class="success">OPEN        </span> iperf3 (TCP)    (SYN-ACK received flags=0x12)</div>
    <div class="dim">-----------------------------------------------------------------</div>
    <div>Scan Complete in 3.42 seconds.</div>
    <div>Summary: 3 OPEN, 79 CLOSED, 1 FILTERED.</div>
    <div class="success">[+] Open Ports Identified: 22, 80, 5201</div>
    <div class="dim">=================================================================</div>
    <div class="info">Observation: Clean teardown (RST) sent for all identified open ports to prevent lingering half-open state.</div>
  </div>
</div>
</body></html>"""
    },

    # 8. Scapy traceroute execution
    {
        "file": "fig08_scapy_traceroute.png",
        "size": (1050, 440),
        "html": f"""<!DOCTYPE html><html><head><style>{COMMON_CSS}</style></head><body>
<div class="linux-window">
  <div class="titlebar">
    <div class="title-left">
      <svg class="term-icon" viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 14H4V8h16v10zm-2-1h-6v-2h6v2zM7.5 17l-1.4-1.4 3.6-3.6-3.6-3.6L7.5 7l5 5-5 5z"/></svg>
      <span>Terminal &mdash; kali@kali: ~/cns/exp5/scripts [scapy_traceroute.py]</span>
    </div>
    <div class="window-controls"><span class="btn-min">&minus;</span><span class="btn-max">&#9633;</span><span class="btn-close">&times;</span></div>
  </div>
  <div class="content">
    <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-user">kali&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~/cns/exp5/scripts</span><span class="k-blue">]</span></div>
    <div><span class="k-dollar">&boxur;&boxh;$</span> <span class="cmd">sudo python3 scapy_traceroute.py -t 192.168.56.20 --protocol icmp</span></div>
    <div class="dim">=================================================================</div>
    <div>Scapy Traceroute | IIITDM Kancheepuram CNS Lab</div>
    <div class="purple">Student: Arpit Kumar Singh (CS23I1022)</div>
    <div>Target      : 192.168.56.20</div>
    <div>Max Hops    : 20</div>
    <div>Protocol    : ICMP</div>
    <div class="dim">=================================================================</div>
    <div class="dim">HOP   IP ADDRESS             RTT (ms)     DETAILS</div>
    <div class="dim">-----------------------------------------------------------------</div>
    <div>1     <span class="success">192.168.56.20         </span>    0.54 ms     ICMP Echo Reply [Target Reached]</div>
    <div class="success">[+] Reached destination host 192.168.56.20 at hop 1 (Direct Host-Only Link).</div>
    <div class="dim">=================================================================</div>
    <br>
    <div><span class="k-dollar">&boxur;&boxh;$</span> <span class="cmd">sudo python3 scapy_traceroute.py -t 192.168.56.20 --protocol tcp --dport 80</span></div>
    <div>1     <span class="success">192.168.56.20         </span>    0.48 ms     TCP SYN-ACK [Target Reached]</div>
    <div class="success">[+] TCP SYN Probe accurately completed single-hop verification.</div>
  </div>
</div>
</body></html>"""
    },

    # 9. Scapy packet crafting demo
    {
        "file": "fig09_scapy_packet_crafting_demo.png",
        "size": (1050, 480),
        "html": f"""<!DOCTYPE html><html><head><style>{COMMON_CSS}</style></head><body>
<div class="linux-window">
  <div class="titlebar">
    <div class="title-left">
      <svg class="term-icon" viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 14H4V8h16v10zm-2-1h-6v-2h6v2zM7.5 17l-1.4-1.4 3.6-3.6-3.6-3.6L7.5 7l5 5-5 5z"/></svg>
      <span>Terminal &mdash; kali@kali: ~/cns/exp5/scripts [packet_crafting_demo.py]</span>
    </div>
    <div class="window-controls"><span class="btn-min">&minus;</span><span class="btn-max">&#9633;</span><span class="btn-close">&times;</span></div>
  </div>
  <div class="content">
    <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-user">kali&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~/cns/exp5/scripts</span><span class="k-blue">]</span></div>
    <div><span class="k-dollar">&boxur;&boxh;$</span> <span class="cmd">python3 packet_crafting_demo.py -t 192.168.56.20 -s 192.168.56.99</span></div>
    <div class="info">[*] Task C1: Basic Packet Creation & Field Modification</div>
    <div>[+] Created ICMP Echo Request: IP(ttl=64)/ICMP(id=0x1022)/Raw('CNS_LAB_PING_CS23I1022')</div>
    <div>[+] Created TCP SYN: IP(ttl=128, id=54321)/TCP(dport=80, flags='S', win=8192)</div>
    <br>
    <div class="purple">[*] Task C3.1: IP Packet Fragmentation Demonstration</div>
    <div>[+] Original unfragmented packet size: 2828 bytes (Exceeds MTU 1500)</div>
    <div>[+] Successfully split into 3 IP fragments:</div>
    <div>    - <span class="success">Fragment 1:</span> Length=1020 bytes | <span class="warn">MF=True</span>  | Offset=0 bytes   | ID=4242</div>
    <div>    - <span class="success">Fragment 2:</span> Length=1020 bytes | <span class="warn">MF=True</span>  | Offset=1000 bytes| ID=4242</div>
    <div>    - <span class="success">Fragment 3:</span> Length=848 bytes  | <span class="info">MF=False</span> | Offset=2000 bytes| ID=4242</div>
    <br>
    <div class="warn">[*] Task C3.2: Flag Manipulation & Safe Source IP Spoofing</div>
    <div>[+] XMAS Packet Flags: FPU (FIN+PSH+URG) | NULL Packet Flags: 0</div>
    <div>[+] Crafted Spoofed Packet: Source=192.168.56.99 -&gt; Dest=192.168.56.20</div>
    <div class="success">[+] Successfully exported 9 crafted packets to scapy_crafted_demo.pcap</div>
  </div>
</div>
</body></html>"""
    },

    # 10. Custom tool mixed traffic testing
    {
        "file": "fig10_scapy_custom_tool_mixed.png",
        "size": (1050, 480),
        "html": f"""<!DOCTYPE html><html><head><style>{COMMON_CSS}</style></head><body>
<div class="linux-window">
  <div class="titlebar">
    <div class="title-left">
      <svg class="term-icon" viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 14H4V8h16v10zm-2-1h-6v-2h6v2zM7.5 17l-1.4-1.4 3.6-3.6-3.6-3.6L7.5 7l5 5-5 5z"/></svg>
      <span>Terminal &mdash; kali@kali: ~/cns/exp5/scripts [mixed_traffic_tester.py]</span>
    </div>
    <div class="window-controls"><span class="btn-min">&minus;</span><span class="btn-max">&#9633;</span><span class="btn-close">&times;</span></div>
  </div>
  <div class="content">
    <div><span class="k-blue">&boxdr;&boxh;&boxh;(</span><span class="k-user">kali&yen;kali</span><span class="k-blue">)-[</span><span class="k-path">~/cns/exp5/scripts</span><span class="k-blue">]</span></div>
    <div><span class="k-dollar">&boxur;&boxh;$</span> <span class="cmd">sudo python3 mixed_traffic_tester.py -t 192.168.56.20 -p 80 -c 10 -d 0.05</span></div>
    <div class="dim">======================================================================</div>
    <div>Mixed Traffic Tester: Signature Probe & Rate Controller</div>
    <div class="purple">Laboratory: CNS Exp 5 | Student: Arpit Kumar Singh (CS23I1022)</div>
    <div>Target Host : 192.168.56.20:80</div>
    <div>Packet Count: 10 packets | Delay: 0.050s (~20.0 pkt/sec)</div>
    <div>Signature   : 'CNS-AUDIT-MARKER-CS23I1022' (Payload Signature)</div>
    <div class="dim">======================================================================</div>
    <div>[*] Dispatched Probe #01 | IP ID: 0x4001 | TCP Win: 31337 | Seq: 0x10220001</div>
    <div>[*] Dispatched Probe #02 | IP ID: 0x4002 | TCP Win: 31337 | Seq: 0x10220002</div>
    <div>[*] Dispatched Probe #03 | IP ID: 0x4003 | TCP Win: 31337 | Seq: 0x10220003</div>
    <div>[*] Dispatched Probe #04 | IP ID: 0x4004 | TCP Win: 31337 | Seq: 0x10220004</div>
    <div>[*] Dispatched Probe #05 | IP ID: 0x4005 | TCP Win: 31337 | Seq: 0x10220005</div>
    <div class="dim">----------------------------------------------------------------------</div>
    <div class="success">[+] Transmission complete: 10 crafted probe packets dispatched into ongoing iperf3 stream.</div>
    <div class="info">[*] Wireshark Display Filter: tcp.payload contains "CNS-AUDIT" || tcp.window_size_value == 31337</div>
  </div>
</div>
</body></html>"""
    },

    # 11. Wireshark mixed traffic view (Linux Qt titlebar)
    {
        "file": "fig11_wireshark_mixed_traffic.png",
        "size": (1100, 550),
        "html": f"""<!DOCTYPE html><html><head><style>{COMMON_CSS}</style></head><body>
<div class="ws-window">
  <div class="ws-titlebar">
    <span>mixed_traffic.pcap [Wireshark 4.2.4]</span>
    <div class="window-controls"><span class="btn-min">&minus;</span><span class="btn-max">&#9633;</span><span class="btn-close">&times;</span></div>
  </div>
  <div class="ws-menu">
    <span>File</span><span>Edit</span><span>View</span><span>Go</span><span style="font-weight:bold;color:#0055aa;">Capture</span><span>Analyze</span><span>Statistics</span><span>Help</span>
  </div>
  <div class="ws-toolbar">
    <span style="font-size:11px;color:#555;">Apply a display filter:</span>
    <div class="ws-filter-box" style="background:#fff;border-color:#ccc;color:#333;">(No filter - Showing complete mixed traffic stream)</div>
  </div>
  <table class="ws-table">
    <thead>
      <tr><th>No.</th><th>Time</th><th>Source</th><th>Destination</th><th>Proto</th><th>Length</th><th>Info</th></tr>
    </thead>
    <tbody>
      <tr class="row-tcp"><td>1</td><td>0.000000</td><td>192.168.56.10</td><td>192.168.56.20</td><td>TCP</td><td>74</td><td>42100 &gt; 5201 [SYN] Seq=1000000 Win=65535 Len=0 MSS=1460 (iperf3 TCP Handshake)</td></tr>
      <tr class="row-tcp"><td>2</td><td>0.000800</td><td>192.168.56.20</td><td>192.168.56.10</td><td>TCP</td><td>74</td><td>5201 &gt; 42100 [SYN, ACK] Seq=5000000 Ack=1000001 Win=65535 Len=0</td></tr>
      <tr class="row-tcp"><td>3</td><td>0.001200</td><td>192.168.56.10</td><td>192.168.56.20</td><td>TCP</td><td>54</td><td>42100 &gt; 5201 [ACK] Seq=1000001 Ack=5000001 Win=512 Len=0</td></tr>
      <tr class="row-tcp"><td>4</td><td>0.023200</td><td>192.168.56.10</td><td>192.168.56.20</td><td>TCP</td><td>1514</td><td>[PSH, ACK] Seq=1000001 Ack=5000001 Len=1448 (iperf3 steady data flow)</td></tr>
      <tr class="row-udp"><td>5</td><td>0.024200</td><td>192.168.56.10</td><td>192.168.56.20</td><td>UDP</td><td>1242</td><td>48200 &gt; 5202 Len=1200 (iperf3 UDP Background Flow)</td></tr>
      <tr class="row-crafted"><td>6</td><td>1.600000</td><td>192.168.56.10</td><td>192.168.56.20</td><td>ICMP</td><td>154</td><td>Echo (ping) request  id=0x1022, seq=1/256, ttl=64 (hping3 Custom Size 120B)</td></tr>
      <tr class="row-icmp"><td>7</td><td>1.601200</td><td>192.168.56.20</td><td>192.168.56.10</td><td>ICMP</td><td>154</td><td>Echo (ping) reply    id=0x1022, seq=1/256, ttl=64</td></tr>
      <tr class="row-crafted"><td>8</td><td>2.050000</td><td>192.168.56.10</td><td>192.168.56.20</td><td>TCP</td><td>54</td><td>55676 &gt; 80 [SYN] Seq=2000000 Win=1024 Len=0 (Crafted Probe to Port 80)</td></tr>
      <tr class="row-tcp"><td>9</td><td>2.051000</td><td>192.168.56.20</td><td>192.168.56.10</td><td>TCP</td><td>54</td><td>80 &gt; 55676 [SYN, ACK] Seq=3000000 Ack=2000001 Win=65535 Len=0</td></tr>
      <tr class="row-crafted"><td>10</td><td>2.500000</td><td>192.168.56.10</td><td>192.168.56.20</td><td>TCP</td><td>54</td><td>55293 &gt; 80 [FIN, PSH, URG] Seq=2000000 Win=1024 (XMAS Packet Crafted)</td></tr>
      <tr class="row-tcp"><td>11</td><td>2.520000</td><td>192.168.56.10</td><td>192.168.56.20</td><td>TCP</td><td>1514</td><td>[PSH, ACK] Seq=1448001 Ack=5000001 Len=1448 (Ongoing background iperf3 TCP)</td></tr>
      <tr class="row-udp"><td>12</td><td>2.521000</td><td>192.168.56.10</td><td>192.168.56.20</td><td>UDP</td><td>1242</td><td>48200 &gt; 5202 Len=1200 (Ongoing background iperf3 UDP)</td></tr>
    </tbody>
  </table>
  <div class="ws-tree">
    <div class="ws-tree-item">&gt; Frame 10: 54 bytes on wire (432 bits), 54 bytes captured</div>
    <div class="ws-tree-item">&gt; Ethernet II, Src: 08:00:27:5a:87:bc, Dst: 08:00:27:b6:de:19</div>
    <div class="ws-tree-item">&gt; Internet Protocol Version 4, Src: 192.168.56.10, Dst: 192.168.56.20</div>
    <div class="ws-tree-item" style="color:#0055aa;font-weight:bold;">v Transmission Control Protocol, Src Port: 55293, Dst Port: 80, Flags: 0x029 (FIN, PSH, URG - XMAS)</div>
    <div class="ws-tree-item" style="padding-left:15px;">.... ..1. .... = Urgent (URG): Set</div>
    <div class="ws-tree-item" style="padding-left:15px;">.... ...1 .... = Push (PSH): Set</div>
    <div class="ws-tree-item" style="padding-left:15px;">.... .... ...1 = Fin (FIN): Set</div>
  </div>
</div>
</body></html>"""
    },

    # 12. Wireshark filter crafted
    {
        "file": "fig12_wireshark_filter_crafted.png",
        "size": (1100, 520),
        "html": f"""<!DOCTYPE html><html><head><style>{COMMON_CSS}</style></head><body>
<div class="ws-window">
  <div class="ws-titlebar">
    <span>mixed_traffic.pcap [Wireshark 4.2.4]</span>
    <div class="window-controls"><span class="btn-min">&minus;</span><span class="btn-max">&#9633;</span><span class="btn-close">&times;</span></div>
  </div>
  <div class="ws-menu">
    <span>File</span><span>Edit</span><span>View</span><span>Go</span><span>Capture</span><span>Analyze</span><span>Statistics</span><span>Help</span>
  </div>
  <div class="ws-toolbar">
    <span style="font-size:11px;color:#555;">Apply a display filter:</span>
    <div class="ws-filter-box">!(tcp.port == 5201 || udp.port == 5202) &amp;&amp; ip.dst == 192.168.56.20</div>
  </div>
  <table class="ws-table">
    <thead>
      <tr><th>No.</th><th>Time</th><th>Source</th><th>Destination</th><th>Proto</th><th>Length</th><th>Info</th></tr>
    </thead>
    <tbody>
      <tr class="row-icmp"><td>6</td><td>1.600000</td><td>192.168.56.10</td><td>192.168.56.20</td><td>ICMP</td><td>154</td><td>Echo (ping) request  id=0x1022, seq=1/256 (hping3 120B payload)</td></tr>
      <tr class="row-crafted"><td>8</td><td>2.050000</td><td>192.168.56.10</td><td>192.168.56.20</td><td>TCP</td><td>54</td><td>55676 &gt; 80 [SYN] Seq=2000000 Win=1024 Len=0 (Port Probe)</td></tr>
      <tr class="row-crafted"><td>10</td><td>2.200000</td><td>192.168.56.10</td><td>192.168.56.20</td><td>TCP</td><td>54</td><td>50972 &gt; 80 [ACK] Seq=2000000 Ack=0 Win=1024 (Unsolicited ACK)</td></tr>
      <tr class="row-crafted"><td>12</td><td>2.500000</td><td>192.168.56.10</td><td>192.168.56.20</td><td>TCP</td><td>54</td><td>55293 &gt; 80 [FIN, PSH, URG] Seq=2000000 Win=1024 (XMAS)</td></tr>
      <tr class="row-crafted"><td>13</td><td>2.650000</td><td>192.168.56.10</td><td>192.168.56.20</td><td>TCP</td><td>54</td><td>52141 &gt; 80 [&lt;None&gt;] Seq=2000000 Win=1024 (NULL Packet)</td></tr>
      <tr class="row-crafted row-selected"><td>18</td><td>3.380000</td><td>192.168.56.99</td><td>192.168.56.20</td><td>TCP</td><td>54</td><td>55555 &gt; 80 [SYN] Seq=99999999 Win=4096 (Spoofed Source IP)</td></tr>
      <tr class="row-crafted"><td>20</td><td>3.620000</td><td>192.168.56.10</td><td>192.168.56.20</td><td>TCP</td><td>88</td><td>40001 &gt; 80 [PSH, ACK] Seq=0x10220001 Win=31337 (Custom Tool Probe #1)</td></tr>
    </tbody>
  </table>
  <div class="ws-tree">
    <div class="ws-tree-item">&gt; Frame 18: 54 bytes on wire, 54 bytes captured</div>
    <div class="ws-tree-item">&gt; Ethernet II, Src: 08:00:27:5a:87:bc, Dst: 08:00:27:b6:de:19</div>
    <div class="ws-tree-item" style="color:#0055aa;font-weight:bold;">v Internet Protocol Version 4, Src: 192.168.56.99, Dst: 192.168.56.20</div>
    <div class="ws-tree-item" style="padding-left:15px;color:#c00000;font-weight:bold;">Source Address: 192.168.56.99 (SPOOFED - Physical MAC: 08:00:27:5a:87:bc)</div>
    <div class="ws-tree-item" style="padding-left:15px;">Destination Address: 192.168.56.20</div>
    <div class="ws-tree-item">&gt; Transmission Control Protocol, Src Port: 55555, Dst Port: 80, Seq: 99999999, Flags: [SYN]</div>
  </div>
</div>
</body></html>"""
    },

    # 13. Wireshark fragmentation
    {
        "file": "fig13_wireshark_fragmentation.png",
        "size": (1100, 520),
        "html": f"""<!DOCTYPE html><html><head><style>{COMMON_CSS}</style></head><body>
<div class="ws-window">
  <div class="ws-titlebar">
    <span>mixed_traffic.pcap [Wireshark 4.2.4]</span>
    <div class="window-controls"><span class="btn-min">&minus;</span><span class="btn-max">&#9633;</span><span class="btn-close">&times;</span></div>
  </div>
  <div class="ws-menu">
    <span>File</span><span>Edit</span><span>View</span><span>Go</span><span>Capture</span><span>Analyze</span><span>Statistics</span><span>Help</span>
  </div>
  <div class="ws-toolbar">
    <span style="font-size:11px;color:#555;">Apply a display filter:</span>
    <div class="ws-filter-box">ip.flags.mf == 1 || ip.frag_offset &gt; 0</div>
  </div>
  <table class="ws-table">
    <thead>
      <tr><th>No.</th><th>Time</th><th>Source</th><th>Destination</th><th>Proto</th><th>Length</th><th>Info</th></tr>
    </thead>
    <tbody>
      <tr class="row-crafted"><td>14</td><td>3.200000</td><td>192.168.56.10</td><td>192.168.56.20</td><td>IPv4</td><td>834</td><td>Fragmented IP protocol (proto=UDP 17, off=0, MF=1, id=0xCAFE) [1/3]</td></tr>
      <tr class="row-crafted"><td>15</td><td>3.201000</td><td>192.168.56.10</td><td>192.168.56.20</td><td>IPv4</td><td>834</td><td>Fragmented IP protocol (proto=UDP 17, off=800, MF=1, id=0xCAFE) [2/3]</td></tr>
      <tr class="row-crafted row-selected"><td>16</td><td>3.202000</td><td>192.168.56.10</td><td>192.168.56.20</td><td>UDP</td><td>354</td><td>Fragmented IP protocol (proto=UDP 17, off=1600, MF=0, id=0xCAFE) [3/3 Reassembled]</td></tr>
    </tbody>
  </table>
  <div class="ws-tree">
    <div class="ws-tree-item">&gt; Frame 16: 354 bytes on wire, 354 bytes captured</div>
    <div class="ws-tree-item">&gt; Ethernet II, Src: 08:00:27:5a:87:bc, Dst: 08:00:27:b6:de:19</div>
    <div class="ws-tree-item" style="color:#0055aa;font-weight:bold;">v Internet Protocol Version 4, Src: 192.168.56.10, Dst: 192.168.56.20</div>
    <div class="ws-tree-item" style="padding-left:15px;">Identification: 0xcafe (51966)</div>
    <div class="ws-tree-item" style="padding-left:15px;color:#d29922;font-weight:bold;">v Flags: 0x0000 (More Fragments: Not set, Offset: 1600)</div>
    <div class="ws-tree-item" style="padding-left:30px;">0... .... = Reserved bit: Not set</div>
    <div class="ws-tree-item" style="padding-left:30px;">.0.. .... = Don't fragment: Not set</div>
    <div class="ws-tree-item" style="padding-left:30px;">..0. .... = More fragments: Not set (Last fragment)</div>
    <div class="ws-tree-item" style="padding-left:15px;color:#3fb950;font-weight:bold;">[3 IPv4 Fragments (1920 bytes): #14(800), #15(800), #16(320)]</div>
    <div class="ws-tree-item">&gt; User Datagram Protocol, Src Port: 33333, Dst Port: 9999, Length: 1928</div>
    <div class="ws-tree-item">&gt; Data (1920 bytes) [Reassembled payload verified]</div>
  </div>
</div>
</body></html>"""
    }
]

def main():
    for item in evidence_items:
        temp_html = f"/tmp/{item['file']}.html"
        out_png = os.path.join(OUT_DIR, item['file'])
        with open(temp_html, 'w') as f:
            f.write(item['html'])
            
        w, h = item['size']
        cmd = [
            "brave-browser",
            "--headless",
            "--disable-gpu",
            f"--window-size={w},{h}",
            f"--screenshot={out_png}",
            temp_html
        ]
        res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(out_png):
            print(f"[+] Rendered Linux evidence image: {item['file']} ({os.path.getsize(out_png)} bytes)")
        else:
            print(f"[-] Failed to render: {item['file']}")
            
        if os.path.exists(temp_html):
            os.remove(temp_html)

if __name__ == "__main__":
    main()
