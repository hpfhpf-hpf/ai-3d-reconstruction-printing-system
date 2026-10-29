import os
import sys
import traceback

import cv2
import numpy as np
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtGui import QImage
from PyQt5.QtWidgets import QMessageBox, QFileDialog

from common.enum import PolicyEnum
from common.utils.emailUtils import EmailBody, is_qq_email
from common.utils.objUtils import mesh_save_as, get_stl_mesh, clear_temp_files, cloud_as_obj, read_mesh, obj_to_stl, \
    save_points_to_txt, smooth_mesh
from common.utils.qtUtils import create_sizePolicy, FontPreset, create_spaceItem
from common.utils.scanUtils import cloud_to_vefa, calibration_from_frame
from common.utils.serialUtils import SerialRaspberry
from config import getPoint, setPoints, setOnePoint, getPoints, getObjTempPath, getColors, getStlTempPath, \
    clear_all, \
    createTemp, createSave, getSavePath, get_server_ip, points_temp_img, mask_temp_img, getPointsTempPath
from thread_py import socket_thread, camera_thread, process_thread, serial_thread
from ui.pyUi import ImageUI, Plots3DWidgt
from ui.styleSheet import STYLE_SHEET

log_path = './log.txt'


class Ui_Scanner(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(STYLE_SHEET)
        self.serial = SerialRaspberry()
        self.process_thread = process_thread.ProcessThread(self.serial)  #
        self.process_thread.log.connect(self.log)
        self.process_thread.progress.connect(lambda x: self.set_progress(x, _type='scan'))
        self.fileSend_thread = socket_thread.FileSenderThread(get_server_ip())
        self.fileSend_thread.log.connect(self.log)
        self.fileSend_thread.progress.connect(lambda x: self.set_progress(x, _type='send'))

        self.serial_thread = serial_thread.SerialThread(self.serial)
        self.serial_thread.log.connect(self.log)
        self.serial_thread.trigger.connect(self.serial_trigger)
        self.serial_thread.start()

        self.show_mesh = None  # 当前展示的模型
        self.setupUi(self)
        self.camera_thread = None
        self.camera_load()
        self.imgShow_Ui = None
        self.email = EmailBody()
        # state 状态
        self.isScanning = False  # 是否正在扫描
        self.existModel = False  # 模型是否存在于视图

    def setupUi(self, Scanner_Ui):
        createTemp()
        createSave()
        Scanner_Ui.setObjectName("Scanner_Ui")
        Scanner_Ui.setWindowTitle("精扫细打")
        Scanner_Ui.showMaximized()
        sizePolicy_P_F = create_sizePolicy(PolicyEnum.Preferred_Fixed)
        sizePolicy_E_P = create_sizePolicy(PolicyEnum.Expanding_Preferred)
        sizePolicy_F_F = create_sizePolicy(PolicyEnum.Fixed_Fixed)
        sizePolicy_E_E = create_sizePolicy(PolicyEnum.Expanding_Expanding)
        sizePolicy_F_P = create_sizePolicy(PolicyEnum.Fixed_Preferred)
        sizePolicy_P_P = create_sizePolicy(PolicyEnum.Preferred_Preferred)
        font_size10 = FontPreset.Size10.font
        font_size12 = FontPreset.Size12.font
        font_size14_yy = FontPreset.Size12_YY.font
        font_size16_wryh = FontPreset.Size16_WRYH.font
        font_size12_yy = FontPreset.Size12_YY.font
        spacer_Mi_E = create_spaceItem(PolicyEnum.Minimum_Expanding, False)
        spacer_Mi_P = create_spaceItem(PolicyEnum.Minimum_Preferred, False)
        spacer_E_Mi = create_spaceItem(PolicyEnum.Expanding_Minimum, True)
        spacer_P_Mi = create_spaceItem(PolicyEnum.Expanding_Minimum, True)

        self.centralwidget = QtWidgets.QWidget(Scanner_Ui)
        self.centralwidget.setObjectName("centralwidget")

        self.mainGridLayout = QtWidgets.QGridLayout(self.centralwidget)
        self.mainGridLayout.setObjectName("gridLayout")

        self.create_mode_gBox = QtWidgets.QGroupBox(self.centralwidget)
        self.create_mode_gBox.setObjectName("create_mode_gBox")
        self.create_mode_gBox.setTitle("生成模型预览")
        right_layout = QtWidgets.QVBoxLayout(self.create_mode_gBox)
        right_layout.setObjectName("gridLayout_3")
        h_layout = QtWidgets.QHBoxLayout()
        self.mask_show_label = QtWidgets.QLabel("掩码图片")
        self.mask_show_label.setProperty('class', 'show')
        self.mask_show_label.setSizePolicy(sizePolicy_E_P)
        h_layout.addWidget(self.mask_show_label)
        self.points_shwo_label = QtWidgets.QLabel("点云图片")
        self.points_shwo_label.setProperty('class', 'show')
        self.points_shwo_label.setSizePolicy(sizePolicy_E_P)
        h_layout.addWidget(self.points_shwo_label)
        right_layout.addLayout(h_layout, 4)
        self.pointCloud_widget = Plots3DWidgt.PointCloud3DWidget(self)
        self.process_thread.cloud_points.connect(self.pointCloud_widget.update_plot)
        right_layout.addWidget(self.pointCloud_widget, 5)
        label = QtWidgets.QLabel("--   进度条   --")
        label.setAlignment(QtCore.Qt.AlignCenter)
        right_layout.addWidget(label, 1)
        self.progressBar = QtWidgets.QProgressBar(self)
        self.progressBar.setValue(0)
        self.progressBar.setObjectName("progressBar")
        right_layout.addWidget(self.progressBar, 1)

        save_layout = QtWidgets.QHBoxLayout()
        self.save_btn = QtWidgets.QPushButton("保存")
        self.save_btn.clicked.connect(self.save_model)
        save_layout.addWidget(self.save_btn)

        self.save_way_cbox = QtWidgets.QComboBox(self)
        self.save_way_cbox.addItems(["本地", "邮箱"])
        self.save_way_cbox.currentIndexChanged.connect(self.check_save_way)
        save_layout.addWidget(self.save_way_cbox)

        self.save_road_edit = QtWidgets.QLineEdit(f'{getSavePath()}')
        self.save_road_edit.setSizePolicy(sizePolicy_F_F)
        save_layout.addWidget(self.save_road_edit)

        self.select_save_btn = QtWidgets.QPushButton("...")
        self.select_save_btn.clicked.connect(self.select_save)
        save_layout.addWidget(self.select_save_btn)

        right_layout.addLayout(save_layout, 1)

        create_show_layout = QtWidgets.QHBoxLayout()
        self.create_model_btn = QtWidgets.QPushButton("创建模型")
        self.create_model_btn.clicked.connect(self.create_model)
        create_show_layout.addWidget(self.create_model_btn)

        self.show_model_btn = QtWidgets.QPushButton("显示模型")
        self.show_model_btn.clicked.connect(self.show_model)
        create_show_layout.addWidget(self.show_model_btn)

        right_layout.addLayout(create_show_layout)

        self.loadModel_btn = QtWidgets.QPushButton("加载模型")
        self.loadModel_btn.clicked.connect(self.select_load_model)
        right_layout.addWidget(self.loadModel_btn)
        self.mainGridLayout.addWidget(self.create_mode_gBox, 0, 3, 4, 1)
        self.photo_gBox = QtWidgets.QGroupBox(self.centralwidget)
        self.photo_gBox.setTitle("拍摄画面")
        photo_layout = QtWidgets.QHBoxLayout(self.photo_gBox)
        orig_label_layout = QtWidgets.QVBoxLayout()
        self.camera_orig_label = QtWidgets.QLabel()
        self.camera_orig_label.setAlignment(QtCore.Qt.AlignCenter)
        self.camera_orig_label.setSizePolicy(sizePolicy_E_E)
        self.camera_orig_label.setStyleSheet("background-color:rgb(128, 128, 128)")
        orig_label_layout.addWidget(self.camera_orig_label)
        label = QtWidgets.QLabel("原始画面")
        label.setAlignment(QtCore.Qt.AlignCenter)
        orig_label_layout.addWidget(label)
        photo_layout.addLayout(orig_label_layout)

        line = QtWidgets.QFrame(self.photo_gBox)
        line.setFrameShape(QtWidgets.QFrame.VLine)
        line.setFrameShadow(QtWidgets.QFrame.Sunken)
        line.setObjectName("line")
        photo_layout.addWidget(line)

        fit_label_layout = QtWidgets.QVBoxLayout()
        self.camera_fit_label = QtWidgets.QLabel()
        self.camera_fit_label.setAlignment(QtCore.Qt.AlignCenter)
        self.camera_fit_label.setSizePolicy(sizePolicy_E_E)
        self.camera_fit_label.setStyleSheet("background-color:rgb(128, 128, 128)")
        fit_label_layout.addWidget(self.camera_fit_label)
        label = QtWidgets.QLabel("调节后的画面")
        label.setAlignment(QtCore.Qt.AlignCenter)
        fit_label_layout.addWidget(label)
        photo_layout.addLayout(fit_label_layout)

        # self.camera_focusing_line = QtWidgets.QSlider()
        # self.camera_focusing_line.setOrientation(QtCore.Qt.Horizontal)
        # self.camera_focusing_line.setRange(1, 1023)
        # self.mainGridLayout.addWidget(self.camera_focusing_line, 2, 0, 1, 1)

        func_gBox = QtWidgets.QGroupBox("器件开关")
        some_layout = QtWidgets.QHBoxLayout(func_gBox)
        self.ray_run_btn = QtWidgets.QPushButton("红外线: 关")
        self.ray_run_btn.clicked.connect(lambda: self.equipment(self.ray_run_btn))
        some_layout.addWidget(self.ray_run_btn)
        self.door_open_btn = QtWidgets.QPushButton("门: 关")
        self.door_open_btn.clicked.connect(lambda: self.equipment(self.door_open_btn))
        some_layout.addWidget(self.door_open_btn)
        self.stop_btn = QtWidgets.QPushButton('重置')
        self.stop_btn.clicked.connect(lambda: self.equipment(self.stop_btn))
        some_layout.addWidget(self.stop_btn)

        self.mainGridLayout.addWidget(func_gBox, 1, 0, 2, 1)

        self.mainGridLayout.addWidget(self.photo_gBox, 3, 0, 1, 1)

        self.param_gBox = QtWidgets.QGroupBox("参数调节")
        self.paramGridLayout = QtWidgets.QGridLayout(self.param_gBox)
        self.paramGridLayout.setObjectName("gridLayout_2")

        self.rebuild_btn = QtWidgets.QPushButton("3D\n模型\n""重建")
        self.rebuild_btn.setSizePolicy(sizePolicy_E_E)
        self.rebuild_btn.clicked.connect(self.rebuild_model)
        self.rebuild_btn.setFont(font_size12_yy)
        self.rebuild_btn.setEnabled(False)
        self.paramGridLayout.addWidget(self.rebuild_btn, 5, 3, 1, 1)

        # 清除模型按钮
        self.clear_model_btn = QtWidgets.QPushButton("清除\n模型")
        self.clear_model_btn.setSizePolicy(sizePolicy_F_P)
        self.clear_model_btn.clicked.connect(self.clear_model)
        self.clear_model_btn.setFont(font_size12_yy)
        self.clear_model_btn.setEnabled(False)
        self.paramGridLayout.addWidget(self.clear_model_btn, 5, 4, 1, 1)

        self.auto_calibration_btn = QtWidgets.QPushButton("自动校准")
        self.auto_calibration_btn.clicked.connect(self.auto_calibration)
        self.auto_calibration_btn.setSizePolicy(sizePolicy_F_P)
        self.auto_calibration_btn.setFont(font_size12_yy)
        self.paramGridLayout.addWidget(self.auto_calibration_btn, 6, 3, 1, 1)

        self.close_btn = QtWidgets.QPushButton("关闭")
        self.close_btn.clicked.connect(self.close)
        self.close_btn.setSizePolicy(sizePolicy_F_P)
        self.close_btn.setFont(font_size12_yy)
        self.paramGridLayout.addWidget(self.close_btn, 6, 4, 1, 1)

        self.horizontalLayout_4 = QtWidgets.QHBoxLayout()

        alignment = QtCore.Qt.AlignLeading | QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter
        self.info_label = QtWidgets.QLabel("等待扫描...")
        self.info_label.setSizePolicy(sizePolicy_P_P)
        self.info_label.setAlignment(alignment)
        self.info_label.setFont(font_size14_yy)
        self.info_label.setStyleSheet("background-color:rgb(216, 216, 216);border:1px solid black;color:red")
        info_hor_layout = QtWidgets.QHBoxLayout()
        info_hor_layout.addWidget(self.info_label, 5)
        config_layout = QtWidgets.QGridLayout()
        config_layout.setAlignment(alignment)
        self.scan_points_sbox = QtWidgets.QSpinBox(self)
        self.scan_points_sbox.valueChanged.connect(self.process_thread.set_scan_num_points)
        config_layout.addWidget(QtWidgets.QLabel('每次采取点数'), 0, 0, 1, 1)
        config_layout.addWidget(self.scan_points_sbox, 0, 1, 1, 1)
        self.scan_points_sbox.setValue(25)

        self.scan_resolution = QtWidgets.QDoubleSpinBox(self)
        self.scan_resolution.valueChanged.connect(self.process_thread.set_scan_resolution)
        self.scan_resolution.setSingleStep(1)
        self.scan_resolution.setRange(1, 8)
        self.scan_resolution.setValue(8)
        config_layout.addWidget(QtWidgets.QLabel('每n步扫描'), 1, 0, 1, 1)
        config_layout.addWidget(self.scan_resolution, 1, 1, 1, 1)
        config_layout.addWidget(QtWidgets.QLabel('扫描圈数'), 2, 0, 1, 1)
        self.scan_epoch_sbox = QtWidgets.QSpinBox(self)
        self.scan_epoch_sbox.setMinimum(1)
        self.scan_epoch_sbox.valueChanged.connect(self.process_thread.set_scan_epoch)
        self.scan_epoch_sbox.setValue(1)
        self.scan_epoch_sbox.setMaximum(10)
        config_layout.addWidget(self.scan_epoch_sbox, 2, 1, 1, 1)
        w = 640
        h = 480
        sliding_layout = QtWidgets.QVBoxLayout()
        center_layout = QtWidgets.QHBoxLayout()
        center_layout.addWidget(QtWidgets.QLabel('转盘中心校准'))
        self.rotary_center_slider = QtWidgets.QSlider()
        self.rotary_center_slider.setOrientation(QtCore.Qt.Horizontal)  # 横向
        self.rotary_center_slider.setRange(int(w * 0.3), int(w * 0.7))
        self.rotary_center_slider.setValue(int(w * 0.5))
        center_layout.addWidget(self.rotary_center_slider)
        sliding_layout.addLayout(center_layout)

        radis_layout = QtWidgets.QHBoxLayout()
        radis_layout.addWidget(QtWidgets.QLabel('转盘校准'))
        self.rotary_radius_slider = QtWidgets.QSlider()
        self.rotary_radius_slider.setOrientation(QtCore.Qt.Horizontal)  # 横向
        self.rotary_radius_slider.setRange(0, int(w * 0.5))
        self.rotary_radius_slider.setValue(int(w * 0.3))
        radis_layout.addWidget(self.rotary_radius_slider)
        sliding_layout.addLayout(radis_layout)

        rotary_top_layout = QtWidgets.QHBoxLayout()
        rotary_top_layout.addWidget(QtWidgets.QLabel('转盘顶部校准'))
        self.rotary_top_slider = QtWidgets.QSlider()
        self.rotary_top_slider.setOrientation(QtCore.Qt.Horizontal)
        self.rotary_top_slider.setRange(0, h)
        self.rotary_radius_slider.setValue(0)
        rotary_top_layout.addWidget(self.rotary_top_slider)
        sliding_layout.addLayout(rotary_top_layout)

        rotary_bottom_layout = QtWidgets.QHBoxLayout()
        rotary_bottom_layout.addWidget(QtWidgets.QLabel('转盘底部校准'))
        self.rotary_bottom_slider = QtWidgets.QSlider()
        self.rotary_bottom_slider.setOrientation(QtCore.Qt.Horizontal)
        self.rotary_bottom_slider.setRange(0, h)
        self.rotary_bottom_slider.setValue(h)
        rotary_bottom_layout.addWidget(self.rotary_bottom_slider)
        sliding_layout.addLayout(rotary_bottom_layout)

        info_hor_layout.addLayout(config_layout)
        info_hor_layout.addLayout(sliding_layout)

        self.paramGridLayout.addLayout(info_hor_layout, 1, 0, 4, 5)

        self.scan_btn = QtWidgets.QPushButton("开始扫描")
        self.scan_btn.clicked.connect(self.start_scan)
        self.scan_btn.setFont(font_size12_yy)
        self.scan_btn.setSizePolicy(sizePolicy_E_E)
        self.paramGridLayout.addWidget(self.scan_btn, 5, 2, 1, 1)

        self.reCamera_btn = QtWidgets.QPushButton("重加载摄像头")
        self.reCamera_btn.clicked.connect(self.camera_load)
        self.reCamera_btn.setFont(font_size12_yy)
        self.reCamera_btn.setSizePolicy(sizePolicy_E_E)
        self.paramGridLayout.addWidget(self.reCamera_btn, 6, 2, 1, 1)

        self.horizontalLayout_6 = QtWidgets.QHBoxLayout()
        self.horizontalLayout_6.setContentsMargins(-1, 0, -1, 0)
        self.horizontalLayout_6.setObjectName("horizontalLayout_6")
        self.horizontalLayout_6.addItem(spacer_P_Mi)
        self.verticalLayout = QtWidgets.QVBoxLayout()
        self.verticalLayout.setObjectName("verticalLayout")
        self.verticalLayout.addItem(spacer_Mi_P)

        label = QtWidgets.QLabel("透视变换点")
        label.setFont(font_size12)
        label.setSizePolicy(sizePolicy_P_F)
        self.verticalLayout.addWidget(label)

        self.perspective_run_cbox = QtWidgets.QCheckBox("启用")
        self.perspective_run_cbox.setSizePolicy(sizePolicy_P_F)
        self.perspective_run_cbox.setFont(font_size12)

        self.perspective_run_cbox.setLayoutDirection(QtCore.Qt.RightToLeft)
        self.perspective_run_cbox.setChecked(True)
        self.verticalLayout.addWidget(self.perspective_run_cbox)

        self.resetPoints_btn = QtWidgets.QPushButton()
        self.resetPoints_btn.clicked.connect(self.resetPoints)
        self.resetPoints_btn.setText("重置点")
        self.resetPoints_btn.setSizePolicy(sizePolicy_P_F)
        self.resetPoints_btn.setFont(font_size12)
        self.verticalLayout.addWidget(self.resetPoints_btn)

        self.verticalLayout.addItem(spacer_Mi_P)
        self.horizontalLayout_6.addLayout(self.verticalLayout)
        self.horizontalLayout_6.addItem(spacer_P_Mi)
        self.verticalLayout_3 = QtWidgets.QVBoxLayout()
        self.verticalLayout_3.setContentsMargins(6, -1, -1, -1)
        self.verticalLayout_3.setObjectName("verticalLayout_3")

        direct = ['左上', '左下', '右下', '右上']
        for i, color in enumerate(getColors()):
            color_label = QtWidgets.QLabel(self.param_gBox)
            color_label.setStyleSheet("  padding-top:7px; padding-bottom:7px;")
            color_label.setFont(font_size14_yy)
            color_label.setText(f"●{direct[i]}")
            color_label.setStyleSheet(f"color:rgb{color}")
            self.verticalLayout_3.addWidget(color_label)

        self.verticalLayout_3.addItem(spacer_P_Mi)
        self.horizontalLayout_6.addLayout(self.verticalLayout_3)

        self.perspective_points_list = QtWidgets.QListWidget(self)
        self.perspective_points_list.setFont(font_size10)
        self.perspective_points_list.setVerticalScrollMode(QtWidgets.QAbstractItemView.ScrollPerItem)
        self.perspective_points_list.setMovement(QtWidgets.QListView.Static)
        self.perspective_points_list.setFlow(QtWidgets.QListView.TopToBottom)
        self.perspective_points_list.setResizeMode(QtWidgets.QListView.Fixed)
        self.perspective_points_list.setLayoutMode(QtWidgets.QListView.SinglePass)
        self.perspective_points_list.itemDoubleClicked.connect(self.select_point)
        for _ in range(4):
            self.perspective_points_list.addItem(QtWidgets.QListWidgetItem())
        self.horizontalLayout_6.addWidget(self.perspective_points_list)

        self.points_tip_label = QtWidgets.QLabel("<html><head/><body><p><span style=\" font-size:11pt; "
                                                 "font-style:italic;\">双击<br/>左侧<br/>调整<br/>"
                                                 "拍摄<br/>物品<br/>倾斜</span></p></body></html>")
        self.points_tip_label.setSizePolicy(sizePolicy_E_P)
        self.points_tip_label.setStyleSheet("background-color:rgb(216, 216, 216);")
        self.horizontalLayout_6.addWidget(self.points_tip_label)
        self.horizontalLayout_6.addItem(spacer_E_Mi)

        self.paramGridLayout.addLayout(self.horizontalLayout_6, 5, 1, 3, 1)
        self.mainGridLayout.addWidget(self.param_gBox, 0, 0, 1, 2)

        Scanner_Ui.setCentralWidget(self.centralwidget)
        self.loadPoints()
        self.check_save_way(0)

    # 关闭窗口
    def closeEvent(self, event):
        clear_temp_files()
        reply = QMessageBox.question(self, '确认关闭', '你确定要关闭程序吗？',
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            clear_all()
            self.camera_thread.close()
            self.process_thread.close()
            self.serial_thread.stop()
            self.fileSend_thread.stop()
            event.accept()  # 接受关闭事件
        else:
            event.ignore()  # 忽略关闭事件

    def loadPoints(self):
        for idx in range(len(self.perspective_points_list)):
            self.perspective_points_list.item(idx).setText(f"{','.join(map(str, getPoint(idx)))}")

    # 重置点
    def resetPoints(self):
        self.camera_thread.reset_rotary()
        w, h, a = self.camera_thread.get_resolution(True)
        pts = np.array([(a, 0), (a, h), (w, h), (w, 0)], dtype=np.int32)
        setPoints(pts)
        self.loadPoints()
        self.rotary_center_slider.setValue(int(w/2))
        self.rotary_bottom_slider.setValue(int(h))
        self.rotary_radius_slider.setValue(int((w/2-a)))
        self.rotary_top_slider.setValue(0)

    def auto_calibration(self):
        _, fit_img = self.camera_thread.get_frame()
        calibration_points = calibration_from_frame(fit_img)
        pts = np.array(calibration_points)
        # 计算点的横向中心
        center = int((pts[1][0] + pts[2][0]) / 2)
        # 左上角的纵坐标-中心的绝对值
        radius = int(abs(pts[0][0] - center))
        top = int(pts[0][1])
        bottom = int(pts[1][1])
        self.rotary_center_slider.setValue(center)
        self.rotary_bottom_slider.setValue(bottom)
        self.rotary_radius_slider.setValue(radius)
        self.rotary_top_slider.setValue(top)
        self.camera_thread.set_rotary(center=center, radius=radius, top=top, bottom=bottom)
        setPoints(pts)
        self.loadPoints()

    def display_original(self, Qimg):
        pixmap = QtGui.QPixmap.fromImage(Qimg).scaled(self.camera_orig_label.size(),
                                                      QtCore.Qt.KeepAspectRatio,
                                                      QtCore.Qt.SmoothTransformation)
        self.camera_orig_label.setPixmap(pixmap)

    def display_transform(self, cv_img):
        Qimg = QImage(cv_img.data, cv_img.shape[1], cv_img.shape[0],
                      cv_img.strides[0], QImage.Format_RGB888).copy()
        pixmap = QtGui.QPixmap.fromImage(Qimg).scaled(self.camera_fit_label.size(),
                                                      QtCore.Qt.KeepAspectRatio,
                                                      QtCore.Qt.SmoothTransformation)
        self.process_thread.set_current_frame(cv_img.copy())
        self.camera_fit_label.setPixmap(pixmap)

    def modify_points(self, x, y, index):
        setOnePoint(x, y, index)
        self.loadPoints()
        self.imgShow_Ui = None

    def select_point(self, item):
        if self.imgShow_Ui is not None:
            return
        _x, _y = item.text().split(",")
        p = np.array([_x, _y], np.int32)
        index = np.where((getPoints() == p).all(axis=1))[0]
        frame_bgr, _ = self.camera_thread.get_frame()
        self.imgShow_Ui = ImageUI.ImageWindow(cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB))
        self.imgShow_Ui.clicked.connect(lambda x, y: self.modify_points(x, y, index))
        self.imgShow_Ui.closed.connect(lambda: setattr(self, 'imgShow_Ui', None))
        self.imgShow_Ui.show()

    def set_progress(self, progress, _type='scan'):
        self.progressBar.setValue(int(progress))
        if _type == 'scan':
            self.show_mask_points()
        if progress == 100:
            if _type == 'scan':
                self.scan_btn.setText("开始扫描")
                self.log("扫描完成.")
            if _type == 'send':
                self.create_model_btn.setText("创建模型")
                self.log("文件发送完成.")

    def camera_load(self):
        def change_point(x, a1):
            # a1: 0 中心 1 半径 2 顶 3 底
            self.camera_thread.set_rotary(x, a1)
            self.loadPoints()

        if self.camera_thread is not None:
            self.camera_thread.close()
        try:
            self.camera_orig_label.clear()
            self.camera_fit_label.clear()
            self.camera_thread = camera_thread.CameraThread()
            self.camera_thread.original_frame_signal.connect(self.display_original)
            self.camera_thread.transform_frame_signal.connect(self.display_transform)
            self.camera_thread.error_info.connect(self.log)
            self.camera_thread.start()

            # self.camera_focusing_line.setValue(int(self.camera_thread.focus))
            # self.camera_focusing_line.valueChanged.connect(self.camera_thread.set_focus)

            self.perspective_run_cbox.clicked.connect(self.camera_thread.set_transform)
            self.rotary_center_slider.valueChanged.connect(lambda x: change_point(x, 0))
            self.rotary_radius_slider.valueChanged.connect(lambda x: change_point(x, 1))
            self.rotary_top_slider.valueChanged.connect(lambda x: change_point(x, 2))
            self.rotary_bottom_slider.valueChanged.connect(lambda x: change_point(x, 3))
        except Exception as e:
            print(e)
            self.log("摄像头加载失败.")

    def check_model(self):
        self.clear_model_btn.setDisabled(not self.existModel)
        self.rebuild_btn.setDisabled(not self.existModel)

    def check_save_way(self, index):
        self.save_road_edit.setPlaceholderText("请输入保存路径" if index == 0 else "请输入邮箱")
        self.save_btn.setText("保存" if index == 0 else "发送")

    def start_scan(self):
        if self.process_thread.running:
            reply = QMessageBox.question(self, '扫描', '确定终止扫描吗?',
                                         QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                self.stop_scan()
                self.scan_btn.setText("开始扫描")
            return
        # self.camera_thread.is_recording = True   # 开启录像
        self.process_thread.rotary_center = self.rotary_center_slider.value()
        self.process_thread.rotary_radius = self.rotary_radius_slider.value()
        self.process_thread.start()
        self.scan_btn.setText("停止扫描")

    def equipment(self, btn):
        if btn == self.ray_run_btn:
            state = self.ray_run_btn.text().split(':')[1].strip()
            self.serial.send_data("laser:0" if state == '关' else "laser:1")
            self.ray_run_btn.setText(f"{btn.text().split(':')[0]}:{' 关' if state == '开' else ' 开'}")
        if btn == self.door_open_btn:
            state = self.door_open_btn.text().split(':')[1].strip()
            self.serial.send_data("door:1" if state == '关' else "door:0")

        if btn == self.stop_btn:
            reply = QMessageBox.question(self, '扫描', '确定重置扫描吗?',
                                         QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply != QMessageBox.Yes:
                return
            self.pointCloud_widget.clear()
            self.clear_model()
            self.progressBar.setValue(0)
            self.serial.send_data("motor:0")
            self.pointCloud_widget.clear()

    def stop_scan(self):
        self.process_thread.stop()

    def create_model(self):
        if self.existModel is False:
            points, splits = self.pointCloud_widget.get_points()
            if points is None:
                self.log("请先扫描点云.")
                return
            self.log("正在创建模型...")
            v, f = cloud_to_vefa(points, splits)
            save_points_to_txt(v, getPointsTempPath())
            try:
                cloud_as_obj(v, f, getObjTempPath())
            except Exception as e:
                self.log(str(e))
                return
            self.show_mesh = obj_to_stl()
            self.existModel = True
            self.log("模型创建成功.")
            self.create_model_btn.setText("发送模型")
        else:
            state = self.fileSend_thread.running
            if state:
                self.fileSend_thread.stop()
            else:
                self.fileSend_thread.start()
            self.create_model_btn.setText('停止发送' if state else '发送模型')
        self.check_model()

    def clear_model(self):
        if self.existModel is False:
            return
        reply = QMessageBox.question(self, '模型', '确定清除当前模型文件吗',
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.show_mesh = None
            self.existModel = False
            self.log("模型已清除.")
            self.create_model_btn.setText("创建模型")
            self.check_model()

    def rebuild_model(self):
        if self.show_mesh is None:
            self.log("请先创建模型。")
            return
        from PF_Net.pred_3d import predict_with_onnx
        points, splits = self.pointCloud_widget.get_points()
        txt = save_points_to_txt(points)
        out_file_path = predict_with_onnx(txt)
        self.show_mesh.fill_holes()
        self.show_mesh = smooth_mesh(self.show_mesh, method='laplacian')

        if points is None:
            self.log("点云错误.")
            return
        self.log("模型重建成功")

        mesh_save_as(self.show_mesh, getStlTempPath())

    def serial_trigger(self, key_word, value):
        if key_word == 'door':
            self.door_open_btn.setText(f"{self.door_open_btn.text().split(':')[0]}:{' 关' if value == '0' else ' 开'}")
        if key_word == 'scan':
            self.start_scan()
        if key_word == 'send':
            self.create_model()
        if key_word == 'angle':
            self.process_thread.set_angle(value)
        if key_word == 'error':
            self.log(value)

    def show_mask_points(self):
        self.mask_show_label.setPixmap(
            QtGui.QPixmap.fromImage(QImage(mask_temp_img)).scaled(
                self.mask_show_label.width(), self.mask_show_label.height()
            )
        )
        self.points_shwo_label.setPixmap(
            QtGui.QPixmap.fromImage(QImage(points_temp_img)).scaled(
                self.points_shwo_label.width(), self.points_shwo_label.height()
            )
        )

    def select_load_model(self):
        self.log("请选择要加载的模型文件.")
        path = QFileDialog.getOpenFileName(self, "选择模型文件", "", "3D模型文件 (*.obj *.stl *.ply);;")[0]
        if path == "":
            return
        self.show_mesh = read_mesh(path)
        self.existModel = True
        self.log("模型加载成功.")
        self.check_model()

    def show_model(self):
        if self.show_mesh is None:
            self.log("当前无模型")
        self.show_mesh.show(
            viewer='gl',  # 指定使用 OpenGL 后端
            resolution=(640, 640)
        )

    def log(self, msg):
        self.info_label.setText(msg)

    def save_model(self):
        if self.existModel is False:
            self.log("当前没有模型文件.")
            return
        load = self.save_road_edit.text()
        if load == "":
            self.log("请输入保存路径获邮箱.")
            return

        if self.save_way_cbox.currentIndex() == 0:
            if not os.path.exists(load):
                self.log("当前路径不存在.")
                return
            if not os.path.isdir(load):
                self.log("当前路径非文件夹.")
                return
            mesh_save_as(get_stl_mesh(), load)
        else:
            if not is_qq_email(load):
                self.save_road_edit.setStyleSheet("color: red;")
                self.log("当前邮箱格式错误.")
                return
            get_stl_mesh()
            stl_path = getStlTempPath()
            try:
                self.email.send_email(load, stl_path)
            except Exception as e:
                self.log(e)
                return
        self.log("模型已保存." if self.save_way_cbox.currentIndex() == 0 else "模型已发送.")

    def select_save(self):
        if self.save_way_cbox.currentIndex() == 1:
            self.save_road_edit.setStyleSheet("color: red;")
            self.log("当前请输入邮箱")
            return
        self.save_road_edit.setStyleSheet("color: black;")
        fd = QFileDialog.getExistingDirectory(self.centralwidget, "选择文件夹")
        if fd:
            self.save_road_edit.setText(fd)


def handleException(exc_type, exc_value, exc_traceback):
    if issubclass(exc_type, KeyboardInterrupt):
        return sys.__excepthook__(exc_type, exc_value, exc_traceback)
    exception = str("".join(traceback.format_exception(
        exc_type, exc_value, exc_traceback)))
    print(exception)
    dialog = QtWidgets.QDialog()
    # close对其进行删除操作
    dialog.setAttribute(QtCore.Qt.WA_DeleteOnClose)
    msg = QtWidgets.QMessageBox(dialog)
    msg.setIcon(QtWidgets.QMessageBox.Critical)
    msg.setText('程序异常,请联系管理员!')
    msg.setWindowTitle("系统异常提示")
    msg.setDetailedText(exception)
    msg.setStandardButtons(QtWidgets.QMessageBox.Ok)
    msg.exec_()


if __name__ == "__main__":

    r = None
    try:
        sys.excepthook = handleException
        app = QtWidgets.QApplication(sys.argv)
        ui = Ui_Scanner()
        ui.show()
        r = app.exec_()
        print("app exec:", r)
    except Exception as e:
        log_file = open(log_path, 'a')
        log_file.write(str(e))
        traceback.print_exc()
    sys.exit(r)
