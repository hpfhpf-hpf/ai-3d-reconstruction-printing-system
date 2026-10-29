from PyQt5.QtCore import QThread, pyqtSignal


class SerialThread(QThread):
    trigger = pyqtSignal(str, str)  # type, value
    log = pyqtSignal(str)

    def __init__(self, serial):
        super().__init__()
        self.running = False
        self.serial = serial
        self.key_word = ['door', 'scan', 'angle', 'send', 'error']  # 通信关键字
        self.delay_time = 200  # ms

    def run(self):
        if self.running:
            return
        self.running = True
        while self.running:
            self.msleep(self.delay_time)
            data = self.serial.receive_data()
            if not data or data == '':
                continue
            else:
                self.log.emit(data)
            try:
                key, value = data.split(':')
                if key in self.key_word:
                    self.trigger.emit(key, value)
            except ValueError:
                self.log.emit(f"单片机数据传输错误..{data}")
                continue

    def stop(self):
        self.running = False
        self.serial.close()
