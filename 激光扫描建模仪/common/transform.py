import os

import cv2
import numpy as np



def imread(path):
    return cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)


def four_point_transform(image, pts):
    """
    四点透视变换函数
    :param image: 输入图像 (numpy数组)
    :param pts: 包含四个点的numpy数组，形状为(4, 2)
    :return: 变换后的图像
    """
    # 将点排序为：左上，右上，右下，左下
    rect = order_points(pts)
    (tl, tr, br, bl) = rect
    # 计算新图像的宽度（取最大宽度）
    widthA = np.linalg.norm(br - bl)
    widthB = np.linalg.norm(tr - tl)
    maxWidth = max(int(widthA), int(widthB))

    # 计算新图像的高度（取最大高度）
    heightA = np.linalg.norm(tr - br)
    heightB = np.linalg.norm(tl - bl)
    maxHeight = max(int(heightA), int(heightB))

    # 定义目标点坐标
    dst = np.array([
        [0, 0],
        [maxWidth, 0],
        [maxWidth, maxHeight],
        [0, maxHeight]], dtype="float32")

    # 计算透视变换矩阵
    M = cv2.getPerspectiveTransform(rect, dst)

    # 应用透视变换
    warped = cv2.warpPerspective(image, M, (maxWidth, maxHeight))

    return warped


def order_points(pts):
    """
    对四个点进行排序：左上，右上，右下，左下
    """
    # 初始化坐标点矩阵
    rect = np.zeros((4, 2), dtype="float32")

    # 计算点的x+y之和，左上点之和最小，右下点之和最大
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]  # 左上
    rect[2] = pts[np.argmax(s)]  # 右下

    # 计算点之间的差值，右上点的差最小，左下点的差最大
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]  # 右上
    rect[3] = pts[np.argmax(diff)]  # 左下

    return rect


def draw_line(img, position, radius):
    img = img.copy()
    line_len = 30
    # 在图片的宽为position处向上画一条短直线
    cv2.line(img, (position, img.shape[0]),
             (position, 0),
             (0, 255, 255), 3)

    cv2.line(img,
             (min(position + radius, img.shape[1]), img.shape[0]),
             (min(position + radius, img.shape[1]), img.shape[0] - line_len),
             (0, 255, 0), 3)
    cv2.line(img,
             (max(position - radius, 0), img.shape[0]),
             (max(position - radius, 0), img.shape[0] - line_len),
             (0, 255, 0), 3)
    return img


def adjust_gamma(image, gamma=1.0):
    # 建立查找表，用于将输入像素值映射到调整后的像素值
    invGamma = 1.0 / gamma
    table = np.array([((i / 255.0) ** invGamma) * 255
                      for i in np.arange(0, 256)]).astype("uint8")

    # 使用查找表进行像素值映射
    return cv2.LUT(image, table)
