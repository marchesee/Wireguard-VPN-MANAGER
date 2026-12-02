import subprocess
import time
import logging
import base64
import ipaddress

logging.basicConfig(
    filename="vpn_activity.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# Execute a system command and handle errors.
def run_command(command):
    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        print(result.stdout)
        return True
    else:
        print("Error:", result.stderr.strip())
        logging.error("Command failed: %s", command[0:3])
        return False


# Check if the WireGuard interface is active.
def is_running():
    result = subprocess.run(
        ["sudo", "wg", "show", "interfaces"],
        capture_output=True,
        text=True,
        check=True
    )
    return "wg0" in result.stdout.split()


# Start the VPN interface.
def start_vpn():
    if is_running():
        print("VPN is already running.")
    elif run_command(["sudo", "wg-quick", "up", "wg0"]):
        print("VPN started successfully.")
        logging.info("VPN started")


# Shut down the VPN interface.
def stop_vpn():
    if not is_running():
        print("VPN is already stopped.")
    elif run_command(["sudo", "wg-quick", "down", "wg0"]):
        print("VPN stopped successfully.")
        logging.info("VPN stopped")


# Display the current WireGuard configuration and status.
def view_status():
    run_command(["sudo", "wg", "show", "wg0"])


# Check peer activity using handshake timestamps.
def monitor_peers():
    logging.info("Peer monitor requested")
    if not is_running():
        print("VPN is not running.")
        return

    result = subprocess.run(
        ["sudo", "wg", "show", "wg0", "latest-handshakes"],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print("Error retrieving peers.")
        return

    print("\n===== PEER MONITOR =====")

    peers = result.stdout.strip().splitlines()

    for peer in peers:
        public_key, timestamp = peer.split()
        timestamp = int(timestamp)

        print("\nPeer:", public_key)

        if timestamp == 0:
            print("Status: No handshake")
        else:
            elapsed = max(0, int(time.time()) - timestamp)

            if elapsed < 180:
                print("Status: Recently active")
            else:
                print("Status: Inactive or idle")

            print("Last handshake:", elapsed, "seconds ago")

    print("\nTotal registered peers:", len(peers))



# Display data sent and received by each peer.
def monitor_traffic():
    logging.info("Traffic statistics requested")
    if not is_running():
        print("VPN is not running.")
        return

    result = subprocess.run(
        ["sudo", "wg", "show", "wg0", "transfer"],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print("Error retrieving traffic statistics.")
        return

    total_received = 0
    total_sent = 0

    print("\n===== TRAFFIC STATISTICS =====")

    for peer in result.stdout.splitlines():
        public_key, received, sent = peer.split()

        received = int(received)
        sent = int(sent)

        total_received += received
        total_sent += sent

        print("\nPeer:", public_key)
        print(f"Received: {received / 1024:.2f} KiB")
        print(f"Sent: {sent / 1024:.2f} KiB")

    print(f"\nTotal received: {total_received / 1024:.2f} KiB")
    print(f"Total sent: {total_sent / 1024:.2f} KiB")



# Validate and register a new VPN client.
def add_peer():
    if not is_running():
        print("VPN is not running.")
        return

    public_key = input("Enter client public key: ").strip()
    address = input("Enter client VPN IP: ").strip()

    try:
        decoded = base64.b64decode(public_key, validate=True)
        if len(decoded) != 32:
            raise ValueError()
    except ValueError:
        print("Invalid public key.")
        return

    try:
        ip = ipaddress.IPv4Address(address)
        network = ipaddress.IPv4Network("10.8.0.0/24")

        if ip not in network or ip in [
            network.network_address,
            network.broadcast_address,
            ipaddress.IPv4Address("10.8.0.1")
        ]:
            raise ValueError()
    except ValueError:
        print("Invalid client IP address.")
        return

    result = subprocess.run(
        ["sudo", "wg", "show", "wg0", "allowed-ips"],
        capture_output=True,
        text=True,
        check=True
    )

    for line in result.stdout.splitlines():
        fields = line.split()

        if fields[0] == public_key:
            print("Peer already exists.")
            return

        for existing in fields[1:]:
            if existing != "(none)" and ip in ipaddress.ip_network(existing):
                print("IP address already assigned.")
                return

    if run_command([
        "sudo", "wg", "set", "wg0",
        "peer", public_key,
        "allowed-ips", address + "/32"
    ]):
        if run_command(["sudo", "wg-quick", "save", "wg0"]):
            print("Peer added and saved successfully.")
            logging.info("Peer added: %s - %s", public_key, address)
        else:
            print("Peer added temporarily, but saving failed.")


# Remove a registered client and save the configuration.
def remove_peer():
    if not is_running():
        print("VPN is not running.")
        return

    result = subprocess.run(
        ["sudo", "wg", "show", "wg0", "peers"],
        capture_output=True,
        text=True,
        check=True
    )

    peers = result.stdout.split()

    print("Registered peers:")
    for peer in peers:
        print(peer)

    public_key = input("Enter public key to remove: ").strip()

    if public_key not in peers:
        print("Peer not found.")
        return

    confirm = input("Confirm removal (yes/no): ")

    if confirm.lower() != "yes":
        print("Removal cancelled.")
        return

    if run_command([
        "sudo", "wg", "set", "wg0",
        "peer", public_key, "remove"
    ]):
        if run_command(["sudo", "wg-quick", "save", "wg0"]):
            print("Peer removed and configuration saved.")
            logging.info("Peer removed: %s", public_key)
        else:
            print("Peer removed temporarily, but saving failed.")


# Display the management menu and handle user input.
def main():
    while True:
        print("\n===== VPN MANAGEMENT SYSTEM =====")
        print("1. Start VPN")
        print("2. Stop VPN")
        print("3. View VPN status")
        print("4. Monitor peers")
        print("5. Traffic statistics")
        print("6. Add peer")
        print("7. Remove peer")
        print("8. Exit")

        choice = input("Enter your choice: ")

        try:
            if choice == "1":
                start_vpn()
            elif choice == "2":
                stop_vpn()
            elif choice == "3":
                view_status()
            elif choice == "4":
                monitor_peers()
            elif choice == "5":
                monitor_traffic()
            elif choice == "6":
                add_peer()
            elif choice == "7":
                remove_peer()
            elif choice == "8":
                break
            else:
                print("Invalid choice.")
        except subprocess.CalledProcessError:
            print("Error checking VPN state.")


if __name__ == "__main__":
    main()
