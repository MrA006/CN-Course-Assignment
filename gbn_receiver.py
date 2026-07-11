import socket
import json
import time

RECEIVER_IP = '127.0.0.1'
RECEIVER_PORT = 12000
BUFFER_SIZE = 1024

def calculate_checksum(seq, data):
    return sum(data.encode('utf-8')) + seq

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((RECEIVER_IP, RECEIVER_PORT))
    print(f">> Receiver: Listening on {RECEIVER_IP}:{RECEIVER_PORT}")

    expected_seq = 0
    last_ack_sent = -1

    while True:
        try:
            message, sender_addr = sock.recvfrom(BUFFER_SIZE)
            packet = json.loads(message.decode('utf-8'))


            if packet.get("type") == "END":
                print(">> Receiver: Received END signal from sender. Shutting down.")
                break
            
            if packet.get("simulate_loss"):
                print(f">> Receiver: Simulating packet loss for seq {packet['seq']}")
                continue

            seq = packet["seq"]
            data = packet["data"]
            checksum = packet["checksum"]

            calculated_checksum = calculate_checksum(seq, data)
            if checksum != calculated_checksum:
                print(f">> Receiver: Packet {seq} is corrupted. Expected checksum {calculated_checksum}, got {checksum}")
                
                if last_ack_sent >= 0:
                    ack_packet = {"ack": last_ack_sent}
                    sock.sendto(json.dumps(ack_packet).encode('utf-8'), sender_addr)
                    print(f">> Receiver: Resent ACK for packet {last_ack_sent}")
                continue



            if seq == expected_seq:
                print(f">> Receiver: Received expected packet {seq}: '{data}'")
                expected_seq += 1
                last_ack_sent = seq


                if packet.get("simulate_ack_loss"):
                    print(f">> Receiver: Simulating ACK loss for seq {seq}")
                    continue

                ack_packet = {"ack": seq}
                sock.sendto(json.dumps(ack_packet).encode('utf-8'), sender_addr)
                print(f">> Receiver: Sent ACK for packet {seq}")

            else:
                print(f">> Receiver: Received out-of-order packet {seq}. Expected {expected_seq}. Discarding.")
                if last_ack_sent >= 0:
                    ack_packet = {"ack": last_ack_sent}
                    sock.sendto(json.dumps(ack_packet).encode('utf-8'), sender_addr)
                    print(f">> Receiver: Resent ACK for packet {last_ack_sent}")

        except Exception as e:
            print(f">> Receiver: Error: {e}")

    

if __name__ == "__main__":
    main()
