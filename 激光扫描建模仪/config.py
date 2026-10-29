import os

import numpy as np

src_path = os.path.dirname(os.path.abspath(__file__))

colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 140, 0)]
# ['左上', '左下', '右下', '右上']
points = np.array([[0, 0], [0, 480], [640, 480], [640, 0]], dtype=np.int32)
server_ip = "192.168.235.107"

# ===== 昇腾(Ascend)推理服务配置 =====
# 推理模式: 'ascend' 远程昇腾NPU推理 / 'onnx' 本地onnxruntime推理
infer_mode = "ascend"
# 昇腾推理服务地址与端口
ascend_server_ip = "192.168.235.110"
ascend_server_port = 5000
# 远程推理超时(秒)
ascend_timeout = 30
# 昇腾侧 OM 模型路径(部署在昇腾设备上)
ascend_om_model_path = "point_netG.om"

save_path = os.path.join(src_path, r"save")
temp_path = os.path.join(src_path, r".temp")
obj_temp_path = os.path.join(temp_path, "temp.obj")
stl_temp_path = os.path.join(temp_path, "temp.stl")
model_fit_path = os.path.join(temp_path, r"model_fit.obj")
points_temp_img = os.path.join(temp_path, r"points.jpg")
mask_temp_img = os.path.join(temp_path, r"mask.jpg")
img_tmep_img = os.path.join(temp_path, r"img.jpg")
points_temp_path = os.path.join(temp_path, r"points.txt")


def createSave():
    global save_path
    if not os.path.exists(save_path):
        os.makedirs(save_path)
    return save_path


def getPointsTempPath():
    global points_temp_path
    return points_temp_path


def getSavePath():
    global save_path
    return save_path


def createTemp():
    global temp_path
    if not os.path.exists(temp_path):
        os.makedirs(temp_path)
    return temp_path


def getObjTempPath():
    global obj_temp_path
    return obj_temp_path


def getStlTempPath():
    global stl_temp_path
    return stl_temp_path


def getPoints():
    global points
    return points


def getPoint(index):
    global points
    return points[index]


def setPoints(points_np):
    global points
    for i in range(len(points)):
        points[i] = points_np[i]


def setOnePoint(x, y, index):
    global points
    points[index] = [x, y]


def getColor(index):
    global colors
    return colors[index]


def getColors():
    global colors
    return colors


def clear_all():
    global temp_path
    files = os.listdir(temp_path)
    for file in files:
        file_path = os.path.join(temp_path, file)
        os.remove(file_path)


def get_server_ip():
    global server_ip
    return server_ip
