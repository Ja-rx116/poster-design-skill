# Poster Design Skill

用自己的海报建立一份可以回看原图、核对判断的设计笔记。先逐幅记录构图、字形、色彩与视觉证据，再按需要归纳方法，或把方法用于新的设计简报。

**公开版 0.1.0** 从空库开始。仓库包含中文技能说明、Master Prompt、增量工作流、审计脚本和离线阅读器。没有预置收藏、审美结论或模型权重。

## 五分钟开始

需要 Python 3.10 或更新版本。把仓库放在可写的独立目录，每套收藏单独使用一个副本。

```sh
git clone https://github.com/Ja-rx116/poster-design-skill.git
cd poster-design-skill
python scripts/init.py
python scripts/audit.py
```

首次审计应显示 `valid: 0`、`weight_sum: "0"`、`issues: []`。初始化只运行一次。已有数据时直接审计，缺档请从备份恢复。

用支持本地技能的助手打开这个目录，指定 [SKILL.md](SKILL.md) 为入口。也可将整个文件夹安装到助手的技能目录，再按宿主要求重新加载。**每次只操作一份工作库**，重装或更新前先备份。识图需要能查看图像的助手，Python 脚本负责文件校验和展示。

### 第一次分析

附上一幅你可以授权处理的海报，发送下面的任务。

> 使用 $poster-design-skill，进入 LEARN。这是首批样本。请先检查索引，再分析附图。把看得见的证据和推断分开，辨认不出的文字保留为未知。写入记录后运行 AUDIT，列出编号和待确认项。

只想做设计时，也可以直接给出简报。

> DESIGN｜给社区夜间读书会做一张 A3 竖版海报。标题“灯下读书”，周六 19 时，社区图书馆。请用两种颜色，给出两个不同的阅读路径，说明远看和近看分别能读到什么。空库时请注明依据来自简报。

| 模式 | 任务与边界 |
| --- | --- |
| LEARN | 逐幅分析，记录原图、裁切和证据，疑似重复先挂起 |
| AUDIT | 检查编号、SHA-256、权重、覆盖率与缺失项，人工复核视觉判断 |
| SYNTHESIZE / BUILD | 按明确要求归纳全库，保留反例、限制及低频方法 |
| UPDATE | 新增作品后重算受影响的条目，对照同一组测试题 |
| DESIGN / CRITIQUE | 依照简报设计或评审，标明样本证据和专业判断各自的来源 |

默认每幅有效作品占 1/N。例外必须有明确授权与原因。这里的权重只用于统计。详见[主规范](references/Poster_Design_Master_Prompt_V1.0.md)、[增量采集](workflows/incremental-learning.md)与[记录示例](references/schema.md)。

## 在本机查看

```sh
python scripts/audit.py
python -m pip install Pillow
python scripts/reader.py review.html
```

用浏览器打开新生成的 `review.html`，可搜索、筛选并逐幅回看。选择新的输出名可以保留旧快照。仅阅读器依赖 [Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE)。仅对可信的自有记录使用 `python scripts/audit.py --external`，该选项还会读取来源表中的原始路径。

## 开源许可与素材边界

- 本仓库中作者有权许可的代码、提示词、说明和模板使用 [MIT 许可证](LICENSE)。允许使用、修改和商业分发，复制全部或实质性部分时须保留版权与许可声明。软件按原样提供。Pillow 等外部依赖适用各自许可。
- MIT 授权不包含参考海报、字体、照片、品牌标识、肖像或客户资料。导入、交给第三方模型处理、公开展示与商业使用可能需要不同许可。请分别核实授权和署名要求，避免照搬作品。生成结果需按实际素材与所用服务条款单独评估。
- 仓库不附带私人素材。运行后，原图在 `assets/originals/`，路径和分析在 `samples/`，HTML 内嵌预览图。脚本在本机工作，使用云端助手时应另行核对数据处理规则。请勿直接发布工作库或样本册。提交前检查 `git status` 和暂存区，忽略规则不能撤回已经跟踪的文件。
- 报告问题请在 [Issues](https://github.com/Ja-rx116/poster-design-skill/issues) 提供可公开的文件位置、版本和说明，省略私人原图、联系方式和本机路径。
