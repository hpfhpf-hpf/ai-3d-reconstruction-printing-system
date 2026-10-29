import os
import numpy as np
import onnxruntime as ort

pf_path = os.path.join(os.path.dirname(__file__))


def predict_with_onnx(input_txt_path, output_txt_path='./temp', onnx_model_path='train_model/point_netG.onnx'):
    """
    使用ONNX模型进行点云预测

    参数:
    onnx_model_path: ONNX模型文件路径
    input_txt_path: 输入点云txt文件路径
    output_txt_path: 输出点云txt文件路径

    返回:
    output_txt_path: 生成结果保存的路径
    """
    input_data = read_txt_points(input_txt_path)
    # 确保数据维度正确
    if input_data.shape[1] != 3:
        raise ValueError("输入点云数据应该有3列 (x, y, z)")

    # 如果输入点数超过2048，则随机采样2048个点
    if input_data.shape[0] > 2048:
        # 随机选择2048个点
        indices = np.random.choice(input_data.shape[0], 2048, replace=False)
        input_data = input_data[indices]
    # 如果输入点数少于2048，则进行重复采样补充到2048个点
    elif input_data.shape[0] < 2048:
        # 重复采样直到达到2048个点
        indices = np.random.choice(input_data.shape[0], 2048, replace=True)
        input_data = input_data[indices]

    # 构造多尺度输入，符合模型要求
    # 第一层输入：2048个点（原始点云）
    input_cropped1 = input_data
    # 第二层输入：1024个点（从原始点云中采样）
    input_cropped2 = input_data[:1024] if input_data.shape[0] >= 1024 else np.tile(input_data, (2, 1))[:1024]
    # 第三层输入：512个点（从原始点云中采样）
    input_cropped3 = input_data[:512] if input_data.shape[0] >= 512 else np.tile(input_data, (2, 1))[:512]

    # 调整形状以匹配模型期望的输入
    input_cropped1 = np.expand_dims(input_cropped1, axis=0).astype(np.float32)
    input_cropped2 = np.expand_dims(input_cropped2, axis=0).astype(np.float32)
    input_cropped3 = np.expand_dims(input_cropped3, axis=0).astype(np.float32)

    # 验证输入维度
    print(f"输入维度检查:")
    print(f"  第一层: {input_cropped1.shape}")
    print(f"  第二层: {input_cropped2.shape}")
    print(f"  第三层: {input_cropped3.shape}")

    # ONNX Runtime推理
    onnx_model_path = os.path.join(pf_path, onnx_model_path)
    print(f"使用ONNX模型进行预测: {onnx_model_path}")
    session = ort.InferenceSession(onnx_model_path, providers=["CPUExecutionProvider"])

    # 注意：这里的输入名称需要与导出时定义的一致
    inputs = {
        session.get_inputs()[0].name: input_cropped1,
        session.get_inputs()[1].name: input_cropped2,
        session.get_inputs()[2].name: input_cropped3
    }

    outputs = session.run(None, inputs)

    # 获取生成的点云 (取最后一个输出，即完整补全的点云)
    fake_pc = outputs[-1]  # 假设最后一个输出是完整的点云

    # 保存结果到txt文件
    if not os.path.exists(os.path.dirname(output_txt_path)):
        os.makedirs(os.path.dirname(output_txt_path))
    # 如果存在文件，则先删除
    if os.path.exists(output_txt_path):
        os.remove(output_txt_path)
    np.savetxt(output_txt_path, fake_pc.squeeze(), fmt='%f %f %f')
    # visualize_point_cloud(input_txt_path)
    # visualize_point_cloud(output_txt_path)
    merge_path = merge_txt_files(input_txt_path, output_txt_path, output_txt_path)
    return merge_path


def read_txt_points(txt_path):
    points = []
    with open(txt_path, 'r', encoding='utf-8', errors='ignore') as f:  # 忽略编码错误
        for line in f:
            line = line.strip()
            if not line:
                continue
            # 按逗号或空格分割
            if ',' in line:
                coords = line.split(',')
            else:
                coords = line.split()
            if len(coords) == 3:
                try:
                    points.append([float(c) for c in coords])
                except:
                    continue  # 跳过无效行
            else:
                continue  # 跳过无效行

    if not points:
        raise ValueError("未读取到有效点云数据")

    return np.array(points)


def visualize_point_cloud(txt_path, title='Point Cloud Visualization'):
    """
    可视化点云并支持旋转查看

    参数:
        txt_path: 点云txt文件路径 (格式: x,y,z每行一个点)
        title: 可视化窗口标题
    """
    try:
        import matplotlib.pyplot as plt
        from mpl_toolkits.mplot3d import Axes3D
        from matplotlib.widgets import Button

        points = read_txt_points(txt_path)
        if points.size == 0:
            raise ValueError("点云文件为空或无有效数据")

        # 后续可视化代码不变...
        # 创建可视化窗口
        fig = plt.figure(figsize=(10, 8))
        ax = fig.add_subplot(111, projection='3d')
        fig.canvas.manager.set_window_title(title)

        # 绘制点云
        scatter = ax.scatter(points[:, 0], points[:, 1], points[:, 2],
                             s=1, c=points[:, 2], cmap='viridis')

        # 设置坐标轴
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_zlabel('Z')
        ax.set_title(title)

        # 确保坐标轴比例一致
        max_range = np.max([
            np.max(points[:, 0]) - np.min(points[:, 0]),
            np.max(points[:, 1]) - np.min(points[:, 1]),
            np.max(points[:, 2]) - np.min(points[:, 2])
        ])
        mid_x = (np.max(points[:, 0]) + np.min(points[:, 0])) / 2
        mid_y = (np.max(points[:, 1]) + np.min(points[:, 1])) / 2
        mid_z = (np.max(points[:, 2]) + np.min(points[:, 2])) / 2

        ax.set_xlim(mid_x - max_range / 2, mid_x + max_range / 2)
        ax.set_ylim(mid_y - max_range / 2, mid_y + max_range / 2)
        ax.set_zlim(mid_z - max_range / 2, mid_z + max_range / 2)

        # 添加重置视角按钮
        reset_ax = plt.axes([0.8, 0.02, 0.15, 0.04])
        reset_btn = Button(reset_ax, 'Reset View')

        def reset_view(event):
            ax.view_init(elev=30, azim=45)
            fig.canvas.draw_idle()

        reset_btn.on_clicked(reset_view)

        plt.tight_layout()
        plt.show()

    except ImportError:
        raise ImportError("请安装matplotlib和numpy以使用可视化功能: pip install matplotlib numpy")
    except Exception as e:
        print(f"可视化出错: {str(e)}")


def merge_txt_files(file1_path, file2_path, save_path, merge_mode="row"):
    """
    整合两个TXT文件内容并保存为新文件

    参数:
        file1_path: 第一个输入TXT文件的完整路径
        file2_path: 第二个输入TXT文件的完整路径
        save_name: 输出文件名称，默认为"fit_result.txt"
        merge_mode: 合并模式，支持两种类型
            - "row": 按行合并（先存file1所有行，再存file2所有行），适用于独立数据
            - "column": 按列合并（将file2的列追加到file1对应行后），适用于同维度点云补充数据
    返回:
        整合后文件的完整保存路径
    """
    # 1. 验证输入文件是否存在
    if not os.path.exists(file1_path):
        raise FileNotFoundError(f"第一个文件不存在：{file1_path}")
    if not os.path.exists(file2_path):
        raise FileNotFoundError(f"第二个文件不存在：{file2_path}")

    # 2. 读取两个文件的内容
    with open(file1_path, 'r', encoding='utf-8') as f1:
        content1 = [line.strip() for line in f1 if line.strip()]  # 去除空行和首尾空格

    with open(file2_path, 'r', encoding='utf-8') as f2:
        content2 = [line.strip() for line in f2 if line.strip()]

    # 3. 根据合并模式处理内容
    merged_content = []
    if merge_mode == "row":
        # 按行合并：先加file1所有内容，再加file2所有内容
        merged_content = content1 + content2

    elif merge_mode == "column":
        # 按列合并：需确保两个文件行数一致
        if len(content1) != len(content2):
            raise ValueError(
                f"按列合并要求两文件行数一致，当前file1({len(content1)}行)≠file2({len(content2)}行)"
            )
        # 逐行拼接，用原文件分隔符（默认逗号，适配点云x,y,z格式）连接
        for line1, line2 in zip(content1, content2):
            merged_line = f"{line1},{line2}"
            merged_content.append(merged_line)

    else:
        raise ValueError("merge_mode仅支持'row'（按行合并）和'column'（按列合并）")

    with open(save_path, 'w', encoding='utf-8') as f_out:
        f_out.write('\n'.join(merged_content))

    print(f"文件整合完成，保存路径：{save_path}")
    return save_path


if __name__ == "__main__":
    # netG = r'D:\Heart_Cat\学习类\比赛类\大创项目\树莓派\激光扫描建模仪\PF-Net\Trained_Model\point_netG0.pth'
    # netD = r'D:\Heart_Cat\学习类\比赛类\大创项目\树莓派\激光扫描建模仪\PF-Net\Trained_Model\point_netD0.pth'
    # output_dir = r'D:\Heart_Cat\学习类\比赛类\大创项目\树莓派\激光扫描建模仪\PF-Net\Trained_Model\onnx_models'
    input_txt = r"D:\Heart_Cat\学习类\比赛类\大创项目\树莓派\数据集\PF-Net\test_one\crop11.txt"
    output_txt = r'./fake_ours_txt.txt'
    fake_txt = predict_with_onnx(input_txt, output_txt,r'D:\Heart_Cat\学习类\比赛类\大创项目\树莓派\激光扫描建模仪\PF_Net\onnx_models\point_netG.onnx')
    visualize_point_cloud(fake_txt)
    # fake_txt = r'D:\Heart_Cat\学习类\比赛类\大创项目\树莓派\激光扫描建模仪\PF-Net\test\fake_ours_txt.txt'
    # visualize_point_cloud(input_txt, title='Completed Point Cloud')
    #
    # points = read_txt_point_points(fake_txt)
    # pcd = o3d.geometry.PointCloud()
    # pcd.points = o3d.utility.Vector3dVector(np.array(points))
    #
    # pcd.estimate_normals(
    #     search_param=o3d.geometry.KDTreeSearchParamHybrid(radius=0.05, max_nn=10)
    # )
    #
    # mesh, densities = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(
    #     pcd, depth=9, linear_fit=False, scale=1.5
    # )
    # # 移除无效三角形并保存
    # mesh.remove_degenerate_triangles()
    #
    # # --------------------------
    # # 步骤1：预处理（修复基础问题）
    # # --------------------------
    # # 1.1 移除退化三角形（面积接近0的三角形，会导致空洞检测错误）
    # mesh.remove_degenerate_triangles()  # 移除面积为0的三角形
    # mesh.remove_duplicated_triangles()  # 移除重复三角形
    # mesh.remove_duplicated_vertices()  # 移除重复顶点
    #
    # # 1.2 修复非流形边（非流形边会导致后续填补失败）
    # mesh.remove_non_manifold_edges()  # 移除非流形边
    # bbox = pcd.get_axis_aligned_bounding_box()
    # p_mesh_crop = mesh.crop(bbox)
    # # 3. 保存模型
    # o3d.io.write_triangle_mesh("output_bpa_improved.ply", mesh)
    #
    # # 可视化改进的滚球法重建结果
    # vis = o3d.visualization.Visualizer()
    # vis.create_window(window_name="改进滚球法重建网格可视化")  # 窗口标题
    # vis.add_geometry(mesh)  # 添加网格到窗口
    #
    # # 可选：设置可视化参数（如背景色、视角等）
    # opt = vis.get_render_option()
    # opt.background_color = [0.8, 0.8, 0.8]  # 浅灰色背景（默认黑色）
    # opt.mesh_show_wireframe = False  # 不显示线框（True则显示网格线）
    # opt.mesh_show_back_face = True  # 显示背面（避免遮挡时看不见）
    #
    # # 启动可视化（窗口会一直显示，直到手动关闭）
    # vis.run()
    # vis.destroy_window()  # 关闭窗口后释放资源
