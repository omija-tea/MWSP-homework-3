import os
import socket
from datetime import datetime


class SocketServer:
    def __init__(self):
        self.bufsize = 1024  # 버퍼 크기 설정
        with open("./response.bin", "rb") as file:
            self.RESPONSE = file.read()  # 응답 파일 읽기
        self.DIR_PATH = "./request"
        self.create_dir(self.DIR_PATH)

    @staticmethod
    def create_dir(path):
        try:
            if not os.path.exists(path):
                os.makedirs(path)
        except OSError:
            print("Error: Failed to create the directory.")

    def run(self, ip, port):
        """서버 실행"""
        # 소켓 생성
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((ip, port))
        self.sock.listen(10)
        print("Start the socket server...")
        print('"Ctrl+C" for stopping the server!\r\n')
        try:
            while True:
                # 클라이언트의 요청 대기
                clnt_sock, req_addr = self.sock.accept()
                clnt_sock.settimeout(5.0)  # 타임아웃 설정 (5초)
                print("Request message...\r\n")
                response = b""
                try:
                    while True:
                        data = clnt_sock.recv(self.bufsize)
                        if not data:
                            break
                        response += data
                        if len(data) < self.bufsize:
                            break
                except socket.timeout:
                    print("Time out")

                try:
                    header_part, body_part = response.split(b"\r\n\r\n", 1)
                    headers = header_part.decode().split("\r\n")

                    if content_type_header := next(
                        (
                            h
                            for h in headers
                            if "content-type" in h.lower()
                            and "multipart/form-data" in h.lower()
                        ),
                        None,
                    ):
                        print("multipart found")
                        boundary = content_type_header.split("boundary=")[1]
                        parts = body_part.split(b"--" + boundary.encode())
                        for part in parts:
                            if b'filename="' in part:
                                part_header, part_body = part.split(b"\r\n\r\n", 1)
                                filename_line = part_header.split(b'filename="')[1]
                                filename = filename_line.split(b'"')[0].decode()
                                image_data = part_body.rsplit(b"\r\n", 1)[0]
                                if filename:
                                    file_path = os.path.join(self.DIR_PATH, filename)
                                    with open(file_path, "wb") as img_file:
                                        img_file.write(image_data)
                                    print(f"Saved file: {file_path}")
                except Exception as e:
                    print(f"Error processing request: {e}")
                    print(type(e))
                finally:
                    if response:
                        timestamp = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
                        request_filename = f"{timestamp}.bin"
                        request_filepath = os.path.join(self.DIR_PATH, request_filename)
                        with open(request_filepath, "wb") as f:
                            f.write(response)
                        print("request saved")

                    # 응답 전송
                    clnt_sock.sendall(self.RESPONSE)
                    # 클라이언트 소켓 닫기
                    clnt_sock.close()
        except KeyboardInterrupt:
            print("\r\nStop the server...")
        # 서버 소켓 닫기
        self.sock.close()


def main():
    server = SocketServer()
    server.run("127.0.0.1", 8000)


if __name__ == "__main__":
    main()
