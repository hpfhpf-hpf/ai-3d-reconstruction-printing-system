import os

import torch

from model_PFNet import _netG


def convert_pth_to_onnx(netG_path, output_dir='onnx_models'):
    """
    将训练好的pth模型转换为ONNX格式

    参数:
    netG_path: Generator模型的pth文件路径
    netD_path: Discriminator模型的pth文件路径
    output_dir: ONNX模型输出目录

    返回:
    netG_onnx_path, netD_onnx_path: 转换后的ONNX模型路径
    """

    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)

    # 设置设备
    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")

    # 定义模型参数（根据训练代码中的配置）
    num_scales = 3
    each_scales_size = 1
    point_scales_list = [2048, 1024, 512]
    crop_point_num = 512

    # 初始化Generator模型并加载权重
    point_netG = _netG(num_scales, each_scales_size, point_scales_list, crop_point_num)
    point_netG = torch.nn.DataParallel(point_netG)
    point_netG.to(device)
    point_netG.load_state_dict(torch.load(netG_path, map_location=device)['state_dict'])
    point_netG.eval()

    # # 初始化Discriminator模型并加载权重
    # point_netD = _netlocalD(crop_point_num)
    # point_netD = torch.nn.DataParallel(point_netD)
    # point_netD.to(device)
    # point_netD.load_state_dict(torch.load(netD_path, map_location=device)['state_dict'])
    # point_netD.eval()

    # 为Generator创建示例输入
    # 根据Test_csv.py中的处理逻辑构造输入
    input_cropped1 = torch.randn(1, 2048, 3).to(device)  # 第一层输入
    input_cropped2 = torch.randn(1, 1024, 3).to(device)  # 第二层输入 (通过farthest_point_sample获得)
    input_cropped3 = torch.randn(1, 512, 3).to(device)  # 第三层输入 (通过farthest_point_sample获得)
    input_cropped = [input_cropped1, input_cropped2, input_cropped3]

    # 转换Generator模型到ONNX
    netG_onnx_path = os.path.join(output_dir, 'point_netG.onnx')
    torch.onnx.export(
        point_netG.module,  # 使用.module获取实际模型
        (input_cropped,),  # 输入必须是tuple形式
        netG_onnx_path,
        export_params=True,
        opset_version=11,
        do_constant_folding=True,
        input_names=['input'],  # 模型的输入名
        output_names=['output'],  # 模型的输出名
        dynamic_axes={
            'input': {0: 'batch_size'},  # 动态批处理大小
            'output': {0: 'batch_size'}
        }
    )
    print(f"Generator模型已转换为ONNX格式并保存至: {netG_onnx_path}")

    # 为Discriminator创建示例输入
    # 使用batch_size=2避免squeeze导致的维度问题
    # real_center = torch.randn(2, 1, crop_point_num, 3).to(device)  # 真实中心点云数据

    # 转换Discriminator模型到ONNX
    # netD_onnx_path = os.path.join(output_dir, 'point_netD.onnx')
    # torch.onnx.export(
    #     point_netD.module,  # 使用.module获取实际模型
    #     real_center,  # 输入数据
    #     netD_onnx_path,
    #     export_params=True,
    #     opset_version=11,
    #     do_constant_folding=True,
    #     input_names=['input'],
    #     output_names=['output'],
    #     dynamic_axes={
    #         'input': {0: 'batch_size'},
    #         'output': {0: 'batch_size'}
    #     }
    # )
    # print(f"Discriminator模型已转换为ONNX格式并保存至: {netD_onnx_path}")

    return netG_onnx_path


if __name__ == '__main__':
    netG_path = r'D:\Heart_Cat\学习类\比赛类\大创项目\树莓派\激光扫描建模仪\PF_Net\train_model\point_netG0.pth'

    convert_pth_to_onnx(netG_path)
