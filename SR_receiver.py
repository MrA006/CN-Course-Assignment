import socket
import json
import time

RECEIVER_IP = '127.0.0.1'
RECEIVER_PORT = 13000
BUFFER_SIZE = 1024
WINDOW_SIZE = 4
def calculate_checksum(seq, data):
    return sum(data.encode('utf-8')) + seq

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((RECEIVER_IP, RECEIVER_PORT))
    print(f">> Receiver: Listening on {RECEIVER_IP}:{RECEIVER_PORT}")

    expected_seq = 0
    received_buffer = {}

    while True:
        try:
            msg, sender_addr = sock.recvfrom(BUFFER_SIZE)
            packet = json.loads(msg.decode('utf-8'))


            if packet.get("type") == "END":
                print(">> Receiver: Received END signal from sender. Shutting down.")
                break

            if packet.get("simulate_loss"):
                print(f"\n>> Receiver: Simulating loss for packet {packet['seq']}")
                continue

            seq = packet["seq"]
            data = packet["data"]
            checksum = packet["checksum"]

            calc_checksum = calculate_checksum(seq, data)
            if checksum != calc_checksum:
                print(f">> Receiver: Corrupt packet {seq}. Discarding.")
                continue

            if  seq >= expected_seq + WINDOW_SIZE:
                print(f"\n>> Receiver: Packet {seq} outside window. Ignoring.")
                ack = {"ack": seq}
                sock.sendto(json.dumps(ack).encode('utf-8'), sender_addr)
                print(f">> Receiver: Sent ACK for packet {seq}")
                continue

            if seq < expected_seq :
                print(f"\n>> Receiver: Packet {seq} below the window. Ignoring.")
                ack = {"ack": seq}
                sock.sendto(json.dumps(ack).encode('utf-8'), sender_addr)
                print(f">> Receiver: Sent ACK for packet {seq} (for sender base to increment)")
                continue

            if seq not in received_buffer:
                received_buffer[seq] = data
                print(f"\n>> Receiver: Buffered packet {seq}: '{data}'")

            if packet.get("simulate_ack_loss"):
                print(f"\n>> Receiver: Simulating ACK loss for packet {seq}")
            else:
                ack = {"ack": seq}
                sock.sendto(json.dumps(ack).encode('utf-8'), sender_addr)
                print(f"\n>> Receiver: Sent ACK for packet {seq}")

            while expected_seq in received_buffer:
                print(f">> Receiver: Delivered packet {expected_seq}: '{received_buffer[expected_seq]}'")
                del received_buffer[expected_seq]
                expected_seq += 1

        except Exception as e:
            print(f">> Receiver: Error: {e}")

    print(">> Receiver: All packets received and delivered.")
    sock.close()

if __name__ == "__main__":
    main()
