import pymeshfix as mf
import pyvista as pv

# 读取并展示原始网格模型
bunny = pv.read(r"D:\Heart_Cat\学习类\比赛类\大创项目\树莓派\激光扫描建模仪\.temp\temp.ply")
bunny.plot()
# 使用 pymeshfix 进行孔洞提取和修复
meshfix = mf.MeshFix(bunny)# 进行孔洞修复
meshfix.repair(verbose=True)
holes = meshfix.extract_holes()
# 可视化原始网格模型和孔洞
p = pv.Plotter()
p.add_mesh(bunny, color=True)
p.add_mesh(holes, color="r", line_width=8)
p.enable_eye_dome_lighting()
p.show()
# 使用 pymeshfix 修复网格
meshfix.repair(verbose=True)
# 提取修复后的网格模型
meshfix.mesh.plot()
