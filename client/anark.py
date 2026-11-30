import socket
from time import sleep


class Anark:
    def __init__(self, host: str | None = None,
                 port: int | None = None,
                 chunk: int | None = None):
        self.host = host if host is not None else "localhost"
        self.port = port if port is not None else 4444
        self.addr = (self.host, self.port)
        self.chunk = chunk if chunk is not None else 1024

    def connect(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        while True:
            try:
                self.sock.connect(self.addr)
                print("Successfully connected to server")

                break

            except Exception as e:
                print(f"Error connecting to server: {e}")
                sleep(4)

    def disconnect(self):
        self.sock.close()

    def shell(self):
        while True:
            try:
                msg = self.sock.recv(self.chunk).decode('utf-8')

            except Exception as e:
                print(f"Error during excecution: {e}")
                break

            if msg == "q":
                break

            else:
                print(f"msg> {msg}")


if __name__ == "__main__":
    client = Anark("localhost", 4444, 4194304)

    while True:
        try:
            client.connect()
            client.shell()

        except KeyboardInterrupt:
            break

    client.disconnect()
