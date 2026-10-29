import os

import numpy as np
import trimesh
from scipy.spatial import Delaunay, KDTree

from PF_Net.pred_3d import read_txt_points
from common.utils.objUtils import cloud_as_obj, smooth_mesh, mesh_save_as


def alpha_shapes(points, alpha=0.5):
    """
    使用Alpha Shapes算法从点云生成表面网格
    Alpha值控制细节程度：较小值产生更精细的网格，较大值产生更简化的网格
    """
    if len(points) < 4:
        raise ValueError("至少需要4个点才能构建Alpha Shapes")

    # 构建Delaunay三角剖分
    tri = Delaunay(points)

    def circumradius(p1, p2, p3):
        """计算三角形的外接圆半径"""
        # 边长
        a = np.linalg.norm(p2 - p3)
        b = np.linalg.norm(p1 - p3)
        c = np.linalg.norm(p1 - p2)

        # 半周长
        s = (a + b + c) / 2.0

        # 面积（海伦公式）
        area = np.sqrt(s * (s - a) * (s - b) * (s - c))

        # 避免除零错误
        if area < 1e-10:
            return float('inf')

        # 外接圆半径 = (a*b*c)/(4*面积)
        radius = (a * b * c) / (4.0 * area)
        return radius

    # 筛选符合alpha条件的三角形
    valid_simplices = []
    for simplex in tri.simplices:
        # 获取三角形顶点索引
        # 注意：对于3D点云，simplex应该是4个点构成的四面体
        # 我们需要提取四面体的面（每个四面体有4个三角形面）
        if len(simplex) == 4:  # 3D Delaunay产生四面体
            # 四面体的四个面
            faces = [
                [simplex[0], simplex[1], simplex[2]],
                [simplex[0], simplex[1], simplex[3]],
                [simplex[0], simplex[2], simplex[3]],
                [simplex[1], simplex[2], simplex[3]]
            ]

            # 对每个面检查
            for face in faces:
                p1, p2, p3 = points[face[0]], points[face[1]], points[face[2]]
                radius = circumradius(p1, p2, p3)

                # 如果外接圆半径小于等于1/alpha，则保留该三角形
                if radius <= 1.0 / alpha:
                    valid_simplices.append(face)
        else:
            # 2D情况或者异常情况
            p1, p2, p3 = points[simplex[0]], points[simplex[1]], points[simplex[2]]
            radius = circumradius(p1, p2, p3)

            # 如果外接圆半径小于等于1/alpha，则保留该三角形
            if radius <= 1.0 / alpha:
                valid_simplices.append(simplex)

    return np.array(valid_simplices)



if __name__ == "__main__":
    points = read_txt_points('../PF_Net/points.txt')
    print(f"读取到 {len(points)} 个点")

    # # 方法1: 使用Alpha Shapes算法
    try:
        simplices = alpha_shapes(points, alpha=0.1)  # alpha值可根据点云密度调整
        print(f"生成了 {len(simplices)} 个三角面片")
        out_path = cloud_as_obj(points, simplices, "output_alpha_shapes.obj")

        # 加载并显示模型
        mesh = trimesh.load(out_path)
        if not isinstance(mesh, trimesh.base.Trimesh):
            raise TypeError("加载的网格不是Trimesh实例")

        # 1. 移除退化面
        original_faces = len(mesh.faces)
        non_degenerate = mesh.nondegenerate_faces(height=1e-8)  # 可调整阈值
        mesh.update_faces(non_degenerate)
        removed_degenerate = original_faces - len(mesh.faces)
        print(f"删除了 {removed_degenerate} 个退化三角形")

        # 2. 移除重复面
        current_faces = len(mesh.faces)
        unique = mesh.unique_faces()
        mesh.update_faces(unique)
        removed_duplicate = current_faces - len(mesh.faces)
        print(f"删除了 {removed_duplicate} 个重复面")

        mesh.remove_unreferenced_vertices()
        mesh.fill_holes()
        mesh.merge_vertices(
            merge_tex=True,  # 无纹理，忽略UV
            merge_norm=True,  # 法线不重要，忽略
            digits_vertex=4  # 0.0001m精度，适合扫描模型
        )
        mesh.show()
        mesh_save_as(mesh, "output_clean.stl")
    except Exception as e:
        print(f"Alpha Shapes方法出错: {e}")

