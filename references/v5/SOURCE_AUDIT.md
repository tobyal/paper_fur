# V5 主参考核查与工程适配

所有原始论文和上游代码保存在服务器 `references/v5`、`third_party/v5`；提交号和 PDF SHA-256 见 `source_manifest.json`。不修改上游，不将本项目命名为它们的官方复现。

| 来源 | 核查位置 | 本项目采用与边界 |
|---|---|---|
| [Graph-of-Skills](https://aclanthology.org/2026.emnlp-main.2614/) | 论文 §3.2–3.3、§5.2；`gos/core/retrieval.py` 的 `build_transition_matrix`、`personalized_pagerank` | 原实现按类型添加正反向转移并迭代扩散；消融含反向边移除。V5 借鉴操作输入输出和反向检索动机，按用户补充设计改为有界 AND-OR 搜索，不实现语义技能检索、PPR 主算法或其任务基准。 |
| [CoG](https://aclanthology.org/2026.acl-long.708/) | 论文 §3.2、§3.3、§4.3；`CoG/main_freebase.py`、`CoG/freebase_func.py:perform_refinement` | 论文描述软关系蓝图和失败后的受控回溯。固定提交中检查到的 `perform_refinement` 将检索路径与模型内部知识结合生成答案，再做实体检查；不能把这一函数称为本项目几何依赖失效传播的官方实现。V5 使用显式几何失败、OR 替代操作、有限预算和 RDF 失效传播，保留未解决状态。 |
| [BYOKG-RAG](https://aclanthology.org/2025.emnlp-main.1417/) | 论文公开方法介绍、官方 `awslabs/graphrag-toolkit` 固定提交 | 仅借鉴多策略证据获取；未运行其 LLM 问答系统。 |
| [GraphAgent](https://aclanthology.org/2025.emnlp-main.1339/) | 论文公开方法介绍、`GraphAgent-inference/serve_graph_agent.py` | 借鉴计算对象与任务执行的连接；未训练或复现其语言模型。 |
| [GNN-RAG](https://aclanthology.org/2025.findings-acl.856/) | 论文公开方法介绍、官方 `cmavro/GNN-RAG` 固定提交 | 图结构相关性参考。V5 使用可解释的分隔影响面积；未采用 GNN 检索器。 |

优先级 `availability × reliability × topology_importance / (cost + ε)`、约束割集、缺口转为知识目标、RDF 唯一知识源，均按 `KNOWLEDGE_MECHANISM_ADDENDUM.md` 实施，是否有效由实际实验决定。RDF 本身不被视为相对等价规则实现的独立算法增益。
