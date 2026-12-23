# 完整 SOP 与环境排错

## 环境依赖（ macOS 已验证 ）

- Python：`/Users/rachel/.workbuddy/binaries/python/versions/3.13.12/bin/python3`
- 包：`edge-tts imageio-ffmpeg playwright pillow numpy`
- 浏览器：`playwright install chromium`
- 系统无 `ffmpeg` / `ffprobe` 命令也能工作：所有脚本通过 `imageio_ffmpeg.get_ffmpeg_exe()` 取内置二进制。
- edge-tts 需联网；Chromium 首次安装需联网。

## 端到端命令

```bash
P=/Users/rachel/.workbuddy/binaries/python/versions/3.13.12/bin/python3
S=~/.workbuddy/skills/video-explainer-studio/scripts
PROJ=/path/to/your-project

# 复制模板
cp -r ~/.workbuddy/skills/video-explainer-studio/assets/project_template "$PROJ"

# 1) 生成配音（口语化旁白写在 scene.json 的 voice 字段）
$P "$S/voice.py" "$PROJ" --voice xiaoxiao --rate +22%

# 2) 计算音频能量包络（驱动口型/手势；--no-avatar 时可跳过）
$P -c "import sys;sys.path.insert(0,'$S');import avatar;avatar.build_energy('$PROJ',20)"

# 3) 一键流式渲染成片
$P "$S/render.py" "$PROJ"
```

## 增量修改

| 需求 | 操作 |
|---|---|
| 改某几幕旁白文本 | 编辑 `scene.json` → `voice.py $PROJ --only 0,3,5` → `avatar.build_energy()` → `render.py` |
| 换音色 / 语速 | `voice.py $PROJ --voice yunyang --rate +18%` → 重建 energy → `render.py` |
| 改品牌名 / 输出名 / 动画节奏 | 编辑 `project.json` → 直接 `render.py` |
| 调高亮元素 | 在该幕 `scene.json` 加 `"focus": [".big", ".foot"]` → 直接 `render.py` |
| 关闭 / 开启虚拟形象 | `project.json` 的 `avatar.enabled`，或 `render.py --no-avatar` |
| 换虚拟形象 | 见 `avatar_calibration.md` 重新校准参数 |

音色预设：`xiaoxiao`（女·自然讲解，默认）、`yunxi`（男·活泼）、`yunyang`（男·专业新闻）、`xiaoyi`（女·温柔）。

## 时长与节奏控制

- 目标 5–10 分钟：12–20 幕，每幕旁白 20–45 秒。
- edge-tts 语速 `+22%` 兼顾自然与紧凑；口语化改写会让文本变长，若超 10 分钟优先精简旁白而非一味提速。
- 动画参数（`project.json`）：`intro_sec` 默认 2.4、`loop_sec` 默认 3.6、`glow_scale` 默认 0.085、`fps` 默认 20。
  每幕循环段会无缝重复直到该幕旁白结束，因此任意时长都不会出现"后半段静止"。

## 排错清单

1. **ffmpeg 报 `Invalid argument` 或输出尺寸异常** → 检查 FIFO 顺序：`[0:v]` 必须是头像 rawvideo，`[1:v]` 必须是主画面 mjpeg；`overlay` 的宽高须为偶数。
2. **头像出现黑框** → alpha 丢失。确认走的是 `render.py` 的 `rawvideo rgba` 路径，不要改用 WebM。
3. **磁盘空间不足** → `render.py` 已零落盘；若仍不足，检查是否残留 `_render_tmp` 或旧版大文件，清理后重跑。
4. **文字重叠/裁切** → 缩减该幕文案字数或卡片数量；所有 `src`/`note`/`foot` 均为正常流布局，通常不会重叠。
5. **数字动画显示小数异常** → 确保数字与单位写在同一字符串（如 `10.5%`），`animator.py` 正则会提取并保留小数位。
6. **高亮没打到想要的元素** → 在该幕显式写 `"focus"`（CSS 选择器数组），用浏览器检查元素实际 class。
7. **配音时长与画面不同步** → 换过旁白后必须重建 `energy.json`（`avatar.build_energy`），`render.py` 以 energy 帧数为准。
8. **口型偏右/肤色有补丁/手悬空** → 按 `avatar_calibration.md` 重新校准 `mx/my/mw/skin/hand_l/hand_r`。

## 质量校验（交付前必做）

- `ffmpeg -i 成片.mp4` 确认 Duration 与 H.264 + AAC 双流。
- 抽取 4 个时间点（早/中/后/末）的帧，逐张视觉检查：
  - 主内容清晰、无溢出重叠、高亮/辉光生效
  - 右下角形象透明背景干净、口型居中且随语音开合、手势自然、不遮挡数据
- 若某个时间点头像恰好闭嘴属正常（静音/停顿），多抽几帧对比开合变化。
