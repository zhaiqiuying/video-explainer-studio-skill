---
name: video-explainer-studio
description: "制作带动态信息图、神经网络中文讲解配音、以及虚拟形象口型/手势同步的科普讲解视频（MP4，1920×1080）。主题与结构不限（综述、单点深挖、教程、对比、观点均可），支持 5–15 分钟口播、22 种信息图版式、数字滚动与高亮辉光动画、可选虚拟形象对口型。当用户要求做视频、生成讲解视频、制作科普视频、加虚拟形象对口型或把文稿做成视频，且追求专家级内容精准度与科技视觉质感时，应使用本技能。"
agent_created: true
---

# 视频讲解工作室（Video Explainer Studio）

将「主题 → 精准文稿 → 分镜信息图 → 自然配音 → 虚拟形象口型/手势 → 成片 MP4」沉淀为一条可复用流水线。
视觉、动画、配音、合成逻辑与内容彻底解耦：每次只换主题内容（`scene.json` + 可选 `avatar_cutout.png`），
其余引擎直接复用。

## 核心能力

- **22 种信息图版式**：封面、推文/引用、双栏对比、边界澄清、数据卡、时间线、范式转向、分层栈、章节页、大数字对比、条形图、splits、警示卡、步骤、上下文清单、工作流卡、角色定位、国内外格局、结语，以及 bullets / quote / flow 通用版式。
- **两级内容动画**：入场段（错峰淡入、数字滚动计数、条形生长、时间线点亮）+ 无缝循环段（关键数字/金句依次高亮放大与辉光、背景光斑漂移、扫描线、时间线光点脉冲）。
- **自然中文配音**：edge-tts 神经网络语音（默认晓晓女声），口语化改写避免机器念稿感。
- **虚拟形象口型 + 手势**：白底立绘自动抠图，音频能量包络驱动程序化口型（闭/微张/中张/大张/O 型）与 Q 版讲解手势，支持呼吸摆动；透明背景无黑框。
- **双 FIFO 零落盘合成**：头像帧流与主画面帧流同时管道喂给编码器，磁盘峰值最低，不会撑爆空间。

## 何时使用

- 用户要制作任意主题的科普/讲解/评测/教程视频，尤其是需要数据可视化、时间线、对比图表时。
- 用户已有文稿或分镜，要转成带动画和配音的视频。
- 用户要求「右下角加个虚拟形象对口型」「加手势」「文字加高亮强调」「画面别太静态」等升级。

## 工作流程

### 第 0 步：环境准备（首次）

```bash
P=/Users/rachel/.workbuddy/binaries/python/versions/3.13.12/bin/python3
$P -m pip install --quiet edge-tts imageio-ffmpeg playwright pillow numpy
$P -m playwright install chromium
```
无系统 `ffmpeg`/`ffprobe` 也能工作（用 `imageio-ffmpeg` 自带二进制）。edge-tts 需联网。

### 第 1 步：内容研究与核验（专家级精准度的关键）

- 主题涉及事实、数据、产业现状时，先用 `domain_search` / `WebSearch` 做多轮并行交叉验证，覆盖到最新年份。
- **每个数字都要带出处与统计口径**；对易误读的数据加严谨限定（例如「基准任务行为 ≠ 生产代码比例」）。
- 锁定 2–3 个「内行才懂」的关键转折/判别标准，作为专家信号。
- 若用户已给完整文稿，跳过研究直接进第 2 步。

### 第 2 步：建立项目并编写 `scene.json`

从 `assets/project_template/` 复制骨架到新项目目录，编辑：
- `project.json`：品牌名、输出文件名、fps、动画时长、虚拟形象开关与位置。
- `scene.json`：数组，每项一幕，含 `kind`（版式）、`tag`、`voice`（口语化旁白）及该版式的数据字段。
- 详见 `references/scene_schema.md`（22 种版式的字段定义与示例）。

**写旁白的准则**（决定成片是否像真人讲解）：
- 按说话习惯断句，用逗号/破折号制造呼吸停顿，加自然语气词（「那它到底是什么？」「好，热闹讲完了。」）。
- 数字、英文按中文口播习惯改写（「百分之六十一」「2月2号」），避免机器生硬念出符号。
- 每幕旁白时长控制在约 20–45 秒；全片 5–10 分钟对应 12–20 幕。
- 文稿同步另存一份 `文稿.md`（含时间轴与数据来源表）便于审阅。

### 第 3 步：虚拟形象校准（可选，仅首次/换形象时）

1. 让用户上传白底卡通立绘，运行抠图：
   ```python
   import avatar as av
   av.cutout_avatar("原图.png", "avatar_cutout.png")
   av.calibrate_grid("avatar_cutout.png")   # 生成 _calib_full.png / _calib_mouth.png
   ```
2. 用视觉检查网格图，读取**嘴部中心 `(mx, my)`、嘴宽 `mw`** 与**双手锚点**：
   - 嘴部中心应落在双眼瞳孔中轴上（可用像素色差与双眼中轴交叉验证，避免偏右）。
   - 采样嘴周真实肤色写入 `skin`，避免补丁色差。
3. 把参数写入 `avatar_config.json`，详见 `references/avatar_calibration.md`。
4. 先出 6 帧口型/手势测试条确认自然度，再进入全片渲染。

### 第 4 步：生成配音 → 能量 → 成片

```bash
$P scripts/voice.py <项目目录> --voice xiaoxiao --rate +22%
$P -c "import sys;sys.path.insert(0,'scripts');import avatar;avatar.build_energy('<项目目录>',20)"
$P scripts/render.py <项目目录>
```
`render.py` 会自动完成：拼接音轨 → 双 FIFO 流式渲染每幕动画 → 叠加虚拟形象 → 输出 MP4。
无虚拟形象时加 `--no-avatar`；只改某几幕旁白时用 `voice.py --only 0,3,5` 后重建 energy 再渲染。

### 第 5 步：验证与交付

- 用 `ffmpeg -i <成片>` 检查 Duration 与音视频流。
- 抽取多个时间点帧，用视觉检查：内容无溢出/重叠、高亮生效、右下角形象透明无黑框、口型居中且随语音开合、不遮挡关键数据。
- 用 `present_files` 交付 MP4（及 `文稿.md`）。

## 关键避坑（已验证）

| 坑 | 解法 |
|---|---|
| 系统 `say` 配音机械感强 | **一律用 edge-tts 神经网络语音**，并把旁白口语化改写 |
| WebM 透明通道在合成时丢失，头像带黑框 | 绝不用 WebM 传 alpha；用双 FIFO `rawvideo rgba` 直接叠加（或 MOV+qtrle） |
| 无损透明视频 + 逐帧 PNG 撑爆磁盘 | 用 `render.py` 的双 FIFO 零落盘流式方案，截图以 JPEG 直接管道编码 |
| 内容容器 `position:relative` 导致 `.foot` 绝对定位与正文重叠 | 所有注释/来源用正常流布局，不用 absolute 贴底 |
| 数字滚动丢小数位 | `animator.py` 按目标数字自动保留小数位（如 10.5%） |
| FIFO 输入顺序与 filter 引用对调导致输出异常 | 固定 `[0:v]`=头像、`[1:v]`=主画面，见 `render.py` |
| 缺 `ffprobe` | 用 `ffmpeg -i` 的 stderr 正则解析 `Duration` |

## 资源索引

- `scripts/scene_types.py` — 22 种版式 CSS 与 HTML 生成（`make_html`）
- `scripts/animator.py` — 入场 + 循环动画引擎（`animated_html`，支持 `scene["focus"]` 自定义高亮焦点）
- `scripts/voice.py` — edge-tts 配音与时长清单
- `scripts/avatar.py` — 抠图、网格校准、音频能量、口型与手势渲染
- `scripts/render.py` — 双 FIFO 零落盘流式合成主入口
- `references/scene_schema.md` — 版式数据格式与示例
- `references/avatar_calibration.md` — 形象校准方法与参数
- `references/workflow.md` — 完整 SOP、环境依赖与排错
- `assets/project_template/` — 可直接复制的项目骨架
