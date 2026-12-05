import socket
import threading

host = 'localhost'
port = 12345

clients = []
clients_lock = threading.Lock()
client_count = 0

def broadcast(message):
    with clients_lock:
        connected_clients = clients.copy()
    
    for client in connected_clients:
        try:
            client.sendall(message.encode())
        except OSError:
            remove_client(client)

def remove_client(sock):
    with clients_lock:
        if sock in clients:
            clients.remove(sock)

    sock.close()

def handling_clients(client_socket, client_name):
    print(f"{client_name} joined the chat!")

    buffer = ""

    while True:
        try:
            data = client_socket.recv(1024)

            if not data:
                break

            buffer += data.decode()

            while "\n" in buffer:
                message, buffer = buffer.split("\n", 1)

                if message:
                    print(f"{client_name}: {message}")
                    broadcast(f"{client_name}: {message}\n")

        except OSError:
            break

    remove_client(client_socket)
    print(f"{client_name} disconnected.")


def main():
    global client_count

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server_socket.bind((host, port))
    server_socket.listen()

    print(f"Server is waiting on {host}:{port}")

    while True:
        client_socket, address = server_socket.accept()

        client_count += 1
        client_name = f"Client {client_count}"

        with clients_lock:
            clients.append(client_socket)

        print(f"{client_name} connected!")

        thread = threading.Thread(
            target=handling_clients,
            args=(client_socket, client_name),
            daemon=True
        )

        thread.start()


if __name__ == "__main__":
    main()
