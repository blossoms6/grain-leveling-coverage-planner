# 智能粮库平仓覆盖规划与自适应控制

> Rebuilt public demo of boustrophedon coverage planning, height-map-aware speed control and adaptive blade leveling.

该项目在合成粮堆高程地图上生成往复式全覆盖路径，根据局部坡度和高度偏差动态调整行驶速度与铲头俯仰，并仿真平仓过程，输出覆盖率和表面平整度改善指标。

![粮仓覆盖规划演示](assets/coverage.svg)

## 重要说明

原挑战杯项目源码、真实粮堆数据和车辆实验记录已经遗失。本仓库是从零重建的二维合成仿真，不是原ROS MoveBase插件，也不代表历史项目中“±2 cm、覆盖率98%”指标的复现实验。

## 系统流程

```text
合成粮堆高程地图
        ↓
往复式全覆盖路径规划
        ↓
局部坡度与高度偏差估计
        ↓
自适应线速度 + 铲头俯仰控制
        ↓
平仓仿真与覆盖率/平整度评估
```

## 当前实现

- 多粮堆叠加的确定性合成高程地图。
- 考虑铲头宽度和边界余量的往复式全覆盖路径。
- 路径长度统计和覆盖掩码计算。
- 根据局部坡度、高度偏差动态调整线速度。
- 根据目标平面动态计算铲头俯仰角。
- 仿真局部物料整平过程，计算整平前后RMS高度偏差。
- 提供SVG结果图、JSON指标和自动测试。

## 快速运行

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m src.demo
python -m unittest discover -s tests -v
```

## 目录结构

```text
src/terrain.py       合成高程地图与平整度指标
src/planner.py       往复式全覆盖路径规划
src/controller.py    速度和铲头自适应控制
src/svg_report.py    结果图生成
src/demo.py          端到端仿真
tests/               自动测试
```

## 与真实ROS系统的对应关系

| 本演示 | 真实系统中的替代组件 |
|---|---|
| NumPy高程矩阵 | 点云/深度传感器生成的高程地图 |
| 离线往复式路径 | MoveBase全局规划器插件 |
| 栅格局部坡度 | 局部代价地图和地形估计器 |
| 数值速度/铲头指令 | 底盘控制器和液压/电动执行器 |
| 二维整平模型 | 实车或高保真颗粒动力学仿真 |

## 后续可扩展

- 将规划器封装为ROS 2 Nav2插件。
- 增加障碍物、不可作业区域与在线重规划。
- 接入公开点云数据，构建真实高程地图。
- 使用多轮作业仿真和物料守恒模型评估作业效率。

