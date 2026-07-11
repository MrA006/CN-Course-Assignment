import socket
import json

RECEIVER_IP = '127.0.0.1'
RECEIVER_PORT = 12000
SENDER_TIMEOUT = 3
BUFFER_SIZE = 1024
TOTAL_PACKETS = 10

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

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(SENDER_TIMEOUT)
    receiver_addr = (RECEIVER_IP, RECEIVER_PORT)
    current_seq = 0

    size = input("enter Size of packet to be transferred = ")
    TOTAL_PACKETS = int (input("enter number of packets to be transferred = "))

    print(">> Sender: Starting packet transfers (Stop-and-Wait rdt 3.0 simulation)")
    while current_seq < TOTAL_PACKETS:
        print("\n---------------- Menu Options ----------------")
        print(f"\nSending packet {current_seq % 2}")
        print("1. Transfer packet normally")
        print("2. Simulate packet loss")
        print("3. Simulate ACK loss")
        print("4. Simulate corrupt packet")
        print("----------------------------------------------")
        choice = input("Enter your choice (1-4): ")

        data = f"Packet {current_seq} data"

        packet_to_send = None

        if choice == '1':
            packet_to_send = build_packet(current_seq, data)

        elif choice == '2':
            packet_to_send = build_packet(current_seq, data)
            packet_to_send['simulate_loss'] = True

        elif choice == '3':
            packet_to_send = build_packet(current_seq, data, simulate_ack_loss=True)
        elif choice == '4':
            packet_to_send = build_packet(current_seq, data)
            packet_to_send['data'] = data + "_corrupted"
        else:
            print(">> Sender: Invalid choice. Please select an option 1-4.")
            continue
        
        if packet_to_send:
            send_packet(sock, packet_to_send, receiver_addr)

        try:
            ack_message, _ = sock.recvfrom(BUFFER_SIZE)
            ack_packet = json.loads(ack_message.decode('utf-8'))
            if ack_packet.get("status") == "NACK":
                print(f">> Sender: Received corrupt recv packet for seq : {current_seq % 2}. Reason: {ack_packet.get('reason')}")
                
            elif ack_packet.get("ack") == current_seq:
                print(f">> Sender: ACK received for packet {current_seq % 2}.")
                current_seq += 1
            else:
                print(">> Sender: Unexpected ACK received.")
        except socket.timeout:
            print(f">> Sender: Timeout waiting for ACK for packet {current_seq % 2}. Retransmitting...")


    print(">> Sender: All packets transferred successfully!")
    sock.close()

if __name__ == "__main__":
    main()
