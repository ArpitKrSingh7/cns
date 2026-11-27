# Exp 6 execution runbook

Use these steps only on the two VMs attached to the isolated host-only `192.168.56.0/24` network. The current handout assigns Kali `192.168.56.20` and Ubuntu `192.168.56.10`; those roles differ from Exp 5. Keep the VM console open while changing firewall policy. Do not run these firewall commands on the host laptop.

## 1. Internet phase, then isolate

Attach the temporary NAT adapter. Finish every download and installation before detaching it.

On the Ubuntu target:

```sh
sudo apt update
sudo apt install -y openssh-server nginx ufw nftables tcpdump \
  build-essential cmake git autoconf automake libtool pkg-config bison flex \
  libdumbnet-dev libhwloc-dev libluajit-5.1-dev libssl-dev libpcap-dev \
  libpcre2-dev zlib1g-dev liblzma-dev libsqlite3-dev uuid-dev libunwind-dev

mkdir -p "$HOME/snort-source" && cd "$HOME/snort-source"
curl -fL https://www.snort.org/downloads/snort/libdaq-3.0.29.tar.gz -o libdaq-3.0.29.tar.gz
curl -fL https://www.snort.org/downloads/snort/snort3-3.13.2.0.tar.gz -o snort3-3.13.2.0.tar.gz
curl -fL https://www.snort.org/downloads/community/snort3-community-rules.tar.gz \
  -o snort3-community-rules.tar.gz

tar -xzf libdaq-3.0.29.tar.gz
cd libdaq-3.0.29
./bootstrap
./configure --prefix=/usr/local
make -j"$(nproc)"
sudo make install
sudo ldconfig

cd "$HOME/snort-source"
tar -xzf snort3-3.13.2.0.tar.gz
cd snort3-3.13.2.0
./configure_cmake.sh --prefix=/usr/local
cd build
make -j"$(nproc)"
sudo make install
sudo ldconfig

sudo mkdir -p /usr/local/etc/snort/rules/community
sudo tar -xzf "$HOME/snort-source/snort3-community-rules.tar.gz" \
  -C /usr/local/etc/snort/rules/community
sudo find /usr/local/etc/snort/rules/community -name 'snort3-community.rules' -print
snort -V
```

On Kali:

```sh
sudo apt update
sudo apt install -y hping3 nmap curl
hping3 --version
```

Before testing, verify the extracted rules file exists and record the output of `snort -V`, `ls` on the rules directory, and `hping3 --version`. Then remove the temporary NAT adapter from both VMs. Confirm both VM addresses and the target's interface with `ip -br addr`.

## 2. UFW phase (Ubuntu target only)

Run from the Ubuntu VM console. These commands replace the UFW policy on the target VM. Configure rules before enabling UFW.

```sh
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw limit from 192.168.56.0/24 to any port 22 proto tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw logging low
sudo ufw --force enable
sudo ufw status verbose
sudo ufw status numbered
```

Temporarily exclude the attacker `.20` by replacing the SSH source with a different lab host address, then restore it:

```sh
sudo ufw delete limit from 192.168.56.0/24 to any port 22 proto tcp
sudo ufw limit from 192.168.56.21/32 to any port 22 proto tcp
# From Kali, an SSH connection to 192.168.56.10 should now be denied.
sudo ufw delete limit from 192.168.56.21/32 to any port 22 proto tcp
sudo ufw limit from 192.168.56.0/24 to any port 22 proto tcp
```

Demonstrate rule editing and numbered deletion by temporarily replacing the SSH rule. Read the live numbers before deleting; they change as rules are added or removed.

```sh
sudo ufw status numbered
sudo ufw delete <SSH-rule-number>
sudo ufw insert 1 limit from 192.168.56.0/24 to any port 22 proto tcp
sudo ufw status numbered
```

Keep the final SSH/HTTP/HTTPS rules in place. `ufw limit` denies new connections when one source initiates six or more within 30 seconds; generate a small bounded sequence to demonstrate it. From Kali:

```sh
for n in 1 2 3 4 5 6 7 8; do
  ssh -o BatchMode=yes -o ConnectTimeout=2 -o ConnectionAttempts=1 \
    exp6-test@192.168.56.10 exit >/dev/null 2>&1 || true
  sleep 1
done
```

Also run a small port scan and a bounded SYN probe from Kali, then inspect UFW status/logs on Ubuntu:

```sh
sudo nmap -n -Pn -sS -p 22,80,443,4444 --reason 192.168.56.10
sudo hping3 -S -p 4444 -c 8 -i u500000 192.168.56.10
```

```sh
sudo journalctl -k --since '5 minutes ago' | grep -E 'UFW|BLOCK' | tail -30
sudo ufw status numbered
```

## 3. nftables phase (Ubuntu target only)

First disable UFW inside Ubuntu, save and inspect the current rules, and identify only rules that conflict with the lab policy. Do not flush the full ruleset. Do not touch host-laptop firewall settings.

```sh
sudo ufw disable
sudo nft list ruleset | tee "$HOME/nft-before-exp6.txt"
```

Copy this folder's `nftables.conf` to `/etc/nftables.conf`. If an `inet filter` table already exists, inspect its owner and rules before replacing anything; delete/recreate only a table you have confirmed is the previous lab table. The config file defines an `inet filter` table with input/forward drop policies and output accept policy.

```sh
sudo install -m 0644 nftables.conf /etc/nftables.conf
sudo nft -c -f /etc/nftables.conf
sudo nft -f /etc/nftables.conf
sudo systemctl enable --now nftables
sudo nft -a list ruleset
```

From Kali, run the bounded tests and inspect counters and the target kernel log:

```sh
nmap -n -Pn -sS -p 22,80,443,4444 --reason 192.168.56.10
sudo hping3 -S -p 22 -c 10 -i u500000 192.168.56.10
```

```sh
sudo nft -a list chain inet filter input
sudo journalctl -k --since '5 minutes ago' | grep 'nft-lab-drop:' | tail -30
```

The SSH `limit rate 6/minute burst 5 packets` is one aggregate token bucket on this rule, shared by matching lab-subnet SSH SYNs. The counters next to the accept/drop rules are the evidence to record.

To demonstrate insertion and deletion, first record the handles. Replace `<DROP_HANDLE>` with the live handle shown by `nft -a list chain`:

```sh
sudo nft insert rule inet filter input position <DROP_HANDLE> \
  ip saddr 192.168.56.20 tcp dport 4444 counter drop comment "temporary Exp6 edit"
sudo nft -a list chain inet filter input
sudo nft delete rule inet filter input handle <NEW_RULE_HANDLE>
sudo nft -a list chain inet filter input
```

## 4. Snort 3 (Ubuntu target only)

Find the target's host-only interface using `ip -br addr`; substitute its actual name for `IFACE` below. Snort 3's live packet modes are passive by default.

```sh
sudo snort -i IFACE -v -n 50
sudo mkdir -p /var/log/snort
sudo snort -i IFACE -L pcap -n 100 -l /var/log/snort
sudo ls -l /var/log/snort
```

Edit `/usr/local/etc/snort/snort.lua` near its network defaults and detection section. Preserve the rest of the shipped config:

```lua
HOME_NET = '192.168.56.10'
EXTERNAL_NET = '!' .. HOME_NET
```

Add `local.rules` at `/usr/local/etc/snort/rules/local.rules`. In the existing `ips` table, preserve any existing settings and add both rule includes:

```lua
ips =
{
    enable_builtin_rules = true,
    variables = default_variables,
    rules = [[
        include /usr/local/etc/snort/rules/local.rules
        include /usr/local/etc/snort/rules/community/snort3-community.rules
    ]]
}
```

If `find` reported a different community-rule path, use that path. Validate the custom file first, then the community file too:

```sh
sudo snort -T -c /usr/local/etc/snort/snort.lua
sudo snort -c /usr/local/etc/snort/snort.lua -i IFACE -A alert_fast -q \
  2>&1 | tee "$HOME/snort-exp6-alerts.txt"
```

While Snort is running, send each test from Kali. Use a 20-port SYN scan to exceed the custom rule threshold without sweeping the full port range:

```sh
ping -c 4 192.168.56.10
sudo nmap -n -Pn -sS -p 1-20 --max-rate 4 --reason 192.168.56.10
ssh -o BatchMode=yes -o ConnectTimeout=3 -o ConnectionAttempts=1 \
  exp6-test@192.168.56.10 exit
curl --path-as-is -i http://192.168.56.10/../../etc/passwd
```

Check alerts/counters and preserve screenshots of the real terminal output. Do not substitute expected output text for captured evidence.

## 5. Firewall + IDS interaction

Leave nftables enabled and Snort running passively. Wait at least 60 seconds after the last SSH rate-limit probe so the aggregate nftables token bucket can refill. Repeat only the three requested tests from Kali: `ping -c 4`, one SSH attempt, and the HTTP traversal request. Compare nftables counters/logs with Snort alerts. Expected policy behavior is shown in the report; record the observed values from the VMs before final submission.
