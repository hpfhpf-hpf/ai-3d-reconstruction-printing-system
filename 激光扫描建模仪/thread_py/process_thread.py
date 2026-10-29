import os
from decimal import Decimal

import cv2
from PyQt5.QtCore import pyqtSignal, QThread, QMutex, QMutexLocker

from common.utils import scanUtils
from config import img_tmep_img

scripts_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class ProcessThread(QThread):
    """
    半步步进电机 50 次发送 每一次发送有8步

    """
    # 原始帧信号
    cloud_points = pyqtSignal(list)
    log = pyqtSignal(str)
    progress = pyqtSignal(int)  # 当前进度

    def __init__(self, serial=None):
        super().__init__()
        self.running = False
        self.serial = serial
        self.rotary_radius = 0

        self.scan_resolution = 8  # 扫描精度 共 400 一圈 每scan_resolution一扫描
        self.scan_num_points = 30  # 扫描点数
        self.__current_angle = Decimal('0')  # 当前转动角度
        self.__next = False
        self.scan_epoch = 1
        self.mutex = QMutex()
        self.current_frame = None

    def set_scan_resolution(self, scan_resolution):
        self.scan_resolution = int(scan_resolution)

    def set_scan_num_points(self, scan_num_points):
        self.scan_num_points = scan_num_points

    def set_scan_epoch(self, set_scan_epoch):
        self.scan_epoch = int(set_scan_epoch)

    def step(self, x):
        """
        :param x: >0 左旋 <0 倒退 x代表几步
        :return:
        """
        self.serial.send_data(f"motor:{x}")
        i = 1000
        while not self.__next:
            i -= 1
            if i <= 0:
                self.log.emit("无法接受到下位机信息.")
                self.stop()
            elif i == 500:
                self.serial.send_data(f"motor:{x}")
            self.msleep(20)

    def set_angle(self, angle):
        """
        设置当前角度
        """
        try:
            angle_d = Decimal(angle)
            self.__current_angle = angle_d
        except Exception:
            self.__current_angle += Decimal(0.9) * self.scan_resolution
        self.__next = True

    def set_current_frame(self, frame):
        """线程安全的帧更新"""
        with QMutexLocker(self.mutex):  # 使用QMutexLocker自动管理锁
            self.current_frame = frame

    def stop(self):
        self.running = False

    def close(self):
        self.stop()

    def run(self):
        chance = 1000
        max_progress = self.scan_epoch * 400
        curr_progress = 0
        if self.running:
            return
        self.running = True
        # path = r'/home/pi/Desktop/激光扫描建模仪/test/frame'
        # file_names = os.listdir(path)
        for _ in range(self.scan_epoch):
            if not self.running:
                break
            for _ in range(400 // self.scan_resolution):
                if not self.running:
                    break
                curr_progress += self.scan_resolution
                while self.current_frame is None:
                    self.msleep(10)
                    chance -= 1
                    if chance <= 0:
                        self.log.emit("摄像头画面读取失败, 打印中断")
                        return
                self.current_frame = cv2.cvtColor(self.current_frame, cv2.COLOR_BGR2RGB)
                cv2.imwrite(img_tmep_img, self.current_frame)
                points = scanUtils.process_frame(self.current_frame, self.scan_num_points)

                # 解析成列表[(x1,y1), (x2,y2)]
                # for i, point in enumerate(points):
                #     # 画在图上
                #     cv2.circle(self.current_frame, (int(point[0]), int(point[1])), 5, (0, 255, 0), -1)
                # cv2.imwrite("./test.jpg", self.current_frame)

                self.current_frame = None
                point_cloud = scanUtils.convert_to_cloud(points, float(self.__current_angle))
                self.cloud_points.emit(point_cloud)
                self.msleep(20)
                self.progress.emit(int(curr_progress / max_progress * 100))
                self.step(self.scan_resolution)
                self.msleep(350)  # 等待旋转完毕
        if not self.running:
            self.log.emit("扫描已中断")
        self.running = False
