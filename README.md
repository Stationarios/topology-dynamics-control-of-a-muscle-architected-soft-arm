# Topology, dynamics, and control of a muscle-architected soft arm

[![DOI](https://zenodo.org/badge/616745369.svg)](https://zenodo.org/doi/10.5281/zenodo.13689163)

本项目使用 Cosserat 杆表示纵向、环向和螺旋肌肉，通过连接、接触与压力作用组成软臂模型。

- [论文全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11474103/)
- [算例列表与参考耗时](Cases/README.md)
- [SquidTentacle 运行说明](reproduction/README.md)
- [实验与数据来源记录](reproduction/BASELINE_REPORT.md)

## 目录结构

| 路径 | 用途 |
| --- | --- |
| `Cases/*/run_script.py` | 设置实验参数，执行积分与后处理 |
| `Cases/*/set_environment.py` | 装配几何、肌肉材料、连接、激活和约束 |
| `Cases/arm_function.py` | 激活模板、阻力、阻尼、边界条件和数据记录 |
| `Cases/post_processing.py` | 绘图与视频导出 |
| `Connections/` | 杆间连接、接触和压力 |
| `elastica/` | 项目使用的仿真引擎 |
| `KnotTheory/` | twist、writhe、link 计算 |
| `reproduction/` | 独立计算、绘图、参考曲线提取及运行记录 |
| `original_material/` | 论文、补充材料与历史文献 |

## 环境配置

在仓库根目录使用 PowerShell 执行：

```powershell
uv venv --python 3.10 .venv
uv pip install --python .venv\Scripts\python.exe "numpy==1.23.5" "scipy==1.10.1" "numba==0.57.1" "matplotlib==3.7.5" "tqdm==4.66.5" "imageio-ffmpeg==0.5.1"
```

环境使用仓库内的 Elastica 和 CPU/Numba。NumPy 1.23.5 提供代码使用的 `np.int`、`np.float` 接口。首次运行会编译数值内核。

视频导出时，将 Matplotlib 的 `animation.ffmpeg_path` 设置为 `imageio_ffmpeg.get_ffmpeg_exe()`。

## 运行 SquidTentacle

从仓库根目录依次执行：

```powershell
.\.venv\Scripts\python.exe reproduction/compute_squid.py --output reproduction/runs/squid-baseline-01
.\.venv\Scripts\python.exe reproduction/plot_squid.py --run reproduction/runs/squid-baseline-01
```

计算脚本创建新的运行目录，积分结束后保存采样轨迹、压力记录、参数和运行元数据。绘图脚本加载这些文件，输出长度与速度对照图及曲线 TXT。重复绘图时直接执行第二条命令。

默认参考曲线从补充材料 Figure S8 人工数字化，保存在 `reproduction/recovered_reference_s8/`。图例标明数据来源。

## 运行其他算例

在配置好环境后，切换到具体算例目录，使用虚拟环境解释器执行 `run_script.py`。入口使用相对路径读取数据；部分 Figure3 算例按 Inject → Transport 的顺序运行。

算例与最终发表版图号的对应关系记录在[复现报告](reproduction/BASELINE_REPORT.md)。

## 输出与运行记录

- 采样轨迹：`observations.pickle`，用于后处理。
- 运行信息：`metadata.json`，记录版本、参数、源码哈希、终止时间和耗时。
- 图与曲线：运行目录下的 `plots/`。
- 缓存：`.cache/numba` 和 `.cache/matplotlib`。

SquidTentacle 首次积分完成 63,999 步，模拟时间 0.08 秒，积分耗时约 9 分 52 秒。原入口在读取缺失参考 TXT 时结束；计算与绘图现已拆为独立脚本。新脚本的合成轨迹绘图检查通过，真实基线重算待执行。

仓库的 `.gitignore` 包含 TXT、NPZ、图片和日志规则，归档实验时需一并检查这些产物。
