# Direct Ethernet Connection (Laptop ↔ Pi)

Setup for **direct Ethernet cable** connection between laptop and Pi, with laptop sharing internet.

---

## Option 1: Windows Internet Connection Sharing (ICS) - RECOMMENDED

This allows Pi to get internet through laptop's WiFi while connected via Ethernet.

### On Windows Laptop:

#### Step 1: Enable Internet Connection Sharing
1. **Open Network Connections**:
   - Press `Win + R`
   - Type: `ncpa.cpl`
   - Press Enter

2. **Find your WiFi adapter** (the one with internet)
   - Right-click → **Properties**
   - Go to **Sharing** tab
   - ✅ Check "Allow other network users to connect through this computer's Internet connection"
   - In dropdown, select your **Ethernet adapter** (the one connected to Pi)
   - Click **OK**

3. **Your Ethernet adapter will get IP**: `192.168.137.1`

#### Step 2: Configure Ethernet Adapter
1. Right-click **Ethernet adapter** → **Properties**
2. Select **Internet Protocol Version 4 (TCP/IPv4)**
3. Click **Properties**
4. Should now show:
   - IP: `192.168.137.1`
   - Subnet: `255.255.255.0`
5. Click **OK**

### On Raspberry Pi:

#### Step 1: Configure Static IP for Ethernet
```bash
sudo nano /etc/netplan/50-cloud-init.yaml
```

Add/modify:
```yaml
network:
  version: 2
  ethernets:
    eth0:
      dhcp4: no
      addresses:
        - 192.168.137.100/24  # Pi's IP on direct connection
      routes:
        - to: default
          via: 192.168.137.1  # Laptop's IP
      nameservers:
        addresses: [8.8.8.8, 8.8.4.4]
  wifis:
    wlan0:
      dhcp4: yes
      optional: true
      access-points:
        "YourWiFiName":
          password: "YourWiFiPassword"
```

#### Step 2: Apply Configuration
```bash
sudo netplan apply
```

#### Step 3: Verify Connection
```bash
# Check Ethernet IP
ip addr show eth0
# Should show: 192.168.137.100

# Test connection to laptop
ping 192.168.137.1

# Test internet (through laptop)
ping 8.8.8.8
```

### On Laptop App:
- Set Pi IP: **192.168.137.100**
- This IP will always be the same when connected via Ethernet!

---

## Option 2: Link-Local (Automatic) - SIMPLER

Uses automatic link-local addressing (169.254.x.x). No configuration needed!

### On Windows Laptop:
1. **Disable Internet Connection Sharing** (if enabled)
2. Set Ethernet adapter to **Obtain IP automatically**
3. Connect Ethernet cable to Pi
4. Wait 30 seconds
5. Check IP: `ipconfig`
   - Should get: `169.254.x.x`

### On Raspberry Pi:
```bash
sudo nano /etc/netplan/50-cloud-init.yaml
```

Configure:
```yaml
network:
  version: 2
  ethernets:
    eth0:
      dhcp4: yes
      dhcp4-overrides:
        use-routes: false  # Don't use as default route
      link-local: [ipv4]
  wifis:
    wlan0:
      dhcp4: yes
      access-points:
        "YourWiFiName":
          password: "YourWiFiPassword"
```

Apply:
```bash
sudo netplan apply
```

Check Pi's Ethernet IP:
```bash
ip addr show eth0 | grep "inet "
```

Note the `169.254.x.x` IP and use it in laptop app.

**Note**: Pi will use WiFi for internet, Ethernet only for laptop communication.

---

## Option 3: Static IPs (No Internet Sharing) - FASTEST

Direct connection with static IPs. Pi uses WiFi for internet.

### On Windows Laptop:
1. Open Network Connections (`ncpa.cpl`)
2. Right-click **Ethernet** → **Properties**
3. Select **Internet Protocol Version 4 (TCP/IPv4)**
4. Select **Use the following IP address**:
   - IP: `10.0.0.1`
   - Subnet: `255.255.255.0`
   - Gateway: (leave blank)
5. Click **OK**

### On Raspberry Pi:
```bash
sudo nano /etc/netplan/50-cloud-init.yaml
```

Configure:
```yaml
network:
  version: 2
  ethernets:
    eth0:
      dhcp4: no
      addresses:
        - 10.0.0.100/24
      # No gateway - use WiFi for internet
  wifis:
    wlan0:
      dhcp4: yes
      access-points:
        "YourWiFiName":
          password: "YourWiFiPassword"
```

Apply:
```bash
sudo netplan apply
```

### Test:
```bash
# From Pi, ping laptop
ping 10.0.0.1

# From laptop, ping Pi
ping 10.0.0.100
```

### On Laptop App:
- Set Pi IP: **10.0.0.100**

---

## Recommended Setup: Option 1 (ICS)

**Why?**
- ✅ Pi gets internet through laptop
- ✅ Fixed IP (192.168.137.100)
- ✅ Easy to remember
- ✅ Works automatically when connected
- ✅ No need for WiFi on Pi (optional)

**Setup Summary**:
1. Laptop: Enable ICS on WiFi → share to Ethernet
2. Pi: Set static IP `192.168.137.100` with gateway `192.168.137.1`
3. Laptop app: Use IP `192.168.137.100`

---

## Troubleshooting

### Ethernet not getting IP on Pi
```bash
# Check cable is connected
ip link show eth0
# Should show: state UP

# Check netplan config
sudo netplan --debug apply

# Restart networking
sudo systemctl restart systemd-networkd
```

### Can't ping laptop from Pi
```bash
# Check laptop's Ethernet IP
# On Windows: ipconfig

# Check Pi's Ethernet IP
ip addr show eth0

# Check routing
ip route
```

### Pi has Ethernet IP but no internet
```bash
# Check default route
ip route | grep default

# Should use WiFi (wlan0) for internet
# Ethernet (eth0) only for laptop communication
```

### Windows ICS not working
1. Disable and re-enable ICS
2. Restart both adapters
3. Reboot laptop
4. Check Windows Firewall isn't blocking

---

## Quick Test Script

Save as `test_ethernet.sh` on Pi:
```bash
#!/bin/bash
echo "=== Ethernet Connection Test ==="
echo ""
echo "Ethernet Status:"
ip link show eth0
echo ""
echo "Ethernet IP:"
ip addr show eth0 | grep "inet "
echo ""
echo "Ping Laptop (192.168.137.1):"
ping -c 3 192.168.137.1
echo ""
echo "Ping Internet (8.8.8.8):"
ping -c 3 8.8.8.8
echo ""
echo "=== Test Complete ==="
```

---

## Which Option Should You Use?

### For Development (Now):
**Option 1 (ICS)** - Best balance of features
- Pi gets internet through laptop
- Fixed IP address
- Easy setup

### For Field Use (Later):
**Option 3 (Static IPs)** - Fastest, most reliable
- No dependency on laptop's WiFi
- Lowest latency
- Most stable

### For Quick Testing:
**Option 2 (Link-Local)** - Zero configuration
- Just plug and play
- IP changes each time
- Good for quick tests

---

## My Recommendation

Use **Option 1 (ICS)** with these settings:

**Laptop Ethernet**: `192.168.137.1`  
**Pi Ethernet**: `192.168.137.100`  
**Laptop App Setting**: `192.168.137.100`

This gives you:
- ✅ Direct, fast connection
- ✅ Pi can download packages through laptop
- ✅ Fixed IP (easy to remember)
- ✅ Works every time you connect

---

## After Setup

Once configured, every time you:
1. Connect Ethernet cable between laptop and Pi
2. Pi automatically gets `192.168.137.100`
3. Laptop app connects to `192.168.137.100`
4. Everything works! 🚀

No need to check IPs or reconfigure!
