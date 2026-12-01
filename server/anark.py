import socket
import pickle
import struct
import re
import platform
import os
import math
import numpy as np
import cv2 as cv
import tkinter as tk


class Anark:
    def __init__(self, port: int | None = None,
                 chunk: int | None = None,
                 allowed: [str] = None):
        port = port if port is not None else 4444
        self.addr = ("0.0.0.0", port)

        self.allowed = allowed if allowed is not None else "*"
        self.chunk = chunk if chunk is not None else 1024

        self.ip = ""
        self.system = platform.system().lower()

        root = tk.Tk()
        root.withdraw()
        self.screen_width = root.winfo_screenwidth()
        self.screen_height = root.winfo_screenheight()
        root.destroy()

    def connect(self) -> int:
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

            self.sock.bind(self.addr)
            self.sock.listen(1)

            self.conn, addr = self.sock.accept()
            self.conn.settimeout(3.0)

            if self.allowed == "*" or addr[0] in self.allowed:
                print(f"Successfully connected to {addr[0]}")
                self.ip = addr[0]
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

    def send_data(self, data: str):
        data = pickle.dumps(data)
        data = struct.pack('Q', len(data)) + data
        self.conn.sendall(data)

    def recv_file(self, dst: str):
        size, packages = map(int, self.conn.recv(self.chunk).decode('utf-8').split('-'))

        if size == 0:
            return

        print(f"Estimated packages: {packages}")

        with open(dst, 'wb') as file:
            self.conn.send(b"0")

            i = 1
            while True:
                try:
                    response = self.recv_data()
                    file.write(response)

                    print(f"Package received: {i}", end='\r')
                    if len(response) < self.chunk:
                        self.conn.send(b"1")
                        break
                    else:
                        self.conn.send(b"0")

                    i += 1

                except:
                    break
        file.close()

    def send_file(self, src: str):
        if os.path.isfile(src):
            size = os.path.getsize(src)
            packages = math.ceil(size/self.chunk)

            if size == 0:
                return
            print(f"Estimated packages: {packages}")

            with open(src, 'rb') as file:
                self.conn.recv(1)
                i = 1

                while True:
                    data = file.read(self.chunk)
                    self.send_data(data)
                    print(f"Package sent: {i}", end='\r')

                    state = self.conn.recv(1).decode('utf-8')
                    if state == "1":
                        break

                    i += 1
            file.close()

        else:
            print(f"File \"{src}\" not found")

    def view_img(self, request: str, user: str):
        match = re.search(r'-i\s*("[^"]+"|\S+)\s*', request)
        try:
            title = match.group(1).lstrip('"').rstrip('"')

            self.conn.send(request.encode('utf-8'))
            status = int(self.conn.recv(1).decode('utf-8'))

        except Exception:
            return

        if status != 0:
            print("File not found or file is not an image")
            return

        try:
            info = self.recv_data()
            matrix = np.frombuffer(info, dtype=np.uint8)
            img = cv.imdecode(matrix, -1)
            height, width = img.shape[:2]

            scale = min((self.screen_width-200)/width, (self.screen_height-200)/height)
            img = cv.resize(img, None, fx=scale, fy=scale)

        except Exception as e:
            print(f"Unable to show image: {e}")
            return

        title = f"{user}@{self.ip}:{title}"
        cv.imshow(title, img)
        while True:
            if cv.waitKey(1) == 27:
                break
        cv.destroyAllWindows()

    def mget(self, dst: str):
        status = int(self.conn.recv(1).decode('utf-8'))

        if status != 0:
            return

        os.mkdir(dst)
        files = []
        while True:
            try:
                file = self.conn.recv(1024).decode('utf-8')
                if file == "0":
                    break
                files.append(os.path.join(dst, file))

                self.conn.send(b"0")

            except Exception:
                self.conn.send(b"1")
                return

        self.conn.send(b"0")

        for file in files:
            self.recv_file(file)
            print(file)

    def shell(self):
        user, directory = self.conn.recv(self.chunk).decode('utf-8').split('-')

        while True:
            request = input(f"{user}@{self.ip}:{directory}> ")\
                .lstrip().rstrip()

            if request in ("q", "quit", "exit"):
                break

            elif request in ("clear", "cls", "clc"):
                if self.system == "linux":
                    os.system("clear")

                if self.system == "windows":
                    os.system("cls")

            elif re.match(r"^cd\s*[\w\d\W]+$", request):
                try:
                    self.conn.send(request.encode('utf-8'))
                    path = self.conn.recv(self.chunk).decode('utf-8')

                except socket.timeout:
                    print("Connection timed out")
                    break

                if path[0] == "0":
                    directory = path[1:]

                else:
                    print(path[1:])

            elif re.match(r'^get\s+("[^"]+"|\S+)(?:\s+("[^"]+"|\S+))?\s*$', request):
                match = re.match(r'^get\s+("[^"]+"|\S+)(?:\s+("[^"]+"|\S+))?\s*$', request)

                if match.groups()[1] is None:
                    dst = match.group(1).lstrip('"').rstrip('"')
                else:
                    dst = match.group(2).lstrip('"').rstrip('"')

                self.conn.send(request.encode('utf-8'))
                self.recv_file(dst)

            elif re.match(r'^mget\s+("[^"]+"|\S+)(?:\s+("[^"]+"|\S+))?\s*$', request):
                match = re.match(r'mget\s+("[^"]+"|\S+)(?:\s+("[^"]+"|\S+))?\s*$', request)

                if match.groups()[1] is None:
                    dst = match.group(1).lstrip('"').rstrip('"')
                else:
                    dst = match.group(2).lstrip('"').rstrip('"')

                self.conn.send(request.encode('utf-8'))
                self.mget(dst)

            elif re.match(r'^put\s+("[^"]+"|\S+)(?:\s+("[^"]+"|\S+))?\s*$', request):
                match = re.match(r'^put\s+("[^"]+"|\S+)(?:\s+("[^"]+"|\S+))?\s*$', request)

                src = match.group(1).lstrip('"').rstrip('"')
                self.conn.send(request.encode('utf-8'))
                self.send_file(src)

            elif re.match(r'^img', request):
                self.view_img(request, user)

            else:
                try:
                    self.conn.send(request.encode('utf-8'))

                except socket.timeout:
                    print("Connection timed out")
                    break

                status = self.conn.recv(1).decode('utf-8')
                if status == "0":
                    pass
                else:
                    continue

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
