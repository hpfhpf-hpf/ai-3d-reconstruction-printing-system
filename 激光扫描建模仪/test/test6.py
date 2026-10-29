import os
import sys
import time
from common.transform import imread
import cv2
from PyQt5 import QtWidgets
from common.utils.scanUtils import cloud_to_vefa, process_frame, convert_to_cloud
from common.utils.objUtils import obj_to_stl
from ui.pyUi.Plots3DWidgt import PointCloud3DWidget
from common.utils import objUtils

precision = 30
rotary_center = None
rotary_radius_img = 500  # px
angle = 0

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    plot_3dd_widgt = PointCloud3DWidget()
    precision = 30

    plot_3dd_widgt.show()
    path = r'D:\Heart_Cat\学习类\比赛类\大创项目\树莓派\激光扫描建模仪\test\frame'
    save_path = r'D:\Heart_Cat\学习类\比赛类\大创项目\树莓派\激光扫描建模仪\save'
    file_names = os.listdir(path)
    # while True:
    for i in range(0, 360, 4):
        frame = imread(os.path.join(path, file_names[i]))
        # 截取上2/3部分
        current_frame = frame[:int(frame.shape[0] / 3 * 2), :]
        rotary_center = int(current_frame.shape[1] / 2)
        points = process_frame(current_frame, precision)
        # 在图上用绿色点标出
        for point in points:
            cv2.circle(current_frame, (int(point[0]), int(point[1])), 5, (0, 255, 0), -3)
        cv2.imshow("frame", current_frame)
        cv2.waitKey(0)
        if len(points) < 2:
            continue
        min_y = min(p[1] for p in points)
        new_points = [(point[0] - rotary_center, point[1] - min_y) for point in points]
        po = convert_to_cloud(new_points, i)
        plot_3dd_widgt.update_plot(po)
    # plot_3dd_widgt.clear()

    points, lens = plot_3dd_widgt.get_points()
    v, f = cloud_to_vefa(points, lens)
    objUtils.cloud_as_obj(v, f, save_path, True)
    print(f"点云已保存为 {save_path}")
    r = app.exec_()
    sys.exit(r)

    pass
