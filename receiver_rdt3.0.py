import socket
import json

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

    while True:
        try:
            message, sender_addr = sock.recvfrom(BUFFER_SIZE)
            packet = json.loads(message.decode('utf-8'))
            
            seq = packet.get("seq")
            data = packet.get("data", "")
            recv_checksum = packet.get("checksum")
            simulate_ack_loss = packet.get("simulate_ack_loss", False)
            
            
            calc_checksum = calculate_checksum(seq, data)
            
            print(seq)

            simulate_loss = packet.get("simulate_loss", False)

            if simulate_ack_loss:
                print(f">> Receiver: Simulating ACK loss for packet {seq % 2}. No ACK sent but packet received.")
                expected_seq = seq + 1
                continue

            if simulate_loss:
                print(f">> Receiver: Simulating packet loss for packet {seq % 2}. Packet dropped.")
                continue 

            if calc_checksum != recv_checksum:
                print(f">> Receiver: Packet {seq % 2} received but CORRUPTED (Checksum mismatch). Sending corrupt rcvpkt.")
                nack = {"status": "NACK", "reason": "corrupt packet", "seq": seq}
                sock.sendto(json.dumps(nack).encode('utf-8'), sender_addr)
                continue


            elif seq != expected_seq:
                print(f">> Receiver: Packet {seq % 2} received but out-of-order (expected {expected_seq % 2}). Discarding.")
                ack_packet = {"ack": seq}
                sock.sendto(json.dumps(ack_packet).encode('utf-8'), sender_addr)
                print(f">> Receiver: ACK for packet {seq % 2} sent.")
                continue
            else:
                print(f">> Receiver: Packet {seq % 2} received correctly with data: '{data}'")
        

            
            ack_packet = {"ack": seq}
            sock.sendto(json.dumps(ack_packet).encode('utf-8'), sender_addr)
            print(f">> Receiver: ACK for packet {seq % 2} sent.")
            expected_seq += 1
        except KeyboardInterrupt:
            print(">> Receiver: Shutting down.")
            break

if __name__ == "__main__":
    main()
