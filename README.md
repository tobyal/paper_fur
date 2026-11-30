# Engineering Knowledge-Constrained DM–BIM–BEM · V1

本项目已完成 72 个唯一建筑、24 个核心建筑、423 个缺陷模型、2,922 次转换运行和 99 个能耗模型条件的 V1 实验。

- [完整实验报告](reports/v1/EXPERIMENT_REPORT_V1.md) · [浏览器版报告](reports/v1/EXPERIMENT_REPORT_V1.html)
- [结果摘要](results/v1/summary.json) · [逐案例结果](results/v1/case_metrics.csv)
- [科研图表](figures/v1/) · [实验表格](results/v1/tables/)
- [来源与版本](references/SOURCES.md) · [研究任务](references/RESEARCH_BRIEF_V1.md)

执行目录：`ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur`。本机镜像：`E:\0-paper_projects\paper_fur`。

```bash
export http_proxy=http://127.0.0.1:17891 https_proxy=http://127.0.0.1:17891
bash scripts/bootstrap.sh
bash scripts/reproduce.sh
```

正式结果对应固定 MOOSAS 提交 `a933c6f84d421d2efcfe32ec4be6995c33034ffe`、EnergyPlus 23.1。BTG 和部分原始 IDF 的实际失败保留在报告；供暖/制冷为理想热需求。完整研究边界、失败数量及指标定义请以报告为准。

## Git 归档范围

本仓库保存研究代码、配置、测试、文献与数据来源元信息、中文实验报告、19 张图的 PNG/PDF/SVG、绘图数据、结果表和案例级评价记录。数据文件、第三方软件、虚拟环境和大体量逐案例仿真目录由 `.gitignore` 排除，可按上面的脚本恢复环境与数据。

完整 V1 交付归档为 `artifacts/paper_fur_v1_full.tar.gz`，同时保存在上述服务器工作目录和本机目录中，大小 645,797,018 字节，SHA-256：`88cf6680d187d4f7638c85e86927169d2fae76a8e52d34035033452cc12951f9`。该归档包含 27,761 个已校验文件；Git 中后续增加的仓库说明和版本管理配置单独维护。

在 Linux 克隆本仓库后，运行 `bash scripts/bootstrap.sh` 获取固定版本依赖和公开数据，再运行 `bash scripts/reproduce.sh` 重建实验结果。逐案例仿真原始文件保存在完整归档中，报告里的 `experiments/` 路径对应解包后的目录。
