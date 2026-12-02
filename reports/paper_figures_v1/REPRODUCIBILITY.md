# 图表再生成与文件定位

图表来源提交：`38ad39323fa75721ab5f61a4780fe66c16a12220`；新分支：`research/paper-figures-v1`。主要工作区仍为 `ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur`，本机仅镜像源码、紧凑绘图数据、图件、表和报告。原始几何、全 RDF、候选全集、IDF/SQL、全年逐时输出仍在服务器。

在服务器既有 `.venv_v2` 环境运行：

```bash
.venv_v2/bin/python scripts/paper_figures_v1/build_all.py --stage all
.venv_v2/bin/python scripts/paper_figures_v1/validate_figures.py
.venv_v2/bin/python scripts/paper_figures_v1/finalize_delivery.py
```

第一条只读取既有产物并制图，不执行重建或仿真。克隆 Git 仓库而没有服务器原始资产时，数值绘图数据可以阅读，涉及真实几何或时间聚合的重新提取需要恢复 manifest 指定的源文件；不得将缺文件当成方法失败。

单独生成某组：

```bash
.venv_v2/bin/python scripts/paper_figures_v1/build_all.py --stage Q --only Q04
.venv_v2/bin/python scripts/paper_figures_v1/build_all.py --stage K --only K03
```

只重新排版保存的图表规格，不重新提取科学结果：

```bash
.venv_v2/bin/python scripts/paper_figures_v1/build_all.py --stage rerender --only Q
.venv_v2/bin/python scripts/paper_figures_v1/build_all.py --stage atlas
```

本机调用使用 `scripts/remote.ps1 -Command '...'`。沿用已存在的 17891 反向代理，不另开 SSH 转发；本轮制图无需下载外部实验数据或安装新依赖。

[figure_manifest.csv](../../results/paper_figures_v1/figure_manifest.csv) 逐图记录来源、案例、父提交、生成脚本、数据路径、选例、统计单位、主张和限制；[plot_data](../../results/paper_figures_v1/plot_data) 保存数值绘图规格和场景配置，每个引用源含 SHA256。源数据中的少量局部几何提取只是图示，不是全原始数据同步。SVG/PDF 中三维层栅格化，统计元素仍可编辑。

[validation.json](../../results/paper_figures_v1/validation.json) 核对 52 组、全部子图、PNG 分辨率、PDF/SVG 签名、来源哈希、原交付文件、V4/Paper/父级冻结文件、统计分母和 HTML 链接。视觉检查记录另见 [VISUAL_QA.md](VISUAL_QA.md)。[DATA_ISSUES.md](DATA_ISSUES.md) 说明同输入核验与窗口修复计数的只读澄清。

本轮保存的完整源文件、代码和图件哈希见 [delivery_manifest.json](../../results/paper_figures_v1/delivery_manifest.json)。该清单描述图表交付版本，不声称绘图脚本曾在科学实验前冻结。

完成图像检查后运行 `finalize_delivery.py` 重新生成索引、自动验证、中文逐图报告和交付哈希清单。最后在本机或任意完整交付镜像运行 `python scripts/paper_figures_v1/verify_delivery.py`，仅用标准库核对全部交付字节；不需要服务器原始资产。
