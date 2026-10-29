import cv2
from PyQt5.QtWidgets import QMainWindow, QVBoxLayout, QLabel, QWidget
from PyQt5.QtGui import QPixmap, QMouseEvent, QImage
from PyQt5.QtCore import Qt, pyqtSignal


class ImageWindow(QMainWindow):
    # 定义一个信号，用于传递点击位置
    clicked = pyqtSignal(int, int)
    # 定义关闭信号
    closed = pyqtSignal()

    def __init__(self, img):
        super().__init__()
        self.setWindowTitle("图片窗口")

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.label = QLabel(self.central_widget)
        layout = QVBoxLayout(self.central_widget)
        layout.addWidget(self.label)
        self.setCentralWidget(self.central_widget)
        self.label.setScaledContents(True)  # 使图像适应标签的大小
        self.label.setAlignment(Qt.AlignCenter)  # 图片居中显示
        self.label.mousePressEvent = self.mouse_clicked  # 捕获鼠标点击事件

        self.original_img = img
        self.set_image(img)

        # 调整窗口大小以适应图片按比例缩放后的大小
        self.adjustSize()
        # 窗口居中显示
        self.move((self.screen().geometry().width() - self.width()) // 2,
                  (self.screen().geometry().height() - self.height()) // 2)

    def set_image(self, img):
        height, width, channel = img.shape
        # 保存比例
        # 将 BGR 转换为 RGB（因为 OpenCV 默认为 BGR，而 Qt 通常期望 RGB）
        if channel == 3:
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        # 计算每行的字节数
        bytes_per_line = width * channel
        # 创建 QImage
        q_image = QImage(img.data, width, height, bytes_per_line,
                         QImage.Format_RGB888 if channel == 3 else QImage.Format_Grayscale8)
        pixmap = QPixmap.fromImage(q_image)
        self.label.setPixmap(pixmap)

    def mouse_clicked(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            # 获取点击位置
            point = event.pos()
            # 获取标签的大小
            label_width = self.label.width()
            label_height = self.label.height()
            # 获取原始图片的大小
            original_height, original_width = self.original_img.shape[:2]
            # 计算缩放比例
            scale_x = original_width / label_width
            scale_y = original_height / label_height
            # 按比例缩放点击位置
            scaled_x = int(point.x() * scale_x)
            scaled_y = int(point.y() * scale_y)
            # 发射信号，传递点击位置
            self.clicked.emit(scaled_x, scaled_y)
            self.close()  # 关闭窗口

    def closeEvent(self, event):
        # 发射关闭信号
        self.closed.emit()
        event.accept()
