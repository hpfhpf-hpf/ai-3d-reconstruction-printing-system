import cv2
import numpy as np

from common.transform import imread
from common.utils.objUtils import cloud_as_obj, obj_to_stl
from config import mask_temp_img, points_temp_img


def calibration_from_frame(img):
    """
        读取图片并检测物品位置，返回包围物品的矩形四个顶点坐标

        参数:
            image_path: 图片路径

        返回:
        （顺时针顺序：左上、右上、右下、左下）
            矩形四个顶点坐标列表，格式为[(x1,y1), (x2,y2), (x3,y3), (x4,y4)]
            若未检测到物品则返回None
        """
    # 2. 转换为灰度图
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 3. 去除背景中的高亮小点（阈值分割）
    # 假设背景黑色接近0，高亮噪点亮度较高，物品亮度介于两者之间
    _, thresh = cv2.threshold(gray, 10, 255, cv2.THRESH_BINARY)  # 分离出亮度>10的区域（含物品和噪点）

    # 4. 形态学操作去除小噪点（先腐蚀后膨胀）
    kernel = np.ones((3, 3), np.uint8)
    # 腐蚀：去除小高亮点
    eroded = cv2.erode(thresh, kernel, iterations=1)
    # 膨胀：恢复物品轮廓
    dilated = cv2.dilate(eroded, kernel, iterations=1)

    # 5. 寻找轮廓（只保留最外层轮廓）
    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # 6. 筛选最大轮廓（假设物品是最大的非背景区域）
    if not contours:
        return None  # 未检测到轮廓

    # 按轮廓面积排序，取最大的轮廓
    max_contour = max(contours, key=cv2.contourArea)

    # 7. 计算最小外接矩形
    x, y, w, h = cv2.boundingRect(max_contour)

    # 8. 定义矩形四个顶点（顺时针顺序：左上、左下,右下, 右上、、）
    rect_points = [
        (x, y),
        (x, y + h),
        (x + w, y + h),
        (x + w, y),
    ]

    return rect_points


def process_frame(img, precision=15):
    """
    提取轮廓点 (Extract contour points)
    """
    # 参数校验 (Parameter validation)
    if precision < 2:
        raise ValueError("precision必须大于等于2")
    h, w = img.shape[:2]
    # cv2.imwrite('./test.jpg', img)
    # 转换为HSV并创建白色区域掩码
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    # 定义红色范围
    #
    # 范围1：暗红到浅红
    lower_red1 = np.array([0, 20, 230])
    upper_red1 = np.array([10, 100, 255])
    # 范围2：品红到浅红
    lower_red2 = np.array([150, 0, 170])
    upper_red2 = np.array([180, 190, 255])

    mask_red1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask_red2 = cv2.inRange(hsv, lower_red2, upper_red2)
    mask = cv2.bitwise_or(mask_red1, mask_red2)  # 合并两个红色区间

    # cv2.imshow('mask', mask)
    cv2.imwrite(mask_temp_img, mask)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    processed_mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, 2)
    # cv2.imshow('processed_mask', processed_mask)
    # 逐行提取白色区域的中心点
    rows = np.arange(processed_mask.shape[0])
    center_indices = np.full_like(rows, -1)  # 初始化为-1表示无效值

    for row in rows:
        # 获取当前行的所有白色像素列坐标
        cols = np.where(processed_mask[row] > 0)[0]
        if cols.size > 0:
            # 计算线宽中心
            left = cols[0]
            right = cols[-1]
            center = (left + right) // 2
            center_indices[row] = center

    # 筛选有效点（中心点存在的行）
    valid_mask = center_indices != -1
    valid_indices = center_indices[valid_mask]
    valid_rows = rows[valid_mask]
    convert_points = list(zip(valid_indices, valid_rows))

    if len(convert_points) == 0:
        return []

    # 去除离x轴均值太远的点（超出15%图像宽度）
    x_mean = np.mean([p[0] for p in convert_points])
    for i in range(len(convert_points) - 1, -1, -1):
        if abs(convert_points[i][0] - x_mean) > 0.15 * w:
            convert_points.pop(i)
    # 检查y坐标分布是否足够分散（需大于10%图像高度）
    try:
        ys = [p[1] for p in convert_points]
        if np.max(ys) - np.min(ys) < 0.2 * h:
            return []
    except Exception as e:
        return []

    # 如果点数少于precision的20%，则跳过
    if len(convert_points) < precision * 0.2:
        return []

    # 如果点数少于precision，直接返回所有点
    if len(convert_points) < precision:
        return convert_points

    # 采样点以满足precision要求
    indices = np.linspace(0, len(convert_points) - 1, precision, dtype=int)
    points = [convert_points[i] for i in indices]
    # mask转rgb
    for i, point in enumerate(points):
        cv2.circle(img, (int(point[0]), int(abs(point[1]))), 3, (0, 255, 0), -1)
    # 图像点处理符合轮廓点 - 反转单列点云
    cv2.imwrite(points_temp_img, img)
    top = min([point[1] for point in convert_points])
    max_height = max([point[1] for point in convert_points]) - top

    # cv2.imshow("Laser Stripe Points", img)

    # cv2.waitKey(0)
    return [(abs(point[0] - w / 2), abs(point[1] - top - max_height)) for point in points]


def convert_to_cloud(points, angle):
    """
    将二维点和单个角度转换为圆柱坐标系
    :param points: 二维点的列表，每个点是一个二元组 (x, y)
    :param angle: 单个角度，单位为度
    :return: 圆柱坐标系中的点列表，每个点是一个三元组 (r, theta, z)，theta 单位为弧度
    """
    cylindrical_points = []
    theta = np.radians(angle)
    for point in points:
        px, py = point
        r = px
        x = r * np.cos(theta)
        z = py
        y = r * np.sin(theta)
        cylindrical_points.append((round(x, 2), round(y, 2), round(z, 2)))
    return cylindrical_points


def cloud_to_vefa(point_cloud, split_len):
    """
    将所有点云按规定切分
    """
    vertices = point_cloud

    top_points = []
    bottom_points = []
    split_point_cloud = []
    sp_len = 1
    # 生成切分点 将顶部和底部的点单独区分开
    for i in range(len(split_len)):
        split_point_cloud.append(list(range(sp_len, sp_len + split_len[i])))
        top_points.append(sp_len)
        sp_len += split_len[i]
        bottom_points.append(sp_len - 1)

    faces = []
    # 点云行数
    point_row = len(split_point_cloud)
    # 遍历生成三角形面
    for i in range(point_row):
        curr_length = len(split_point_cloud[i])  # 当前行点数

        next_row = (i + 1) % point_row  # % point_row 确保索引在有效范围内
        next_length = len(split_point_cloud[next_row])

        last_row = (i - 1 + point_row) % point_row
        last_length = len(split_point_cloud[last_row])
        for j in range(curr_length - 1):
            v1 = split_point_cloud[i][j]
            v2 = split_point_cloud[i][j + 1]
            v3 = split_point_cloud[next_row][min(j, next_length - 1)]
            v4 = split_point_cloud[last_row][min(j + 1, last_length - 1)]
            faces.extend([(v1, v2, v3), (v1, v2, v4)])
    # 额外在添加顶点与底点
    # 获取最大高度
    max_height = max([point[2] for point in point_cloud])
    top_center = (0, 0, max_height)
    bottom_center = (0, 0, 0)

    vertices = np.vstack((vertices, bottom_center, top_center))
    bottom_index = vertices.shape[0] - 1
    top_index = vertices.shape[0]

    # 遍历封顶与封底
    for i in range(len(top_points)):
        faces.append((top_index, top_points[i], top_points[(i + 1) % len(top_points)]))
    for i in range(len(bottom_points)):
        faces.append((bottom_index, bottom_points[i], bottom_points[(i + 1) % len(bottom_points)]))
    return vertices, faces


if __name__ == '__main__':
    img = imread(r'D:\Heart_Cat\学习类\比赛类\大创项目\树莓派\激光扫描建模仪\.temp\img.jpg')
    process_frame(img)