import sys
import cv2
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QLabel, QPushButton, 
                             QVBoxLayout, QHBoxLayout, QFileDialog, QMessageBox, QGroupBox,
                             QSlider, QTextEdit, QComboBox, QSpinBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QImage, QPixmap

class ColorRangeAdjuster(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("颜色范围调节工具")
        self.setGeometry(100, 100, 1200, 700)
        
        # 初始化变量
        self.image = None
        self.original_image = None
        self.mask = None
        self.lower_range = np.array([0, 0, 0])
        self.upper_range = np.array([179, 255, 255])
        
        self.init_ui()
        
    def init_ui(self):
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QHBoxLayout(central_widget)
        
        # 图像显示区域
        image_layout = QHBoxLayout()
        
        # 原图显示
        self.original_label = QLabel("原图")
        self.original_label.setAlignment(Qt.AlignCenter)
        self.original_label.setMinimumSize(400, 400)
        self.original_label.setStyleSheet("background-color: black;")
        
        # Mask显示
        self.mask_label = QLabel("Mask")
        self.mask_label.setAlignment(Qt.AlignCenter)
        self.mask_label.setMinimumSize(400, 400)
        self.mask_label.setStyleSheet("background-color: black;")
        
        image_layout.addWidget(self.original_label)
        image_layout.addWidget(self.mask_label)
        
        # 控制面板
        control_layout = QVBoxLayout()
        control_layout.setAlignment(Qt.AlignTop)
        
        # 加载图片按钮
        load_button = QPushButton("加载图片")
        load_button.clicked.connect(self.load_image)
        control_layout.addWidget(load_button)
        
        # 颜色范围控制组
        color_group = QGroupBox("颜色范围控制(HSV)")
        color_layout = QVBoxLayout()
        
        # 下限控制
        lower_layout = QVBoxLayout()
        lower_layout.addWidget(QLabel("Hue 下限"))
        self.h_low_slider = QSlider(Qt.Horizontal)
        self.h_low_slider.setRange(0, 179)
        self.h_low_slider.setValue(0)
        self.h_low_slider.valueChanged.connect(self.update_range)
        lower_layout.addWidget(self.h_low_slider)
        
        lower_layout.addWidget(QLabel("Saturation 下限"))
        self.s_low_slider = QSlider(Qt.Horizontal)
        self.s_low_slider.setRange(0, 255)
        self.s_low_slider.setValue(0)
        self.s_low_slider.valueChanged.connect(self.update_range)
        lower_layout.addWidget(self.s_low_slider)
        
        lower_layout.addWidget(QLabel("Value 下限"))
        self.v_low_slider = QSlider(Qt.Horizontal)
        self.v_low_slider.setRange(0, 255)
        self.v_low_slider.setValue(0)
        self.v_low_slider.valueChanged.connect(self.update_range)
        lower_layout.addWidget(self.v_low_slider)
        
        # 上限控制
        upper_layout = QVBoxLayout()
        upper_layout.addWidget(QLabel("Hue 上限"))
        self.h_high_slider = QSlider(Qt.Horizontal)
        self.h_high_slider.setRange(0, 179)
        self.h_high_slider.setValue(179)
        self.h_high_slider.valueChanged.connect(self.update_range)
        upper_layout.addWidget(self.h_high_slider)
        
        upper_layout.addWidget(QLabel("Saturation 上限"))
        self.s_high_slider = QSlider(Qt.Horizontal)
        self.s_high_slider.setRange(0, 255)
        self.s_high_slider.setValue(255)
        self.s_high_slider.valueChanged.connect(self.update_range)
        upper_layout.addWidget(self.s_high_slider)
        
        upper_layout.addWidget(QLabel("Value 上限"))
        self.v_high_slider = QSlider(Qt.Horizontal)
        self.v_high_slider.setRange(0, 255)
        self.v_high_slider.setValue(255)
        self.v_high_slider.valueChanged.connect(self.update_range)
        upper_layout.addWidget(self.v_high_slider)
        
        color_layout.addLayout(lower_layout)
        color_layout.addLayout(upper_layout)
        color_group.setLayout(color_layout)
        control_layout.addWidget(color_group)
        
        # 形态学操作控制组
        morph_group = QGroupBox("形态学操作")
        morph_layout = QVBoxLayout()
        
        # 形态学操作类型选择
        morph_type_layout = QHBoxLayout()
        morph_type_layout.addWidget(QLabel("操作类型:"))
        self.morph_type_combo = QComboBox()
        self.morph_type_combo.addItems(["OPEN", "CLOSE", "ERODE", "DILATE"])
        morph_type_layout.addWidget(self.morph_type_combo)
        morph_layout.addLayout(morph_type_layout)
        
        # 形态学操作次数
        morph_iter_layout = QHBoxLayout()
        morph_iter_layout.addWidget(QLabel("操作次数:"))
        self.morph_iter_spin = QSpinBox()
        self.morph_iter_spin.setRange(1, 10)
        self.morph_iter_spin.setValue(1)
        morph_iter_layout.addWidget(self.morph_iter_spin)
        morph_layout.addLayout(morph_iter_layout)
        
        # 结构元素大小
        kernel_size_layout = QHBoxLayout()
        kernel_size_layout.addWidget(QLabel("结构元素:"))
        self.kernel_size_spin = QSpinBox()
        self.kernel_size_spin.setRange(1, 20)
        self.kernel_size_spin.setValue(5)
        kernel_size_layout.addWidget(self.kernel_size_spin)
        morph_layout.addLayout(kernel_size_layout)
        
        morph_group.setLayout(morph_layout)
        control_layout.addWidget(morph_group)
        
        # 操作按钮
        process_button = QPushButton("应用形态学")
        process_button.clicked.connect(self.process_image)
        control_layout.addWidget(process_button)
        
        copy_button = QPushButton("复制当前范围")
        copy_button.clicked.connect(self.copy_range)
        control_layout.addWidget(copy_button)
        
        # 范围显示
        self.range_display = QTextEdit()
        self.range_display.setMaximumHeight(100)
        self.range_display.setReadOnly(True)
        control_layout.addWidget(QLabel("当前范围:"))
        control_layout.addWidget(self.range_display)
        
        # 添加到主布局
        main_layout.addLayout(image_layout)
        main_layout.addLayout(control_layout)
        
        # 更新范围显示
        self.update_range_display()
        
    def load_image(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "打开图片", "", 
                                                  "Image Files (*.png *.jpg *.bmp *.jpeg)")
        if file_name:
            # 使用 OpenCV 读取图像
            self.original_image = cv2.imdecode(np.fromfile(file_name, dtype=np.uint8), cv2.IMREAD_COLOR)
            if self.original_image is not None:
                self.image = self.original_image.copy()
                self.display_image()
            else:
                QMessageBox.warning(self, "错误", "无法加载图片")
    
    def display_image(self):
        if self.original_image is not None:
            # 显示原图
            try:
                rgb_image = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_image.shape
                bytes_per_line = ch * w
                q_img = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
                pixmap = QPixmap.fromImage(q_img)
                self.original_label.setPixmap(pixmap.scaled(self.original_label.size(), 
                                                           Qt.KeepAspectRatio, Qt.SmoothTransformation))
            except Exception as e:
                print(f"显示原图时出错: {e}")
            
            # 如果有mask则显示处理结果
            if self.mask is not None:
                try:
                    # 显示mask
                    h, w = self.mask.shape
                    q_mask = QImage(self.mask.data, w, h, w, QImage.Format_Grayscale8)
                    mask_pixmap = QPixmap.fromImage(q_mask)
                    self.mask_label.setPixmap(mask_pixmap.scaled(self.mask_label.size(),
                                                               Qt.KeepAspectRatio, Qt.SmoothTransformation))
                except Exception as e:
                    print(f"显示mask时出错: {e}")
            else:
                # 如果没有mask，显示原图
                try:
                    rgb_image = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2RGB)
                    h, w, ch = rgb_image.shape
                    bytes_per_line = ch * w
                    q_img = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
                    pixmap = QPixmap.fromImage(q_img)
                    self.mask_label.setPixmap(pixmap.scaled(self.mask_label.size(),
                                                           Qt.KeepAspectRatio, Qt.SmoothTransformation))
                except Exception as e:
                    print(f"显示原图(右侧)时出错: {e}")
    
    def update_range(self):
        # 更新颜色范围
        self.lower_range = np.array([
            self.h_low_slider.value(),
            self.s_low_slider.value(),
            self.v_low_slider.value()
        ])
        
        self.upper_range = np.array([
            self.h_high_slider.value(),
            self.s_high_slider.value(),
            self.v_high_slider.value()
        ])
        
        self.update_range_display()
        
        # 如果已有图像，则实时更新mask
        if self.original_image is not None:
            self.create_mask()
            # 应用形态学操作
            self.apply_morphology()
            self.display_image()
    
    def update_range_display(self):
        range_text = f"Lower: [{self.lower_range[0]}, {self.lower_range[1]}, {self.lower_range[2]}]\n"
        range_text += f"Upper: [{self.upper_range[0]}, {self.upper_range[1]}, {self.upper_range[2]}]"
        self.range_display.setText(range_text)
    
    def create_mask(self):
        if self.original_image is not None:
            try:
                # 转换到HSV色彩空间
                hsv = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2HSV)
                # 创建mask
                self.mask = cv2.inRange(hsv, self.lower_range, self.upper_range)
            except Exception as e:
                print(f"创建mask时出错: {e}")
                self.mask = None
    
    def apply_morphology(self):
        """应用形态学操作"""
        if self.mask is not None:
            try:
                # 获取形态学参数
                morph_type = self.morph_type_combo.currentText()
                iterations = self.morph_iter_spin.value()
                kernel_size = self.kernel_size_spin.value()
                
                # 创建结构元素
                kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
                
                # 根据选择的应用形态学操作
                if morph_type == "OPEN":
                    self.mask = cv2.morphologyEx(self.mask, cv2.MORPH_OPEN, kernel, iterations=iterations)
                elif morph_type == "CLOSE":
                    self.mask = cv2.morphologyEx(self.mask, cv2.MORPH_CLOSE, kernel, iterations=iterations)
                elif morph_type == "ERODE":
                    self.mask = cv2.erode(self.mask, kernel, iterations=iterations)
                elif morph_type == "DILATE":
                    self.mask = cv2.dilate(self.mask, kernel, iterations=iterations)
            except Exception as e:
                print(f"形态学操作时出错: {e}")
    
    def process_image(self):
        if self.original_image is None:
            QMessageBox.warning(self, "警告", "请先加载图片")
            return
            
        # 创建mask
        self.create_mask()
        
        # 应用形态学操作
        self.apply_morphology()
        
        # 更新显示
        self.display_image()
    
    def copy_range(self):
        if self.original_image is None:
            QMessageBox.warning(self, "警告", "请先加载图片")
            return
            
        # 复制范围到剪贴板
        clipboard = QApplication.clipboard()
        range_text = f"lower_range = np.array([{self.lower_range[0]}, {self.lower_range[1]}, {self.lower_range[2]}])\n"
        range_text += f"upper_range = np.array([{self.upper_range[0]}, {self.upper_range[1]}, {self.upper_range[2]}])"
        clipboard.setText(range_text)
        
        QMessageBox.information(self, "成功", "颜色范围已复制到剪贴板")

def main():
    app = QApplication(sys.argv)
    window = ColorRangeAdjuster()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()