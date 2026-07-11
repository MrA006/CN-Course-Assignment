import socket
import json

RECEIVER_IP = '127.0.0.1'
RECEIVER_PORT = 12000
SENDER_TIMEOUT = 3
BUFFER_SIZE = 1024
TOTAL_PACKETS = 10
WINDOW_SIZE = 5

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

def wait_for_ack(sock, base, next_seq_num):
    last_ack = base - 1
    sock.settimeout(SENDER_TIMEOUT)
    try:
        while True:
            ack_message, _ = sock.recvfrom(BUFFER_SIZE)
            ack_packet = json.loads(ack_message.decode('utf-8'))
            if "ack" in ack_packet:
                ack_seq = ack_packet["ack"]
                print(f">> Sender: Received ACK for packet {ack_seq}")
                if ack_seq > last_ack:
                    last_ack = ack_seq
                if ack_seq >= next_seq_num - 1:
                    break
    except socket.timeout:
        print(f">> Sender: Timeout. Resending from base {last_ack + 1 if last_ack >= base else base}")
    
    return last_ack + 1 if last_ack >= base else base


def menu_send_window(base, sock, receiver_addr):
    
    window = {}
    next_seq = base

    while next_seq < base + WINDOW_SIZE and next_seq < TOTAL_PACKETS:
        print("\n---------------- Menu Options ----------------")
        print(f"\nSending packet {next_seq}")
        print("1. Transfer packet normally")
        print("2. Simulate packet loss")
        print("3. Simulate ACK loss")
        print("4. Simulate corrupt packet")
        print("----------------------------------------------")
        choice = input("Enter your choice (1-4): ")
        data = f"Packet {next_seq} data"
        
        if choice == '1':
            packet = build_packet(next_seq, data)
        elif choice == '2':
            packet = build_packet(next_seq, data)
            packet['simulate_loss'] = True
        elif choice == '3':
            packet = build_packet(next_seq, data, simulate_ack_loss=True)
        elif choice == '4':
            packet = build_packet(next_seq, data)
            packet['data'] = data + "_corrupted"
        else:
            print(">> Sender: Invalid choice. Sending normally by default.")
            packet = build_packet(next_seq, data)
            
        window[next_seq] = packet
        send_packet(sock, packet, receiver_addr)
        next_seq += 1

    return wait_for_ack(sock, base, next_seq)

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(SENDER_TIMEOUT)
    receiver_addr = (RECEIVER_IP, RECEIVER_PORT)

    print("NOTE : this simulation is sequential, first packets in the window will be sent and then wait for ACK")
    print("       cummulative ACK is applied as well  ")
    print("       10 packets are sent  ")

    size = input("enter Size of packet to be transferred = ")
    global TOTAL_PACKETS
    TOTAL_PACKETS = int(input("Enter number of packets to be transferred = "))

    base = 0
    while base < TOTAL_PACKETS:
        base = menu_send_window(base, sock, receiver_addr)
        print(f"start again to send packets with base = {base}")
    print(">> Sender: All packets transferred successfully!")
    end_packet = {"type": "END"}
    sock.sendto(json.dumps(end_packet).encode('utf-8'), receiver_addr)
    sock.close()

if __name__ == "__main__":
    main()
