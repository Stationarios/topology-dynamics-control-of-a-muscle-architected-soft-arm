# 复现实验记录

## 2026-12-06：SquidTentacle 首次运行

### 环境

| 项目 | 版本或设置 |
| --- | --- |
| 系统 | Windows x86-64 |
| 环境 | uv，仓库内 `.venv` |
| Python | 3.10.21 |
| NumPy / SciPy | 1.23.5 / 1.10.1 |
| Numba / Matplotlib | 0.57.1 / 3.7.5 |
| tqdm / imageio-ffmpeg | 4.66.5 / 0.5.1 |
| FFmpeg | 4.2.2 |
| Elastica | 仓库内 `elastica/` |

### 操作与结果

1. 检查依赖版本、Elastica 导入路径、SquidTentacle 环境导入和 FFmpeg 执行，均通过。
2. 在 `Cases/SquidTentacle/` 通过 runpy 执行 `run_script.py`。模拟时长 0.08 s，步长约 1.25e-6 s，开启回调记录。
3. 首次启动在 Numba 缓存写入时发生 FileNotFoundError；报错路径包含长模块名和临时缓存文件名。设置 `NUMBA_CACHE_DIR=D:\octopus_sim\.cache\numba-a` 后重新启动成功。Matplotlib 使用 `MPLCONFIGDIR=D:\octopus_sim\.cache\matplotlib`。
4. 初始化输出 SciPy OptimizeWarning：`Covariance of the parameters could not be estimated`。
5. 装配质量：环杆 1.6752063843473883 g，直杆 2.279975072504609 g，螺旋杆 0.24 g，合计 4.195181456851997 g；目标 4.2 g，差约 -0.115%。
6. 积分完成 63,999 步，最终时间 0.07999999999987986 s，进度条耗时 9 分 52 秒。作者的位置 NaN 检查未触发。初始化含 Numba 编译，耗时未单独记录。
7. 后处理读取 `tentacle_data/tentacle_length_vs_time_exp_Kier.txt` 时发生 FileNotFoundError，退出码为 1。
8. 原入口在绘图后保存轨迹；此次积分轨迹留在进程内存，随退出释放。日志保存于 `Cases/SquidTentacle/baseline_run.log`。第二次启动覆盖了第一次缓存错误的完整日志，缓存错误摘要见第3项。

### 后处理输入

后处理读取四份历史参考曲线，格式为时间与数值两列：长度使用 ms/mm，速度使用 ms/(m/s)。这些坐标直接用于叠加绘图。

仓库中缺少这四个 TXT 及生成脚本。`.gitignore` 包含 `*.txt` 规则。文件的原始整理方式未记录。

本次模拟原计划输出 `data/squid_tentacle_test.npz`、`tentacle_length_vs_time_simulation.txt` 和 `tentacle_velocity_vs_time_simulation.txt`；读取参考文件时停止，未执行保存。

## 文献与参数来源

### 2024 年论文及补充材料

材料位于 `original_material/`。

| 位置 | 用途 |
| --- | --- |
| SI 第16–17页，Table S6 | 主文肌肉激活序列 |
| SI 2.5，Table S7 | 几何与离散设置 |
| SI 第17–19页，2.6 / Figure S7 | 连接参数校准与锥形梁弯曲验证 |
| SI 第19–20页，Supplementary Text 1 / Figure S8 | 乌贼触腕模型、长度与速度验证 |

乌贼模型的横向等效肌占比70%，纵向肌与中心结构合计20%，斜肌10%。纵向与斜向组织为被动组织，club 用末端点质量表示，被动力响应缩放0.5。激活采用 SI Eq.11：af=1、q=15、ts=0 s、tramp=38 ms。

主文 Figshare 数据说明列出组织学、MRI和行为视频，用于章鱼结构与行为分析。现成算例通过代码参数与肌肉拟合文件构建模型。

仓库目录名与发表版图号的对应关系需结合激活序列和任务内容核对。

### 1997 年实验论文

Kier & van Leeuwen，*A kinematic analysis of tentacle extension in the squid Loligo pealei*，J. Exp. Biol. 200, 41–53。

`Kier_VanLeeuwen_1997.pdf` 第5页、印刷页45，Figure 2展示sequence 3：B为触腕总长，C中红线为末端相对基部速度。方法包括高速摄影、逐帧数字化和平滑处理。Figures 5、6展示其他序列。

### 1997 年模型论文

Van Leeuwen & Kier，*Functional design of tentacles in squid: linking sarcomere ultrastructure to gross morphological dynamics*，Phil. Trans. R. Soc. B 352, 551–571。

`vanLeeuwen_Kier_1997.pdf` 为扫描版：

- 第13页、印刷页562，Figure 6：实验运动学。
- 第14页、印刷页563，Table 1：模型参数。
- 第15页、印刷页564，Figure 7：实验与模拟对照，b为长度，c为相对基部速度。

历史模型使用51段；部分生理参数经手动调整以匹配实验伸展速度。图注将55 ms之后的差异与影片分析误差、肌肉激活不确定性联系起来。

两篇原文提供曲线图，未找到完整时序数值表。实验Figure 2与模型Figure 7的时间原点不同，后续提取采用2024 SI Figure S8的时间坐标。

## Figure S8 曲线恢复

`recover_s8.py` 使用 SI 第20页高分辨率渲染图，人工选取曲线像素锚点并线性标定坐标轴，输出四份参考TXT和检查图到 `recovered_reference_s8/`。

| 坐标 | 像素标定 |
| --- | --- |
| 时间 | x=167 → 0 ms；x=704 → 80 ms |
| 长度 | y=438 → 100 mm；y=73 → 130 mm |
| 速度 | y=970 → 0 m/s；y=647 → 2.5 m/s |

裁剪区域、人工锚点和转换公式保存在脚本中。提取保留曲线可见范围，沿用图中时间坐标。速度峰附近两条参考曲线重合，线宽、虚线间隔和人工选点影响提取精度。

四份TXT通过两列格式、有限性与时间递增检查。检查图已目视核对。当前使用人工稀疏采样作近似对照，精度评估待进一步提取或获得原始数据。

## 计算与绘图分离

- `compute_squid.py`：复用原模型设置，积分后保存各杆采样回调、压力记录和绘图参数；元数据记录版本、输入、源码哈希、耗时、终止状态及位置/速度有限性。
- `plot_squid.py`：加载轨迹，读取恢复参考曲线，生成长度与速度图、模拟曲线TXT。
- 保存采用临时文件写入后重命名。采样结果用于后处理；断点续算需另存完整状态。

脚本通过语法和命令行检查；三帧合成轨迹完成加载、绘图和TXT导出，测试产物位于 `.cache/plot-smoke-synthetic/`。真实基线重算待执行。命令见[运行说明](README.md)。
