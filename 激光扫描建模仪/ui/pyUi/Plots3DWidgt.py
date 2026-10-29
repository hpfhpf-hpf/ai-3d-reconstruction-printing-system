import numpy as np
from PyQt5.QtWidgets import QWidget, QVBoxLayout
from PyQt5.QtCore import QTimer
from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas


class PointCloud3DWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        # 点云数据存储
        self.points = np.empty((0, 3))  # 主存储
        self.split_len = []  # 划分每行的点数 记录长度

        self.points_cache = np.empty((0, 3))  # 新增缓存
        self.batch_size = 200  # 每批处理点数
        self.max_width = 100
        self.max_height = 100

        # 渲染控制
        self.render_timer = QTimer(self)
        self.render_timer.timeout.connect(self.flush_cache)
        self.render_interval = 100  # 最大渲染间隔(ms)

        # 窗口缩放控制
        self.resize_timer = QTimer(self)
        self.resize_timer.setSingleShot(True)
        self.resize_timer.timeout.connect(self.delayed_resize)
        self.delay_time = 200
        self.init_ui()

    def init_ui(self):
        """初始化界面（保持不变）"""
        self.layout = QVBoxLayout(self)
        self.figure = Figure(facecolor='white')
        self.canvas = FigureCanvas(self.figure)
        self.layout.addWidget(self.canvas)

        self.ax = self.figure.add_subplot(111, projection='3d')
        self.ax.set_xlabel('X')
        self.ax.set_ylabel('Y')
        self.ax.set_zlabel('Z')
        self.scatter = self.ax.scatter([], [], [], c='b', marker='o', s=1)
        self.update_limit()

    def get_points(self):
        self.flush_cache()
        if len(self.points) == 0:
            return None, None
        return self.points, self.split_len

    def update_plot(self, vertices):
        """优化后的点云更新方法"""
        if len(vertices) == 0:
            return
        # 数据转换（保持原有逻辑）
        vertices = self._convert_vertices(vertices)

        self.split_len.append(len(vertices))
        self.points_cache = np.vstack((self.points_cache, vertices))
        # 自动触发渲染的条件
        if len(self.points_cache) >= self.batch_size:
            self.flush_cache()
        elif not self.render_timer.isActive():
            self.render_timer.start(self.render_interval)

    def _convert_vertices(self, vertices):
        """统一数据转换逻辑"""
        if isinstance(vertices, tuple):
            return np.array([vertices])
        if hasattr(vertices, '__iter__'):
            if len(vertices) == 0:
                return np.array([])
            if hasattr(vertices[0], 'x'):
                return np.array([(v.x, v.y, v.z) for v in vertices])
            return np.array(vertices)
        return np.array([(vertices.x, vertices.y, vertices.z)])

    def flush_cache(self):
        """批量处理缓存数据"""
        if self.points_cache.size == 0:
            return
        # 合并数据
        self.points = np.vstack((self.points, self.points_cache))
        self._update_dimensions(self.points_cache)
        self.points_cache = np.empty((0, 3))  # 清空缓存
        # 更新可视化
        self._update_scatter()
        self.update_limit()
        self.canvas.draw_idle()

    def _update_dimensions(self, new_points):
        """更新最大尺寸（优化计算）"""
        if new_points.size == 0:
            return
        x_max = np.max(np.abs(new_points[:, 0]))
        y_max = np.max(np.abs(new_points[:, 1]))
        z_max = np.max(new_points[:, 2])
        self.max_width = max(self.max_width, x_max, y_max)
        self.max_height = max(self.max_height, z_max)

    def _update_scatter(self):
        """更新散点图数据"""
        self.scatter._offsets3d = (
            self.points[:, 0],
            self.points[:, 1],
            self.points[:, 2]
        )



    def update_limit(self):
        """更新坐标轴范围"""
        xy = self.max_width + 10
        z = self.max_height + 10

        self.ax.set_xlim([-xy, xy])
        self.ax.set_ylim([-xy, xy])
        self.ax.set_zlim([0, z])
        self.ax.set_box_aspect([2 * xy, 2 * xy, z])  # 保持比例

    def clear(self):
        """清空数据（增加缓存清理）"""
        self.points = np.empty((0, 3))
        self.points_cache = np.empty((0, 3))
        self.split_len.clear()
        self.max_width = 100
        self.max_height = 100
        self._update_scatter()
        self.update_limit()
        self.canvas.draw_idle()

    # 以下方法保持不变
    def resizeEvent(self, event):
        self.resize_timer.start(self.delay_time)
        super().resizeEvent(event)

    def delayed_resize(self):
        self.canvas.draw()
