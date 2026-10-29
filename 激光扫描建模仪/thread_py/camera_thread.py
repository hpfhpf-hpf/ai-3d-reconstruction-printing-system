import cv2
import numpy as np
from PyQt5.QtCore import pyqtSignal, QThread
from PyQt5.QtGui import QImage

from common.transform import four_point_transform, draw_line
from config import colors, getPoints, setPoints, getPoint

use_video = False


class CameraThread(QThread):
    # 原始帧信号
    original_frame_signal = pyqtSignal(QImage)
    # 处理后帧信号
    transform_frame_signal = pyqtSignal(np.ndarray)
    error_info = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.running = False  # 线程是否运行
        self.camera_id = 0

        self.frame_redy = False  # 图片是否就绪
        self.frame_next = False  # 是否拍摄下一张

        self.frame_ori = None
        self.frame_fit = None
        self.is_recording = False
        self.points = getPoints()

        # 透视变换点
        self.isTransform = True
        self.cap = cv2.VideoCapture(self.camera_id)
        if use_video:
            self.video_path = r'/home/pi/Desktop/激光扫描建模仪/test2.mp4'
            self.cap = cv2.VideoCapture(self.video_path)
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            self.out = cv2.VideoWriter('output.avi', fourcc, 20.0, (1280, 720))
        # self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        # self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        # 分辨率

        self.resolution_width = self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        self.resolution_height = self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)

        self.focus = self.cap.get(cv2.CAP_PROP_FOCUS)
        self.rotary_center = 0
        self.rotary_radius = 0
        self.good_bottom = 0
        self.good_top = 0
        self.reset_rotary()
        self.set_rotary(a1=-1)

    def reset_rotary(self):
        self.rotary_center = int(self.resolution_width // 2)
        self.rotary_radius = int(self.resolution_width // 3)
        self.good_bottom = getPoint(2)[1]
        self.good_top = 0

    def set_rotary(self, a0=0, a1=-1, center=-1, radius=-1, top=-1, bottom=-1):
        if a1 == 0 or center >= 0:
            self.rotary_center = int(a0)
        elif a1 == 1 or radius >= 0:
            self.rotary_radius = int(a0)
        elif a1 == 2 or top >= 0:
            self.good_top = int(a0)
        elif a1 == 3 or bottom >= 0:
            self.good_bottom = int(a0)
        else:
            pass

        # 获取四点
        left_bottom = (max(self.rotary_center - self.rotary_radius, 0), self.good_bottom)
        right_bottom = (min(self.rotary_center + self.rotary_radius, int(self.resolution_width)), self.good_bottom)
        right_top = (min(self.rotary_center + self.rotary_radius, int(self.resolution_width)), self.good_top)
        left_top = (max(self.rotary_center - self.rotary_radius, 0), self.good_top)
        setPoints([left_top, left_bottom, right_bottom, right_top])

    def set_focus(self, focus):
        self.focus = focus

    def get_resolution(self, get_a0=False):
        a0 = self.rotary_center - self.rotary_radius  # 左侧偏移量
        if get_a0:
            return self.rotary_center + self.rotary_radius, self.resolution_height, a0
        else:
            return self.resolution_width, self.resolution_height, 0

    def set_transform(self, transform):
        self.isTransform = transform

    def get_frame(self):
        self.frame_next = True
        while not self.frame_redy:
            self.msleep(10)
            pass
        self.frame_redy = False
        return self.frame_ori, self.frame_fit

    def __set_frame(self, frame_ori, frame_transform):
        self.frame_fit = frame_transform
        self.frame_ori = frame_ori
        self.frame_redy = True

    def run(self):
        if self.running:
            return
        # 设置摄像头分辨率
        self.running = True
        while self.running:
            # 设置变焦
            if self.focus != self.cap.get(cv2.CAP_PROP_FOCUS):
                self.cap.set(cv2.CAP_PROP_FOCUS, self.focus)
            ret, frame = self.cap.read()
            if not ret:
                if not self.is_recording:
                    self.error_info.emit("摄像头打开失败")
                    break
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = self.cap.read()
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            out_frame = draw_points(frame, self.points)
            out_frame = draw_line(out_frame, self.rotary_center, self.rotary_radius)
            original_qimage = QImage(out_frame.data, out_frame.shape[1], out_frame.shape[0],
                                     out_frame.strides[0], QImage.Format_RGB888).copy()
            self.original_frame_signal.emit(original_qimage)
            frame_transform = four_point_transform(frame, self.points) if self.isTransform else frame
            if self.is_recording:
                out = cv2.resize(frame_transform, (1280, 720))
                out = cv2.cvtColor(out, cv2.COLOR_BGR2RGB)
                self.out.write(out)

            self.transform_frame_signal.emit(frame_transform)
            self.msleep(10)
            if self.frame_next:
                self.__set_frame(out_frame, frame_transform)

    def close(self):
        self.running = False
        if self.cap.isOpened():
            self.cap.release()  # 确保摄像头资源释放
        self.wait()


def draw_points(img, points):
    img = img.copy()
    for i in range(len(points)):
        cv2.circle(img, (int(points[i][0]), int(points[i][1])), 5, colors[i], -3)
    # 在图像上绘制连接点的折线
    cv2.polylines(img, [points], isClosed=True, color=(255, 255, 255), thickness=2)
    return img
