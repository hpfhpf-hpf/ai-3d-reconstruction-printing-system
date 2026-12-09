# 基于人工智能的一体化物体三维重建与打印系统

> 一句话：HT32 主控驱动转台线激光扫描 → 树莓派实时拼点云 → PF_Net 点云补全 → 网格重建输出 STL → 越疆机械臂切片打印，语音/上位机一键联动。

## 在线演示（免登录）

直接打开：**https://hpfhpf-hpf.github.io/ai-3d-reconstruction-printing-system/demo/**

浏览器即可查看作品实体演示：实物照片 → 激光点云 → 可拖拽旋转的 3D 重建模型 → 浮雕 → 打印成品，含「扫描 → 点云 → 重建 → 浮雕 → 打印」分步过程动画，以及「上传照片现场生成 3D 浮雕模型」互动（纯前端 Canvas 渲染，无需后端、无需安装）。

## 作品简介

本系统面向"物体三维数字化 + 实体复刻"场景，构建从**实物 → 三维模型 → 打印件**的端到端闭环。以合泰 HT32F52352 为主控，驱动步进转台、扫描盒舵机、一字线激光、ASRPro 语音模块，经串口与树莓派联动；树莓派搭载 E14A 摄像头与 7 寸显示屏，运行 PyQt5 扫描系统"精扫细打"，控制转台旋转一圈逐角度采集激光轮廓，实时拼接点云，经 PF_Net 深度学习网络补全缺失区域，重建网格并平滑，输出标准 STL 模型；最终对接越疆机械臂，自动完成模型切片与 3D 打印。语音指令可一键触发"开门/关门/开始扫描/发送模型"，实现非接触式全流程控制。

## 系统架构

```
┌──────────────────────────────────────────────────────────────┐
│                       语音 / 上位机指令                        │
│            (ASRPro → HT32 EXTI0 → 串口事件 → 树莓派)           │
└──────────────────────────────────────────────────────────────┘
        │ door / motor / laser / scan / send / angle
        ▼
┌─────────────┐  串口115200  ┌──────────────────────────────┐
│  HT32F52352  │◄────────────►│   树莓派 (激光扫描建模仪)      │
│  主控        │   \r\n 文本   │   PyQt5 "精扫细打"            │
│ ┌─────────┐ │              │ ┌──────────────────────────┐  │
│ │步进电机  │ │              │ │相机线程 E14A 采集激光轮廓  │  │
│ │转台42BYGH│ │              │ │扫描线程 转台400步逐角度拼云│  │
│ │舵机servo │ │              │ │PF_Net 点云补全(ONNX)      │  │
│ │线激光    │ │              │ │点云→网格→平滑→STL        │  │
│ │ASRPro语音│ │              │ │socket 发送 STL 至机械臂端 │  │
│ └─────────┘ │              │ └──────────────────────────┘  │
└─────────────┘              └──────────────┬───────────────┘
                                            │ STL
                                            ▼
                          ┌─────────────────────────────────┐
                          │  越疆机械臂 (DobotStudio) 切片打印 │
                          └─────────────────────────────────┘
```

## 硬件清单

| 部件 | 型号/说明 | 接入 |
|---|---|---|
| 主控 MCU | 合泰 HT32F52352（备选 STM32F103，见 device/） | 串口 PA9/PA10 @115200 |
| 转台步进电机 | 42BYGH37 + XY-2.5AD 驱动 | 4 相 8 拍，0.9°/步，400 步/圈 |
| 舵机 | micro servo 90（扫描盒开闭） | TIM PWM 50Hz，500-2500µs→0-180° |
| 一字线激光 | 照射物体形成轮廓 | GPIO 输出 |
| 语音模块 | ASRPro | 外部中断触发；两引脚读 2 位状态 |
| 摄像头 | E14A | 树莓派 USB |
| 上位机 | 树莓派 + 7 寸显示屏 | PyQt5 可视化 |
| 机械臂 | 越疆（DobotStudio） | 接收 STL 切片打印 |

**语音状态编码**（两位）：`00/01`=门开关、`10`=开始扫描、`11`=发送文件。

## 通信协议（树莓派 ↔ HT32，串口 115200，`\r\n` 结尾）

| 方向 | 指令 | 含义 |
|---|---|---|
| 树莓派 → HT32 | `door:0/1` | 舵机开/关扫描盒 |
| 树莓派 → HT32 | `motor:N` | 转台步进 N 步（0=归零，正负=方向） |
| 树莓派 → HT32 | `laser:0/1` | 激光开/关 |
| HT32 → 树莓派 | `angle:X.X` | 当前转台角度（0.1° 单位） |
| HT32 → 树莓派 | `scan:1` / `send:1` | 语音触发扫描/发送事件 |
| HT32 → 树莓派 | `door:N` / `error:..` | 门状态 / 异常上报 |

## 目录结构

```
bottle-emboss-and-mcu-pipeline/
├── 单片机部署/
│   ├── main/                      # HT32F52352 主控工程（Keil，驱动完整）
│   │   ├── User/main.c            # 主程序：hand() 指令解析 + EXTI0 语音中断
│   │   ├── HARDWARE/              # 硬件驱动（全部齐全）
│   │   │   ├── motor/             # 步进电机
│   │   │   ├── servo/             # 舵机 PWM
│   │   │   ├── USART/             # 串口通信
│   │   │   ├── key/               # 按键/外部中断
│   │   │   ├── Delay/             # 延时
│   │   │   ├── GPIO/              # 通用 IO（激光/语音引脚）
│   │   │   ├── timer/ fire/ LED/ dht11/ Buzzer/  # 其他外设
│   │   ├── Project/               # Keil 工程文件
│   │   ├── FWLIB/ CORE/ Libraries/ Utilities/  # HT32 板级库
│   └── device/                    # STM32F103 完整工程（移植参考）
├── 激光扫描建模仪/                 # 树莓派扫描系统（PyQt5 "精扫细打"）
│   ├── main.py                    # 主窗口 UI 与流程编排
│   ├── config.py                  # 路径/扫描点/server_ip 配置
│   ├── thread_py/                 # 相机/串口/扫描/文件发送 四线程
│   ├── common/utils/             # 串口/扫描/网格/邮件/Qt 工具
│   ├── PF_Net/                    # 点云补全网络（ONNX 模型见华为云 OBS）
│   ├── model/train/               # PF_Net 训练代码
│   └── ui/                        # PyQt UI 与 3D 查看器
├── demo/                         # 在线演示静态页（GitHub Pages，免登录）
│   ├── index.html                # 实体演示 + 过程动画 + 上传照片生成浮雕
│   └── static/                   # 模型 / 点云 / 成品图等演示素材
├── docs/
│   ├── 方案文档.md                 # 大赛方案书
│   └── 作品说明.md                 # 面向开发者作品展览馆
└── .gitignore
```

## 大文件（华为云 OBS 对象存储，不进 git）

| 文件 | 大小 | 下载链接 | 放置位置 |
|---|---|---|---|
| `point_netG.onnx` | 292 MB | https://bottle-emboss-pipeline.obs.cn-north-4.myhuaweicloud.com/point_netG.onnx | `激光扫描建模仪/PF_Net/onnx_models/` |
| `DobotStudio.zip` | 381 MB | https://bottle-emboss-pipeline.obs.cn-north-4.myhuaweicloud.com/DobotStudio.zip | 仓库根目录解压 |
| `演示视频.mp4` | 123 MB | https://bottle-emboss-pipeline.obs.cn-north-4.myhuaweicloud.com/%E6%BC%94%E7%A4%BA%E8%A7%86%E9%A2%91.mp4 | 演示视频 |

## 软件依赖

**树莓派扫描系统**：Python 3 + PyQt5、OpenCV、NumPy、pyserial、Open3D、trimesh、onnxruntime、Pillow、matplotlib

**下位机**：Keil MDK（HT32F52352 板级库 / STM32F10x 标准外设库）

## 快速开始

### 0. 直接看在线演示（推荐，免安装）
浏览器打开 **https://hpfhpf-hpf.github.io/ai-3d-reconstruction-printing-system/demo/** ；
或在本地预览：`cd demo && python3 -m http.server 8000`，再访问 http://127.0.0.1:8000/ 。

### 1. 下位机（HT32F52352）
- Keil 打开 `单片机部署/main/Project/*.uvprojx`，编译烧录。
- 上电串口输出 `------HT32 OK-------` 即正常。

### 2. 上位机扫描系统（树莓派）
```bash
cd 激光扫描建模仪
pip install PyQt5 opencv-python numpy pyserial open3d trimesh onnxruntime pillow matplotlib
# 从华为云 OBS 下载 point_netG.onnx 放到 PF_Net/onnx_models/
# 下载地址见上方"大文件"章节
# 修改 config.py 中 server_ip 为机械臂端 IP
python main.py
```
- 界面"精扫细打"：校准转盘中心/半径/顶底 → "开始扫描" → 转台转一圈拼点云 → "创建模型" → "3D 模型重建"（PF_Net 补全）→ "发送模型"。

### 3. 机械臂打印
- 从华为云 OBS 下载 DobotStudio.zip 解压，将生成的 STL 导入切片打印。

