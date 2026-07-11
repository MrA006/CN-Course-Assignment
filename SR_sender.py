import socket
import json
import time

RECEIVER_IP = '127.0.0.1'
RECEIVER_PORT = 13000
SENDER_TIMEOUT = 3
BUFFER_SIZE = 1024
TOTAL_PACKETS = 10
WINDOW_SIZE = 4

def calculate_checksum(seq, data):
    return sum(data.encode('utf-8')) + seq

def build_packet(seq, data, simulate_ack_loss=False):
    checksum = calculate_checksum(seq, data)
    return {
        "seq": seq,
        "data": data,
        "checksum": checksum,
        "simulate_ack_loss": simulate_ack_loss
    }

def send_packet(sock, packet, receiver_addr):
    sock.sendto(json.dumps(packet).encode('utf-8'), receiver_addr)
    print(f">> Sender: Sent packet {packet['seq']} with data: '{packet['data']}'")

def menu_send_window(sock, receiver_addr, base, acked):
    window = {}
    for seq in range(base, min(base + WINDOW_SIZE, TOTAL_PACKETS)):
        if acked[seq]:
            continue

        print("\n---------------- Menu Options ----------------")
        print(f"\nSending packet {seq}")
        print("1. Transfer packet normally")
        print("2. Simulate packet loss")
        print("3. Simulate ACK loss")
        print("4. Simulate corrupt packet")
        print("----------------------------------------------")
        choice = input("Enter your choice (1-4): ")
        data = f"Packet {seq} data"

        if choice == '1':
            packet = build_packet(seq, data)
        elif choice == '2':
            packet = build_packet(seq, data)
            packet['simulate_loss'] = True
        elif choice == '3':
            packet = build_packet(seq, data, simulate_ack_loss=True)
        elif choice == '4':
            packet = build_packet(seq, data)
            packet['data'] = data + "_corrupted"
        else:
            print(">> Sender: Invalid choice. Sending normally by default.")
            packet = build_packet(seq, data)

        window[seq] = packet
        send_packet(sock, packet, receiver_addr)

    sock.settimeout(SENDER_TIMEOUT)
    try:
        while True:
            ack_msg, _ = sock.recvfrom(BUFFER_SIZE)
            ack_packet = json.loads(ack_msg.decode('utf-8'))
            if "ack" in ack_packet:
                ack_seq = ack_packet["ack"]
                if ack_seq < TOTAL_PACKETS:
                    acked[ack_seq] = True
                    print(f">> Sender: Received ACK for packet {ack_seq}")
            if all(acked[base:min(base + WINDOW_SIZE, TOTAL_PACKETS)]):
                break
    except socket.timeout:
        print(">> Sender: Timeout. Resending unacked packets.")
    
    while base < TOTAL_PACKETS and acked[base]:
        base += 1

    return base

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(SENDER_TIMEOUT)
    receiver_addr = (RECEIVER_IP, RECEIVER_PORT)

    print("NOTE : Selective Repeat will send packets with simulation menu")
    print("       and wait for individual ACKs, buffering is on Receiver")


    size = input("enter Size of packet to be transferred = ")
    global TOTAL_PACKETS
    TOTAL_PACKETS = int (input("enter number of packets to be transferred = "))
    acked = [False] * TOTAL_PACKETS
    base = 0

    while base < TOTAL_PACKETS:
        base = menu_send_window(sock, receiver_addr, base, acked)
        print(f">> Sender: Updated base = {base}")

    print(">> Sender: All packets sent and acknowledged.")

    end_packet = {"type": "END"}
    sock.sendto(json.dumps(end_packet).encode('utf-8'), receiver_addr)
    
    sock.close()

if __name__ == "__main__":
    main()
