import serial


class SerialRaspberry:
    def __init__(self, port="/dev/ttyS0", baudrate=115200, timeout=5):
        self.ser = None
        try:
            self.ser = serial.Serial(
                port=port,
                baudrate=baudrate,
                parity=serial.PARITY_NONE,  # 校验位
                stopbits=serial.STOPBITS_ONE,  # 停止位
                bytesize=serial.EIGHTBITS,  # 数据位
                timeout=timeout
            )
            if self.ser.isOpen():
                print(f"串口 {port} 已成功打开")
        except serial.SerialException as e:
            print(f"打开串口失败: {str(e)}")
            raise

    def send_data(self, data):
        try:
            byte_data = str(f'{data}\r\n').encode('utf-8')
            bytes_written = self.ser.write(byte_data)
            return bytes_written
        except serial.SerialException as e:
            return 0

    def receive_data(self):
        try:
            received_data = b""
            while self.ser.in_waiting:
                data = self.ser.read(1)
                if not data:
                    break
                received_data += data
                if b'\r\n' in received_data:
                    break
            try:
                decoded = received_data.decode('utf-8', errors='ignore').strip()  # 忽略非法字符
            except UnicodeDecodeError:
                decoded = "解码错误"
            return decoded
        except Exception as e:
            print(f"通信异常: {str(e)}")
            return None

    def close(self):
        """
        关闭串口连接
        """
        if self.ser and self.ser.isOpen():
            self.ser.close()
            print("串口已关闭")


if __name__ == '__main__':
    # 创建串口对象
    serial_port = SerialRaspberry()

    # 发送数据
    data_to_send = "door:1"
    bytes_sent = serial_port.send_data(data_to_send)
    print(f"已发送 {bytes_sent} 个字节")

    # 接收数据
    received_data = serial_port.receive_data()
    print(f"接收到的数据: {received_data}")
