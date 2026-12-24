# UwithCf.github.io

石远翔的个人求职作品集静态站点（手写 HTML/CSS，无外部依赖，GitHub Pages 部署）。

- 中文主页：<https://uwithcf.github.io/>
- 英文主页：<https://uwithcf.github.io/en.html>
- 技术写作：<https://uwithcf.github.io/articles/>

## 内容

- `index.html` / `en.html`：中英文作品集，含 6 个项目、真实界面截图、agentest 开源贡献状态、技能矩阵与联系方式
- `demo.html` / `demo-data.json`：campus-rag 离线演示页（7 条真实评测记录：回答、引用、置信度与 Top 3 检索片段；非实时推理）
- `jdgap-demo.html`：jd-gap 离线演示页（虚构示例简历 + 2 份示例 JD，覆盖率、匹配证据、缺失技能与学习清单）
- `booking-demo.html`：booking-system 离线演示页（时段预约交互模拟、条件 UPDATE 原子占位、229 单元测试 / 88 端到端 / 变异测试结果）
- `ragagent-demo.html`：rag-agent 离线演示（7 条评测任务 ReAct 轨迹回放 + 原始评测输出与边界）
- `promptregress-demo.html`：promptregress 离线演示（baseline / candidate 报告 + diff 回归门禁）
- `studyflash-demo.html`：study-flash 离线演示（6 张可翻面闪卡 + CSV / 原始笔记 / 边界）
- `microgpt-demo.html`：micro-gpt 离线演示（30 条样例逐位概率 + loss 曲线 + 训练证据）
- `articles/`：5 篇中文技术文章（校园 RAG 45 题基准、32 份真实 JD 盲标评测、手写微型 GPT、SQLite 并发占位与变异测试、rag-agent 最小 ReAct 与评测边界）
- `assets/`：4 张真实项目界面截图 + 1200×630 分享预览图
- `robots.txt` / `sitemap.xml`：基础搜索引擎收录配置

## 精选项目

| 项目 | 简介 | 可验证结果 |
|---|---|---|
| [campus-rag](https://github.com/UwithCf/campus-rag) | 校园知识库 RAG 问答助手 | 509 tests、核心包 100% 覆盖、45 题检索评测 |
| [jd-gap](https://github.com/UwithCf/jd-gap) | 岗位 JD 与简历技能差距分析 | 32 份真实 JD、321 项标注、盲标 F1 98.3% |
| [booking-system](https://github.com/UwithCf/booking-system) | Flask + SQLite 自习室预约系统 | 229 tests + 88 端到端检查、在线 demo |
| [rag-agent](https://github.com/UwithCf/rag-agent) | 4 个工具的极简 ReAct Agent | 101 tests、100% 覆盖 |
| [promptregress](https://github.com/UwithCf/promptregress) | 提示词回归测试与 CI 门禁 | 71 tests、100% 覆盖 |
| [study-flash](https://github.com/UwithCf/study-flash) | Markdown 笔记转 Anki 兼容闪卡 | 51 tests、100% 覆盖 |

开源贡献：[`srpadmanabhuni/agentest`](https://github.com/srpadmanabhuni/agentest) trace 级 pass/fail 测试用例，2 个 PR 已合并、2 个待合并。

## 相关链接

- GitHub：<https://github.com/UwithCf>
- Gitee 镜像：<https://gitee.com/shi-yuanxiang>
- 作品集站源码结构：`index.html` / `en.html` / `articles/` / `assets/` / `sitemap.xml` / `robots.txt`