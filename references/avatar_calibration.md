# 虚拟形象校准指南

对二次元/卡通立绘，采用**程序化口型驱动**（音频能量包络 → 嘴部开合档位 + Q 版手势），
比 AI 唇形同步更干净、不会崩坏，且严格贴合配音节奏。首次使用或换形象时需校准一次。

## 1. 抠图去白底

```python
import sys; sys.path.insert(0, "<skill>/scripts")
import avatar as av
av.cutout_avatar("原图.png", "avatar_cutout.png")
av.calibrate_grid("avatar_cutout.png")  # 输出 _calib_full.png / _calib_mouth.png
```

`cutout_avatar` 的流程：从四边泛洪连通近白像素 → 置为透明 → 保留最大连通域（清掉鼠标指针等杂点）→
0.6px 高斯柔化边缘 → 裁掉全透明边。若原图不是白底，调低 `white_thresh` / `color_tol` 或改用其他抠图方式。

用视觉检查 `_calib_full.png` 放在深色背景上的效果：边缘干净、无白边、人物未被误抠。

## 2. 精确校准嘴部（最容易翻车：嘴巴偏右）

**不要目测估坐标**。用三步交叉验证：

1. **双眼中轴**：在 `_calib_full.png` 上量左右眼瞳孔中心 x，取均值 → 这是脸的中轴，嘴部中心必须落在它上面。
   （实测案例：双眼中轴 145.6，而最初目测设的 155 偏右了 9px，肉眼在成片上非常明显。）
2. **像素色差定位**：在无网格的嘴部纯净放大图上，取嘴线上方一行做肤色基准 `ref`，
   计算目标行每列与 `ref` 的欧氏色差，显著峰值的加权中心即嘴线真实中心。
3. **网格图复核**：看 `_calib_mouth.png`（每 5px 一格、每 10px 标注），确认 `(mx, my)` 与嘴宽 `mw`。

> 经验：卡通立绘嘴线常是很淡的小弧线，宽度约 20–25px（原图尺寸），高度几乎为 0。

## 3. 采样嘴周真实肤色

从嘴线左右两侧（避开嘴线与腮红）取 10×16 区域求中位 RGB，写入 `skin`。
肤色不匹配会出现明显的"补丁块"（实测案例：猜测值 (250,228,220) 偏红，真实值 (251,240,237) 更中性）。

## 4. 校准双手锚点

`hand_l` / `hand_r` 是双手手腕中心应落到的原图坐标（手图锚点为 (30,50)）：
- 看 `_calib_full.png` 下半身，找到卫衣袖口收窄处，手应从袖口自然探出，掌心朝内。
- 双手不要贴底被裁，也不要悬空；锚点偏低会像"从地下冒出来"。
- 若立绘本身没有手臂/袖子，设 `"hands": false` 关闭手势。

## 5. 出测试条确认

```python
import avatar as av, json
r = av.AvatarRenderer("<项目目录>", fps=20)
env = json.load(open("<项目目录>/energy.json"))[0]
strip = Image.new("RGBA", (r.AW*6, r.AH+12), (15,23,42,255))
for j,k in enumerate([0,8,18,30,45,60]):
    e = env[k] if k < len(env) else 0
    strip.alpha_composite(r.compose(e, k/20, 0), (j*r.AW, 0))
strip.convert("RGB").save("_avatar_strip.png")
```
视觉检查 6 帧对比：嘴在脸正中、开合形态自然、肤色无补丁、双手与袖口衔接自然。确认后再全片渲染。

## avatar_config.json 模板

```json
{
  "enabled": true,
  "cutout": "avatar_cutout.png",
  "mx": 146,
  "my": 196,
  "mw": 22,
  "skin": [252, 242, 241],
  "mouth_dark": [158, 86, 92],
  "mouth_light": [222, 140, 146],
  "hand_l": [40, 470],
  "hand_r": [251, 470],
  "hands": true,
  "display_height": 430,
  "pad_right": 34,
  "pad_bottom": 22,
  "bob_amp": 1.8
}
```

参数也可直接写在 `project.json` 的 `"avatar"` 对象里，此时无需单独 `avatar_config.json`。
`display_height` 控制成片中形象大小（1080p 下 430 较协调，位于右下角且不遮挡数据区）。
