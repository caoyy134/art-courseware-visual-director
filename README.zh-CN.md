# Art Courseware Visual Director（美术交互课件视觉导演规范）

[English](README.md) | 简体中文

一套面向**美术、素描、艺术史与动漫交互式 HTML 课件**的反模板化**视觉导演 Agent Skill（v2.0）**。

它从真实美术课堂的痛点出发，强制 AI 摆脱千篇一律的 SaaS 卡片模板脸，围绕**本课真实素材取色**、**物理媒介质感**、**跨课风格防撞**、**教室大屏远距可读性**与**全离线单文件交付**，建立可复用、可验证的课件视觉导演工作流。

---

## 解决什么痛点？

让 AI 直接生成 HTML 演示课件时，课堂场景里最常见这 5 个问题：

1. **千课一面的模板脸**：每节课都是同一套“顶栏 + 胶囊按钮 + 圆角白底阴影卡片”；
2. **配色与素材脱节**：硬编码默认色板，和本课真实画作/参考图的色温与情绪打架；
3. **连续课程风格撞车**：连着几节课复用同样的明暗基调、色族与导航骨架，学生审美疲劳；
4. **教室后排看不清字**：沿用桌面网页 11–14px 小字，在 70–80 寸电视、7–8 米观距下难以辨认；
5. **断网教室与窄窗翻车**：依赖外网 CDN、远程字体或自动折行响应式，断网即裂图、侧栏预览即错位。

本 Skill 将这些一线教学打磨出的经验固化成一套标准的 `SKILL.md` 规范与辅助脚本。

---

## 核心亮点

### 1. 四大视觉拨盘（Design Dials）
在开工简报中显式标定 4 项具体参数，拒绝“做高级一点”“现代感”等模糊形容词：

| 拨盘 | 范围 / 取值 | 说明 |
| :--- | :--- | :--- |
| `DESIGN_VARIANCE` | `1–10` | 版式奔放度：`1–3` 学院讲义 → `4–6` 编辑画册 → `7–10` 漫画分镜/剪贴簿 |
| `MOTION_INTENSITY` | `1–10` | 动效强度：`1–3` 静谧轻切换 → `4–7` 滑杆/翻卡/透视 → `8–10` 镭射扫光/弹跳 |
| `VISUAL_DENSITY` | `1–10` | 视觉密度：`1–3` 美术馆大留白 → `4–6` 图解双栏 → `7–10` 档案夹/手账高密度陈列 |
| `SURFACE_TACTILITY` | 实体媒介词 | 必须用纯离线 CSS/SVG 呈现一种可感知的线下材质（如半调网点印刷纸、PVC 反光折痕、5mm 方格手账纸、丝绒蕾丝展台、蓝图硫酸纸、石膏墙面等） |

### 2. 五步强制工作流（SOP）
- **Step 0｜跨课防撞检查**：先读取 `references/style-registry.json`，禁止新课与最近 1–2 节课沿用相同的「明暗基调 + 主色族 + 导航/页面骨架」；
- **Step 1｜素材先导取色（60-30-10）**：运行 `scripts/analyze_assets.py` 分析本课真实参考图，按 60% 主导中性底面、30% 结构墨色、10% 高辨识度点缀色推导色板；
- **Step 2｜反模板黑名单 & 8 种世界观容器原型**：禁用企业后台顶栏与廉价模板色，按题材轮换 8 种世界观容器（**展厅暗墙、达芬奇手稿档案夹、工业蓝图测绘台、独立 Zine 漫格拼贴、谷圈 PVC 透明痛包橱窗、瑞士包豪斯撞色海报、活页胶带手账剪贴簿、丝绒缎带手工陈列台**）；
- **Step 3｜三风格样张先行门禁**：正式制作多页课件前，先输出轻量的 `style-tiles.html`，用真实素材呈现 3 套截然不同的方案（支持三栏对比 + 单方案全屏预览），教师拍板或指定混搭后再展开全课；
- **Step 4｜交付自检与风格回写**：检查 JS 语法、零外链/零裂图、宽屏 `1920×1080` 与窄窗 `760×780` 等比缩放表现，并将定稿视觉指纹回写至 `references/style-registry.json`。

### 3. 教室投屏与离线交付红线
- **图像主导极简文字**：图像/图解占比 **≥ 65%–85%**；长段口播与课表节奏下沉至配套教案（`*.md`），课堂计时仅保留可开关的独立悬浮倒计时器（快捷键 `T`）；
- **70–80 寸教室电视字号规范**（基于 `1440×810` 固定虚拟画布）：封面 `58–68px`、单页标题 `36–44px`、小标题/口诀 `22–26px`、正文 **≥ 19px**、图注/按钮/SVG 标注 **≥ 15px**；舞台内部严禁使用 `vw`/`vh`；
- **16:9 虚拟基准画布等比缩放舞台**：通过 `transform: scale(min(vw/1440, vh/810))` 实现任意窗口等比缩放，版式与换行纹丝不动、零重排、零滚动条；
- **100% 离线单文件自包含**：原始素材保留在 `assets/`，通过 Base64 内嵌进单文件 HTML，断网教室与单文件转发零裂图。

---

## 安装与使用

### 环境依赖
- Python 3.8+（仅运行素材取色脚本时需要）
- `Pillow` 图像处理库：

```bash
pip install -r requirements.txt
```

### 安装为 Agent Skill

将本仓库克隆或复制到对应 AI 工具的 Skills 目录中（保持 `SKILL.md` 位于目录根部）：

- **Antigravity**：
  ```bash
  git clone https://github.com/caoyy134/art-courseware-visual-director.git ~/.gemini/config/skills/art-courseware-visual-director
  ```
- **Claude Code / Cursor / Codex / Gemini CLI 等其他支持 Agent Skills 的工具**：
  放入对应工具的全局或项目级 `skills/art-courseware-visual-director/` 目录即可。

使用示例提示词：
> “请使用 `./assets/` 里的真实图片，按 `art-courseware-visual-director` 规范为这节素描课设计离线交互 HTML 课件，先给我看三套不同风格的 `style-tiles.html` 样张。”

---

## 素材自动取色脚本用法

对指定素材目录执行氛围分析与 60-30-10 配色推荐：

```bash
python scripts/analyze_assets.py "<素材目录路径>" --max-images 8
```

如需供脚本或 Agent 自动读取结构化结果，可加上 `--json` 参数：

```bash
python scripts/analyze_assets.py "<素材目录路径>" --max-images 8 --json
```

支持图片格式：`.jpg`、`.jpeg`、`.png`、`.webp`。

输出内容包括：
- 整体氛围（明暗基调、饱和度风格、冷暖色温倾向）
- 60-30-10 推荐候选色板（主导底面、结构墨色、高辨识度点缀色）
- 去重后的全局量化主色及占比
- 每张图片的尺寸、横竖幅版式、宽高比与代表色

---

## 仓库结构

```text
art-courseware-visual-director/
├── SKILL.md                              # 核心 Skill 规范文档（v2.0）
├── README.md                             # 英文说明文档
├── README.zh-CN.md                       # 简体中文说明文档
├── requirements.txt                      # Python 依赖（Pillow）
├── LICENSE                               # MIT 开源协议
├── .gitignore
├── scripts/
│   └── analyze_assets.py                 # 60-30-10 素材取色与氛围分析脚本
└── references/
    ├── style-registry.json               # 空白跨课防撞登记表模板
    └── style-registry.example.json       # 脱敏示例条目（供填写参考）
```

> **提示**：首次建立自己的跨课风格档案时，可参考 `references/style-registry.example.json` 的字段格式维护 `references/style-registry.json`。

---

## 后续计划

- 补充不同世界观容器原型对应的真实课件截图展示
- 增加可选的单文件 HTML 图片 Base64 自动内嵌打包脚本
- 提供开箱即用的 `style-tiles.html` 三风格样张 starter 模板

---

## 开源协议

本项目基于 [MIT License](LICENSE) 开源 — Copyright (c) 2026 caoyy134。
