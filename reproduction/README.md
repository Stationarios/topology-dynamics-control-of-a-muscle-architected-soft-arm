# SquidTentacle 计算与绘图

以下命令从仓库根目录执行，使用 `.venv` 环境。

## 计算

```powershell
.\.venv\Scripts\python.exe reproduction/compute_squid.py --output reproduction/runs/squid-baseline-01
```

`--output` 指定一个新的运行目录。脚本按原算例的连接参数与激活设置计算 0.08 秒，随后保存：

| 文件 | 内容 |
| --- | --- |
| `observations.pickle` | 所有杆的采样回调、压力记录和绘图参数 |
| `metadata.json` | Python 与依赖版本、输入参数、源码 SHA256、运行状态、终止时间和耗时 |

轨迹文件先写入临时文件，再重命名。采样轨迹用于重画结果，续算需另存完整仿真状态。

## 绘图

```powershell
.\.venv\Scripts\python.exe reproduction/plot_squid.py --run reproduction/runs/squid-baseline-01
```

脚本加载已保存轨迹和参考曲线，生成长度、速度对照图以及本次模拟的两列 TXT。结果保存在运行目录 `plots/`。

- `--output PATH`：指定绘图输出目录。
- `--reference PATH`：指定参考曲线目录；当前脚本检查文件中的 `APPROXIMATE` 来源标记。
- 视频可使用保存的回调数据另行生成。

## 参考曲线

`recover_s8.py` 将补充材料第20页 Figure S8 的人工像素锚点转换为坐标，输出到 `recovered_reference_s8/`：

```powershell
.\.venv\Scripts\python.exe reproduction/recover_s8.py
```

四个文件采用空白分隔的两列格式：

| 文件 | 第一列 | 第二列 |
| --- | --- | --- |
| `tentacle_length_vs_time_exp_Kier.txt` | 时间 ms | 实验触腕总长 mm |
| `tentacle_length_vs_time_sim_Kier.txt` | 时间 ms | 历史模型触腕总长 mm |
| `tentacle_velocity_vs_time_exp_Kier.txt` | 时间 ms | 实验相对基部伸展速度 m/s |
| `tentacle_velocity_vs_time_sim_Kier.txt` | 时间 ms | 历史模型相对基部伸展速度 m/s |

恢复数据采用图上原有时间坐标，稀疏人工锚点用于近似对照。坐标标定和全部锚点保存在脚本中，`recovery_check.png` 用于检查提取结果。

## 执行记录

语法编译、命令行帮助和三帧合成轨迹绘图检查已完成。合成测试位于 `.cache/plot-smoke-synthetic/`。真实基线重算待执行。

详细参数、报错和文献来源见[实验记录](BASELINE_REPORT.md)。
