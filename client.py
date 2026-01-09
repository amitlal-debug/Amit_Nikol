import socket
import struct

# ===== Constants =====
MAGIC_COOKIE = 0xabcddcba

MSG_OFFER = 0x2
MSG_REQUEST = 0x3
MSG_PAYLOAD = 0x4

RESULT_NOT_OVER = 0x0
RESULT_TIE = 0x1
RESULT_LOSS = 0x2
RESULT_WIN = 0x3

UDP_PORT = 13122

OFFER_STRUCT = "!IbH32s"
REQUEST_STRUCT = "!IbB32s"
PAYLOAD_STRUCT = "!IbBHB"


def listen_for_offer():
    udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp.bind(('', UDP_PORT))

    print("Client started, listening for offer requests...")

    data, addr = udp.recvfrom(1024)
    cookie, msg_type, tcp_port, name = struct.unpack(OFFER_STRUCT, data)

    if cookie != MAGIC_COOKIE or msg_type != MSG_OFFER:
        return None, None

    server_name = name.rstrip(b'\x00').decode()
    print(f"Received offer from {addr[0]}, server name: {server_name}, TCP port: {tcp_port}")

    return addr[0], tcp_port


def play_game(server_ip, tcp_port):
    tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp.connect((server_ip, tcp_port))

    request = struct.pack(
        REQUEST_STRUCT,
        MAGIC_COOKIE,
        MSG_REQUEST,
        1,
        b"Blackijecky".ljust(32, b'\x00')
    )
    tcp.sendall(request)
    print("Sent request to server")

    while True:
        data = tcp.recv(struct.calcsize(PAYLOAD_STRUCT))
        cookie, msg_type, result, rank, suit = struct.unpack(PAYLOAD_STRUCT, data)

        if result == RESULT_NOT_OVER:
            print(f"Card received: rank={rank}, suit={suit}")
            choice = input("Hit or Stand? ").strip()
            tcp.sendall(choice.encode().ljust(5, b'\x00'))
        else:
            if result == RESULT_WIN:
                print("🎉 You WIN!")
            elif result == RESULT_LOSS:
                print("❌ You LOSE!")
            elif result == RESULT_TIE:
                print("🤝 It's a TIE!")
            print("Round finished")
            break

    tcp.close()


if __name__ == "__main__":
    while True:
        ip, port = listen_for_offer()
        if ip:
            play_game(ip, port)
        print("Waiting for next game...\n")
