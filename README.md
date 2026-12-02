# VPN Management System

## Overview

This project was developed for COMP 2100 Network Programming at Wentworth Institute of Technology. The goal was to implement a secure VPN tunnel using WireGuard and develop a Python-based application to manage and monitor the VPN server.

## Technologies Used

- Python
- WireGuard
- Ubuntu Server
- VirtualBox
- Wireshark
- TCPDump
- SSH

## Features

- Start and stop the VPN server
- View VPN status
- Monitor peer handshakes
- Track network traffic
- Add and remove VPN clients
- Validate public keys and IP addresses
- Prevent duplicate IP assignments
- Save peer configurations
- Log administrative activity

## Network Configuration

| Component | IP Address |
|---|---|
| Mac host | 192.168.56.1 |
| Ubuntu server | 192.168.56.2 |
| VPN server | 10.8.0.1 |
| VPN client | 10.8.0.2 |

WireGuard communicates over UDP port 51820.

## Running the Application

On the Ubuntu server, run:

```bash
cd ~/vpn-manager
python3 vpn_manager.py
```

The application provides an interactive menu for managing the WireGuard interface and its registered peers.

## Testing Results

All 12 planned functionality tests passed.

A connectivity test was performed by sending 20 ICMP packets through the VPN tunnel.

- Packets transmitted: 20
- Packets received: 20
- Packet loss: 0%
- Average round-trip latency: 3.772 ms

## Packet Analysis

TCPDump and Wireshark were used to analyze encrypted UDP traffic on the underlying network interface and decrypted ICMP traffic on the WireGuard interface.

This demonstrates how WireGuard encrypts and encapsulates network traffic before transmitting it between peers.

## Limitations

The current implementation uses a local host-only network and split tunneling. It does not route general internet traffic through the VPN server.

## Author

Edward Marchese

Wentworth Institute of Technology

COMP 2100 - Network Programming

## Installation and Setup

### Ubuntu Server

Install the required packages:

    sudo apt update
    sudo apt install wireguard-tools python3 tcpdump

### macOS Client

Install WireGuard using Homebrew:

    brew install wireguard-tools wireguard-go

### Configuration

Example configuration files are provided in the configs directory.

Generate separate key pairs for the server and client:

    umask 077
    wg genkey | tee private.key | wg pubkey > public.key

Replace the placeholder keys in the example configurations.

Save the server configuration to /etc/wireguard/wg0.conf
and the macOS client configuration to
/opt/homebrew/etc/wireguard/wg0.conf.

Restrict configuration file permissions to 600.

Start the server first, then the client:

    sudo wg-quick up wg0

Test connectivity from the client:

    ping -c 20 10.8.0.1

## Additional Testing

A second 20-packet connectivity test resulted in:

- Packet loss: 0%
- Average round-trip latency: 3.414 ms

## Screenshots

### VPN Management Application
![Peer Monitor](screenshots/peer_monitor.png)

### Encrypted Network Traffic
![Encrypted Traffic](screenshots/encrypted.png)

### Decrypted Network Traffic
![Decrypted Traffic](screenshots/decrypted.png)

### Connectivity Testing
![Connectivity Test](screenshots/connectivity_test.png)

## Future Improvements

- Support remote and mobile clients
- Test multiple simultaneous VPN connections
- Develop a graphical management interface
- Perform additional network performance testing

