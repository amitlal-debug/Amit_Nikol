import socket
import struct
import threading
import time
import random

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
TCP_PORT = 5010
SERVER_NAME = "Blackijecky"

OFFER_STRUCT = "!IbH32s"
REQUEST_STRUCT = "!IbB32s"
PAYLOAD_STRUCT = "!IbBHB"   # cookie, type, result, rank, suit


def send_offers():
    udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    print("Server started, sending offer broadcasts...")

    while True:
        packet = struct.pack(
            OFFER_STRUCT,
            MAGIC_COOKIE,
            MSG_OFFER,
            TCP_PORT,
            SERVER_NAME.encode().ljust(32, b'\x00')
        )
        udp.sendto(packet, ('<broadcast>', UDP_PORT))
        time.sleep(1)


def handle_client(conn, addr):
    try:
        data = conn.recv(struct.calcsize(REQUEST_STRUCT))
        cookie, msg_type, rounds, name = struct.unpack(REQUEST_STRUCT, data)

        if cookie != MAGIC_COOKIE or msg_type != MSG_REQUEST:
            conn.close()
            return

        client_name = name.rstrip(b'\x00').decode()
        print(f"Client connected from {addr[0]} ({client_name})")

        player_sum = 0

        while True:
            rank = random.randint(1, 13)
            suit = random.randint(0, 3)

            value = min(rank, 10)
            player_sum += value

            result = RESULT_NOT_OVER
            if player_sum > 21:
                result = RESULT_LOSS

            payload = struct.pack(
                PAYLOAD_STRUCT,
                MAGIC_COOKIE,
                MSG_PAYLOAD,
                result,
                rank,
                suit
            )
            conn.sendall(payload)

            if result != RESULT_NOT_OVER:
                break

            decision = conn.recv(5).decode().strip()
            if decision.lower() == "stand":
                final_result = RESULT_WIN if player_sum <= 21 else RESULT_LOSS
                final_packet = struct.pack(
                    PAYLOAD_STRUCT,
                    MAGIC_COOKIE,
                    MSG_PAYLOAD,
                    final_result,
                    0,
                    0
                )
                conn.sendall(final_packet)
                break

        print("Round finished")

    except Exception as e:
        print("Error:", e)
    finally:
        conn.close()


def tcp_server():
    tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    tcp.bind(('', TCP_PORT))
    tcp.listen()

    print(f"Server listening on TCP port {TCP_PORT}")

    while True:
        conn, addr = tcp.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    threading.Thread(target=send_offers, daemon=True).start()
    tcp_server()
