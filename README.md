........................................................................# 🗺️ Knowledge Map

<p align="center">
  <img src="https://img.shields.io/badge/Version-4.1-blue" alt="Version">
  <img src="https://img.shields.io/badge/Codex-Skill-10A37F" alt="Codex Skill">
  <img src="https://img.shields.io/badge/Python-3.9+-3776AB" alt="Python">
  <img src="https://img.shields.io/badge/Language-中文-orange" alt="Language">
  <img src="https://img.shields.io/badge/Offline-Supported-success" alt="Offline">
</p>

<p align="center">
  <strong>让知识形成体系，让学习有迹可循。</strong>
</p>

<p align="center">
  前置知识分析 · 知识体系构建 · 交互式知识地图 · 学习路径规划
</p>

---

## 📖 项目简介

Knowledge Map 是一款面向 Codex 的智能知识地图生成 Skill。

当你准备学习一本书、一门课程或者一个完全陌生的领域时，
它可以帮助你建立完整的知识框架，梳理知识点之间的关系，
分析需要掌握的前置知识，并生成可交互的学习地图。

你是否遇到过以下问题？

- 面对一本几百页的专业书籍，不知道从哪里开始。
- 学习过程中频繁遇到陌生概念，缺乏必要的前置知识。
- 阅读了大量内容，却无法形成完整的知识体系。
- 知道每一章讲了什么，却不清楚章节之间的联系。
- 不知道哪些知识需要精读，哪些可以暂时跳过。
- 学习结束后，缺少有效的复习和自测方法。

Knowledge Map 希望通过知识可视化，帮助你解决这些问题。

## ✨ 核心功能

### 🧠 1. 前置知识分析

根据学习目标和已有基础，自动梳理：

- 必须提前掌握的知识
- 可以边学边补的知识
- 可选的拓展知识
- 容易忽略的知识盲区
- 前置知识自测题及通过标准

### 🌳 2. 知识体系构建

将复杂的知识拆解成清晰的层级结构。

```text
核心学习主题
├── 前置知识
│   ├── 基础理论
│   ├── 必备技能
│   └── 数学工具
├── 核心知识模块
│   ├── 基本概念
│   ├── 核心原理
│   ├── 关键公式
│   └── 应用场景
├── 进阶知识模块
│   ├── 深入分析
│   ├── 综合应用
│   └── 工程实践
└── 知识检验
    ├── 章节自测
    ├── 综合案例
    └── 学习进度
```

### 🕸️ 3. 交互式知识地图

生成可以直接在浏览器中打开的交互式 HTML 文件。

| 功能 | 说明 |
|:---|:---|
| 知识搜索 | 通过关键词、概念或章号定位知识点 |
| 节点点击 | 查看对应知识模块及章节 |
| 关联高亮 | 突出当前模块和相关知识联系 |
| 地图缩放 | 放大查看知识细节 |
| 地图拖动 | 放大后自由移动查看区域 |
| 一键复位 | 恢复初始显示比例 |
| 框架切换 | 在知识地图与知识框架之间切换 |
| 学习导览 | 按推荐顺序逐步学习 |
| 学习进度 | 标记已掌握的章节 |
| 本地保存 | 使用浏览器本地存储记录进度 |
| 章节自测 | 点击展开问题的参考答案 |

### 📚 4. 逐章知识框架

对于书籍类学习任务，保留原书章节编号和名称，
并为每一章整理以下内容：

- 本章需要解决的核心问题
- 重点知识和理解难点
- 核心公式及适用条件
- 与其他章节的关联
- 实际应用场景
- 自测题与参考答案
- 知识掌握标准

### 🧭 5. 个性化学习路径

根据用户基础、学习目标以及知识之间的依赖关系，
制定推荐阅读顺序。

```mermaid
flowchart TD
    A[确定学习目标] --> B[分析已有基础]
    B --> C[识别前置知识]
    C --> D{是否掌握}
    D -->|否| E[补充基础知识]
    E --> D
    D -->|是| F[学习核心知识]
    F --> G[理解知识之间的关系]
    G --> H[综合案例实践]
    H --> I[自测与复习]
    I --> J{是否达到学习目标}
    J -->|否| F
    J -->|是| K[进阶学习]
```

---

## 🎯 使用案例

以《精通开关电源设计（第2版）》为例。

### 输入

```text
$knowledge-map 帮我学习《精通开关电源设计（第二版）》。
```

### 知识地图示意

```mermaid
mindmap
  root((开关电源设计))
    前置知识
      电路基础
      模拟电子技术
      电磁学
      自动控制原理
    拓扑与磁性元件
      Buck 降压
      Boost 升压
      Buck-Boost 升降压
      反激与正激
      磁芯选择
    器件与热设计
      MOSFET
      功率二极管
      导通损耗
      开关损耗
      PCB布局
      热管理
    架构与反馈控制
      同步整流
      反馈环路
      波特图
      环路补偿
      多相交错
      功率因数校正
    电磁干扰与验证
      EMI测量
      共模噪声
      差模噪声
      滤波器设计
      综合设计验证
```

### 知识框架示意

| 知识模块 | 对应章节 | 核心学习内容 |
|:---|:---|:---|
| 拓扑与磁性元件 | 第1～5章 | 功率变换原理、电感、变压器和磁芯 |
| 器件与热设计 | 第6～8、10、11章 | 器件选型、功率损耗、PCB 和热管理 |
| 架构与控制 | 第9、12～14章 | 新型拓扑、反馈控制、多相和 PFC |
| 电磁干扰与验证 | 第15～19章 | EMI、滤波器、稳定性和综合设计 |

以上为按学习主题重新归纳的示意，实际输出会根据用户提供的资料和学习目标调整。

---

## 🚀 快速安装

### 环境要求

| 环境 | 要求 |
|:---|:---|
| Codex | 支持 Agent Skills |
| Python | 建议 3.9 及以上 |
| Pillow | 可选，用于生成 PNG |
| 浏览器 | Chrome、Edge 等现代浏览器 |
| 操作系统 | Windows / macOS / Linux |

### 方式一：Git 安装（推荐）

#### Windows PowerShell

```powershell
git clone https://github.com/haihai-x/knowledge-map.git "$HOME\.agents\skills\knowledge-map"
```

#### macOS / Linux

```bash
git clone https://github.com/haihai-x/knowledge-map.git ~/.agents/skills/knowledge-map
```

### 方式二：手动安装

1. 点击 GitHub 页面右上方的 `Code`。
2. 选择 `Download ZIP`。
3. 解压下载的压缩包。
4. 将文件夹重命名为 `knowledge-map`。
5. 将整个文件夹放入 Codex 的用户技能目录。

Windows：

```text
C:\Users\你的用户名\.agents\skills\knowledge-map
```

macOS / Linux：

```text
~/.agents/skills/knowledge-map
```

确保安装后的目录结构如下：

```text
knowledge-map/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── example.json
│   └── structure.json
└── scripts/
    ├── render_map.py
    ├── render_knowledge.py
    └── render_interactive.py
```

如果已在 `~/.codex/skills/` 安装同名技能，
请避免重复安装。

### 安装可选依赖

如果希望同时生成高清 PNG 图片，请安装 Pillow。

```bash
python -m pip install Pillow
```

安装完成后，在 Codex 中输入 `$knowledge-map`。

如果没有立即识别到技能，可以重新启动 Codex。

---

## 💡 使用方法

### 1. 学习一本书

```text
$knowledge-map 帮我分析《深入理解计算机系统》，
生成全书知识地图、前置知识和逐章重点。
```

### 2. 学习一个陌生领域

```text
$knowledge-map 我想从零开始学习人工智能，
请帮我建立完整的知识体系和学习路径。
```

### 3. 根据已有基础学习

```text
$knowledge-map 我已经掌握了 C 语言和单片机基础，
现在想学习嵌入式 Linux，请分析我的知识盲区，
并生成一份交互式知识地图。
```

### 4. 根据上传的 PDF 或笔记学习

上传文件后输入：

```text
$knowledge-map 根据我上传的资料生成知识地图，
提炼重点知识、核心公式以及各章节之间的联系。
```

### 5. 从零散概念补全知识体系

```text
$knowledge-map 我知道 MOSFET、PWM、电感和电容，
但是不理解它们如何组成一个开关电源。
请将这些概念放入完整的知识体系中，
并补充我缺少的知识。
```

---

## 📝 推荐提示词模板

```text
$knowledge-map

学习对象：

已有基础：

学习目标：

请完成以下任务：

1. 分析学习该主题需要掌握的前置知识。
2. 构建完整的知识体系和层级框架。
3. 提炼核心概念、重点、难点及公式。
4. 展示知识点之间的依赖关系。
5. 主动补充容易忽略的知识盲区。
6. 制定从基础到进阶的学习路线。
7. 为每个章节设计自测题和掌握标准。
8. 提供能够串联多个知识模块的实际案例。
9. 生成支持搜索、点击、缩放和进度保存的交互地图。
10. 输出 HTML、Markdown、SVG 和 PNG 文件。
```

---

## 🛠️ 独立运行绘图程序

除了在 Codex 中调用 Skill，也可以直接使用 Python
将已有的结构化 JSON 数据转换成知识地图。

在仓库根目录下运行以下命令。

### 生成交互式知识地图

```bash
python scripts/render_interactive.py references/structure.json demo
```

运行完成后，使用浏览器打开 `demo.html`。

### 生成静态知识地图和知识框架

```bash
python scripts/render_knowledge.py references/structure.json demo
```

### 生成学习流程图

```bash
python scripts/render_map.py references/example.json roadmap
```

### 自定义学习导览顺序

```bash
python scripts/render_interactive.py references/structure.json demo "第1章,第3章,第4章,第5章"
```

可以参考以下示例自行编辑知识地图数据：

- [知识地图数据示例](references/structure.json)
- [学习流程图数据示例](references/example.json)

Codex 负责理解学习材料和组织知识内容，
Python 绘图程序负责将结构化数据转换为可视化文件。

---

## 📦 输出文件

典型输出目录如下：

```text
outputs/
├── 知识地图.html
├── 知识地图.md
├── 知识地图.png
├── 知识地图.svg
├── 知识地图-知识框架.png
└── 知识地图-知识框架.svg
```

| 文件格式 | 用途 |
|:---|:---|
| HTML | 离线交互学习、搜索、导览及进度记录 |
| Markdown | 编辑学习笔记、整理个人知识库 |
| PNG | 图片查看、分享及打印 |
| SVG | 矢量缩放、高清展示及二次编辑 |

对于章节较多的书籍，可以进一步生成全书总览图和分专题详细图。

---

## 🔄 更新方式

如果通过 Git 安装，可以在技能目录中执行：

```bash
git pull --ff-only
```

如果通过 ZIP 安装，请下载最新版本，
备份自己的修改后再更新技能文件夹。

---

## ❓ 常见问题

### Q1：必须提供整本书的 PDF 吗？

不需要。

可以提供书名、目录、学习笔记或完整教材。
提供的材料越完整，知识地图通常越贴近实际内容。

仅有目录时，章节重点和练习属于学习建议。

### Q2：生成的 HTML 需要联网吗？

生成后的交互式知识地图可以离线打开。

通过 Codex 分析书籍或查询外部资料时，
可能仍然需要网络连接。

### Q3：学习进度保存在哪里？

学习进度通过浏览器的 localStorage 保存在本地。

建议使用同一个浏览器打开同一路径的 HTML 文件。
清除浏览器数据、移动文件或更换设备可能影响进度恢复。

### Q4：为什么没有生成 PNG 图片？

请确认已经安装 Pillow：

```bash
python -m pip install Pillow
```

同时需要系统中存在可用的中文字体。

### Q5：中文显示为方框怎么办？

可以通过以下环境变量手动指定字体文件：

- `MAP_FONT`：常规字体
- `MAP_FONT_BOLD`：粗体字体

Windows PowerShell 示例：

```powershell
$env:MAP_FONT = "C:\Windows\Fonts\msyh.ttc"
$env:MAP_FONT_BOLD = "C:\Windows\Fonts\msyhbd.ttc"
```

### Q6：如何让 Codex 识别这个 Skill？

检查以下内容：

- 文件夹名称是否为 `knowledge-map`。
- 文件夹根目录是否包含 `SKILL.md`。
- 是否安装到了正确的技能目录。
- 是否存在重复安装的同名技能。

可参考 [OpenAI 官方 Skills 文档](https://developers.openai.com/codex/skills/)。

---

## 🗓️ 版本历史

| 版本 | 主要更新 |
|:---|:---|
| V1.0 | 前置知识分析、全书框架及章节重点 |
| V2.0 | 学习流程图、PNG 和 SVG 导出 |
| V3.0 | 中心发散式知识地图、独立知识框架 |
| V4.0 | 知识补全、交互式地图生成规范 |
| V4.1 | 独立 HTML 生成器、搜索、节点交互、导览与进度记录 |

## 🚧 后续计划

- [ ] 深色模式
- [ ] 知识节点自由拖拽与布局调整
- [ ] 学习进度导入与导出
- [ ] 知识点掌握程度评估
- [ ] 间隔重复复习机制
- [ ] 错题记录与薄弱知识点分析
- [ ] 多本书籍知识关联
- [ ] Obsidian 双向链接支持
- [ ] PDF 导出
- [ ] 3D 知识关系图谱
- [ ] 自动生成学习计划

---

## 🤝 参与贡献

欢迎通过以下方式参与项目：

- 提交 Issue 反馈问题
- 提出新的功能建议
- 分享实际使用案例
- 优化知识地图布局和交互体验
- 提交 Pull Request

提交示例时，请避免包含个人隐私、未授权教材全文或敏感资料。

## 🙏 致谢

本项目的知识补全与交互可视化设计参考了：

- [lorrainelam/knowledge-map-visualizer](https://github.com/lorrainelam/knowledge-map-visualizer)
- [OpenAI Agent Skills](https://developers.openai.com/codex/skills/)

感谢相关项目提供的设计思路。

---

<p align="center">
  <strong>如果这个项目对你的学习有所帮助，欢迎点一个 ⭐ Star！</strong>
</p>

<p align="center">
  Made with ❤️ by <a href="https://github.com/haihai-x">haihai-x</a>
</p>
