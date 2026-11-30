import socket
import pickle
import struct


class Anark:
    def __init__(self, port: int | None = None,
                 chunk: int | None = None,
                 allowed: [str] = None):
        port = port if port is not None else 4444
        self.addr = ("0.0.0.0", port)

        self.allowed = allowed if allowed is not None else "*"
        self.chunk = chunk if chunk is not None else 1024

    def connect(self) -> int:
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

            self.sock.bind(self.addr)
            self.sock.listen(1)

            self.conn, addr = self.sock.accept()
            if self.allowed == "*":
                print(f"Successfully connected to {addr[0]}")
                return 0

            elif addr[0] in self.allowed:
                print(f"Successfully connected to {addr[0]}")
                return 0

            else:
                print(f"IP addres \"{addr[0]}\" not allowed")
                self.disconnect()
                return 1

        except KeyboardInterrupt:
            print("Keyboard interruption")
            return 0

        except Exception as e:
            print(f"Error while stablishing connection: {e}")
            return 3

    def disconnect(self):
        self.conn.send("q".encode('utf-8'))
        self.conn.close()
        print("Connection with client closed")

    def kill(self):
        self.sock.close()

    def recv_data(self):
        data = b''
        size = struct.calcsize('Q')

        while len(data) < size:
            data += self.conn.recv(self.chunk)

        data_size = data[:size]
        data = data[size:]
        byte_size = struct.unpack('Q', data_size)[0]

        while len(data) < byte_size:
            data += self.conn.recv(self.chunk)

        response = data[:byte_size]
        data = data[byte_size:]
        response = pickle.loads(response)

        return response

    def shell(self):
        while True:
            request = input("> ").lstrip().rstrip()

            if request == "q":
                break

            else:
                self.conn.send(request.encode('utf-8'))

                while True:
                    response = self.recv_data()
                    print(response)

                    if len(response) < self.chunk:
                        break

        self.disconnect()


if __name__ == "__main__":
    server = Anark(4444, 4194304, ["localhost", "127.0.0.1"])

    if server.connect() == 0:
        server.shell()
