import os
import json
import secrets
import subprocess
import urllib.request
import urllib.parse
import sys

PORT = 8443
SNI = "www.bing.com"

CONFIG_PATH = "/etc/sing-box/config.json"
CERT_DIR = "/etc/sing-box/cert"
CERT_PATH = f"{CERT_DIR}/cert.pem"
KEY_PATH = f"{CERT_DIR}/private.key"

BBR_SYSCTL_PATH = "/etc/sysctl.d/99-bbr.conf"
BBR_MODULE_PATH = "/etc/modules-load.d/99-bbr.conf"


def run_cmd(cmd):
    subprocess.run(cmd, check=True)


def get_public_ip():
    for url in [
        "https://api.ipify.org",
        "https://ifconfig.me/ip",
        "https://icanhazip.com"
    ]:
        try:
            with urllib.request.urlopen(url, timeout=5) as response:
                ip = response.read().decode().strip()
                if ip:
                    return ip
        except Exception:
            continue

    return None


def update_system():
    print("\n1. Updating package lists and installing dependencies...")

    run_cmd(["apt-get", "update"])

    run_cmd([
        "apt-get", "install", "-y",
        "curl",
        "openssl",
        "ca-certificates",
        "kmod"
    ])

    print("System dependencies installed successfully!")

def enable_bbr():
    print("\n1. Enabling Google TCP BBR...")

    try:
        # Load required kernel modules
        run_cmd(["modprobe", "tcp_bbr"])
        run_cmd(["modprobe", "sch_fq"])

        # Check whether BBR is supported
        available = subprocess.check_output(
            ["sysctl", "-n", "net.ipv4.tcp_available_congestion_control"],
            text=True
        ).strip().split()

        if "bbr" not in available:
            raise RuntimeError("BBR is not available in the kernel.")

        # Save modules for automatic loading after reboot
        with open(BBR_MODULE_PATH, "w") as f:
            f.write("tcp_bbr\nsch_fq\n")

        # Save persistent BBR settings
        with open(BBR_SYSCTL_PATH, "w") as f:
            f.write(
                "net.core.default_qdisc = fq\n"
                "net.ipv4.tcp_congestion_control = bbr\n"
            )

        # Apply settings immediately
        run_cmd(["sysctl", "-p", BBR_SYSCTL_PATH])

        # Verify BBR
        current = subprocess.check_output(
            ["sysctl", "-n", "net.ipv4.tcp_congestion_control"],
            text=True
        ).strip()

        qdisc = subprocess.check_output(
            ["sysctl", "-n", "net.core.default_qdisc"],
            text=True
        ).strip()

        if current != "bbr" or qdisc != "fq":
            raise RuntimeError("BBR verification failed.")

        print("BBR successfully enabled!")
        print(f"TCP congestion control: {current}")
        print(f"Default queue discipline: {qdisc}")

    except Exception as e:
        print(f"WARNING: Could not enable BBR: {e}")
        print("Continuing with sing-box installation...")


def install_sing_box():
    print("\n2. Installing latest stable sing-box...")

    run_cmd([
        "bash", "-o", "pipefail", "-c",
        "curl -fsSL https://sing-box.app/install.sh | sh"
    ])


def generate_certificate():
    print("\n3. Generating self-signed TLS certificate...")

    os.makedirs(CERT_DIR, exist_ok=True)

    run_cmd([
        "openssl", "req",
        "-x509",
        "-nodes",
        "-newkey", "ec",
        "-pkeyopt", "ec_paramgen_curve:prime256v1",
        "-keyout", KEY_PATH,
        "-out", CERT_PATH,
        "-days", "3650",
        "-subj", f"/CN={SNI}",
        "-addext", f"subjectAltName=DNS:{SNI}"
    ])

    os.chmod(KEY_PATH, 0o600)
    os.chmod(CERT_PATH, 0o644)


def create_config(password):
    print("\n4. Writing AnyTLS configuration...")

    config = {
        "log": {
            "level": "info",
            "timestamp": True
        },
        "inbounds": [
            {
                "type": "anytls",
                "tag": "anytls-in",
                "listen": "::",
                "listen_port": PORT,
                "users": [
                    {
                        "name": "user1",
                        "password": password
                    }
                ],
                "padding_scheme": [
                    "stop=8",
                    "0=30-30",
                    "1=100-400",
                    "2=400-500,c,500-1000,c,500-1000,c,500-1000,c,500-1000",
                    "3=9-9,500-1000",
                    "4=500-1000",
                    "5=500-1000",
                    "6=500-1000",
                    "7=500-1000"
                ],
                "tls": {
                    "enabled": True,
                    "certificate_path": CERT_PATH,
                    "key_path": KEY_PATH
                }
            }
        ],
        "outbounds": [
            {
                "type": "direct",
                "tag": "direct"
            }
        ]
    }

    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)

    os.chmod(CONFIG_PATH, 0o600)


def start_service():
    print("\n5. Validating sing-box configuration...")

    run_cmd([
        "sing-box", "check",
        "-c", CONFIG_PATH
    ])

    print("\n6. Enabling and restarting sing-box...")

    run_cmd(["systemctl", "enable", "sing-box"])
    run_cmd(["systemctl", "restart", "sing-box"])

    run_cmd(["systemctl", "is-active", "--quiet", "sing-box"])


def main():

    if os.geteuid() != 0:
        print("Error: Please run this script as root.")
        sys.exit(1)

    if not os.path.isfile("/usr/bin/openssl") and \
       not os.path.isfile("/bin/openssl"):
        print("Error: OpenSSL is not installed.")
        sys.exit(1)

    if subprocess.run(
        ["which", "curl"],
        stdout=subprocess.DEVNULL
    ).returncode != 0:
        print("Error: curl is not installed.")
        sys.exit(1)

    password = secrets.token_urlsafe(24)

    try:
        update_system()
        enable_bbr()
        install_sing_box()
        generate_certificate()
        create_config(password)
        start_service()

    except subprocess.CalledProcessError as e:
        print(f"\nInstallation failed: {e}")
        print("Check the sing-box service and configuration.")
        sys.exit(1)

    ip = get_public_ip()

    if not ip:
        print("\nInstallation successful, but public IP detection failed.")
        print("Check your VPS public IP manually.")
        sys.exit(1)

    share_link = (
        f"anytls://{password}@{ip}:{PORT}"
        f"?sni={urllib.parse.quote(SNI)}"
        f"&insecure=1#AnyTLS"
    )

    print("\n" + "=" * 55)
    print("AnyTLS installation completed successfully!")
    print("=" * 55)

    print(f"\nServer IP: {ip}")
    print(f"Port: {PORT}")
    print(f"SNI: {SNI}")
    print(f"Password: {password}")

    print("\nAnyTLS connection link:")
    print(share_link)

    print("\n" + "=" * 55)


if __name__ == "__main__":
    main()
