import socket


def scan_ports(target, ports):
    open_ports = []

    for port in ports:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)

            result = sock.connect_ex((target, port))

            if result == 0:
                open_ports.append(port)

            sock.close()
        except socket.error:
            continue

    return open_ports
