import os
import socket
import struct
import time
from PyQt5.QtCore import QThread, pyqtSignal
from config import getStlTempPath


class FileSenderThread(QThread):
    log = pyqtSignal(str)
    progress = pyqtSignal(int)

    def __init__(self, host='127.0.0.1', port=8080):
        super().__init__()
        self.file_path = getStlTempPath()
        self.host = host
        self.port = port
        self.running = False

    def send_file(self, sock, file_path):
        try:
            file_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path)
            # 打包头部：文件名长度（4字节） + 文件名 + 文件大小（8字节）
            header = struct.pack('!I', len(file_name)) + file_name.encode() + struct.pack('!Q', file_size)
            sock.sendall(header)

            sent_bytes = 0
            with open(file_path, 'rb') as f:
                while self.running and sent_bytes < file_size:
                    chunk = f.read(4096)
                    if not chunk:
                        break
                    sock.sendall(chunk)
                    sent_bytes += len(chunk)
                    progress = int((sent_bytes / file_size) * 100)
                    self.progress.emit(progress)
            return sent_bytes == file_size
        except Exception as e:
            self.log.emit(f"传输错误: {str(e)}")
            return False
        finally:
            sock.close()

    def run(self):
        if not self.file_path or not os.path.exists(self.file_path):
            self.log.emit("错误：文件路径无效")
            return

        self.running = True
        while self.running:
            try:
                # 创建socket并连接服务器
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                    sock.settimeout(5)  # 设置连接超时
                    self.log.emit(f"尝试连接至 {self.host}:{self.port}...")
                    sock.connect((self.host, self.port))
                    self.log.emit("连接成功，开始发送文件...")
                    success = self.send_file(sock, self.file_path)
                    if success:
                        self.log.emit("文件发送成功")
                        # 发送成功后停止，若需持续发送可注释下一行
                        self.running = False
                    else:
                        self.log.emit("文件发送失败，5秒后重试...")
                        time.sleep(5)
            except socket.timeout:
                self.log.emit("连接超时，5秒后重试...")
                time.sleep(5)
            except ConnectionRefusedError:
                self.log.emit("连接被拒绝，5秒后重试...")
                time.sleep(5)
            except Exception as e:
                self.log.emit(f"连接错误: {str(e)}，5秒后重试...")
                time.sleep(5)

    def stop(self):
        self.running = False

