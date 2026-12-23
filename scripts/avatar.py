# -*- coding: utf-8 -*-
"""通用虚拟讲解形象：抠图去白底 + 嘴部/手部参数化校准 + 音频能量驱动口型与手势。

对二次元立绘采用「程序化口型驱动」而非 AI 唇形同步：干净、不崩坏、严格贴合配音节奏。
首次使用需通过 calibrate_grid() 生成网格图确定 MX/MY/MW 与手部锚点，写入 avatar_config.json。
"""
import os, json, math, subprocess
import numpy as np
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter
from collections import deque

FF = imageio_ffmpeg.get_ffmpeg_exe()

DEFAULT_CONFIG = {
    "enabled": True,
    "cutout": "avatar_cutout.png",
    "mx": 146, "my": 196, "mw": 22,          # 嘴部中心与宽度（原图像素）
    "skin": [252, 242, 241],                  # 嘴周真实肤色（采样自原图）
    "mouth_dark": [158, 86, 92],
    "mouth_light": [222, 140, 146],
    "hand_l": [40, 470],                      # 左手锚点（原图像素，手腕中心落点）
    "hand_r": [251, 470],                     # 右手锚点
    "hands": True,
    "display_height": 430,                    # 成片中显示高度（1080p）
    "pad_right": 34, "pad_bottom": 22,
    "bob_amp": 1.8,
}


def cutout_avatar(src, out, white_thresh=232, color_tol=18):
    """从白底截图抠出人物：边缘连通泛洪去白 + 最大连通域清理 + 柔化边缘 + 裁边。"""
    im = Image.open(src).convert("RGBA")
    arr = np.array(im).astype(np.int16)
    rgb = arr[:, :, :3]
    h, w = rgb.shape[:2]
    white = (rgb.min(axis=2) > white_thresh) & ((rgb.max(axis=2) - rgb.min(axis=2)) < color_tol)
    bg = np.zeros((h, w), bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if white[y, x] and not bg[y, x]:
                bg[y, x] = True; q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if white[y, x] and not bg[y, x]:
                bg[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not bg[ny, nx] and white[ny, nx]:
                bg[ny, nx] = True; q.append((ny, nx))
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    am = Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.6))
    arr[:, :, 3] = np.array(am)
    out_im = Image.fromarray(arr.astype(np.uint8))
    # 只保留最大连通域（清掉鼠标指针等杂点）
    mask = arr[:, :, 3] > 40
    seen = np.zeros_like(mask); best = []
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not seen[y, x]:
                comp = []; qq = deque([(y, x)]); seen[y, x] = True
                while qq:
                    cy, cx = qq.popleft(); comp.append((cy, cx))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True; qq.append((ny, nx))
                if len(comp) > len(best): best = comp
    keep = np.zeros_like(mask)
    for y, x in best: keep[y, x] = True
    arr[:, :, 3] = np.where(keep, arr[:, :, 3], 0).astype(np.uint8)
    out_im = Image.fromarray(arr.astype(np.uint8)).crop(Image.fromarray(arr.astype(np.uint8)).getbbox())
    out_im.save(out)
    print("cutout saved:", out, "size:", out_im.size)
    return out_im


def calibrate_grid(cutout, out_prefix="_calib"):
    """生成全图网格与嘴部精细网格，供人工/视觉模型读取嘴部与手部坐标。"""
    im = Image.open(cutout).convert("RGBA")
    bg = Image.new("RGBA", im.size, (15, 23, 42, 255)); bg.alpha_composite(im)
    d = ImageDraw.Draw(bg)
    for x in range(0, im.width, 50):
        d.line([(x, 0), (x, im.height)], fill=(255, 255, 0, 90), width=1)
        d.text((x + 2, 2), str(x), fill=(255, 255, 0, 255))
    for y in range(0, im.height, 50):
        d.line([(0, y), (im.width, y)], fill=(255, 255, 0, 90), width=1)
        d.text((2, y + 2), str(y), fill=(255, 255, 0, 255))
    bg.convert("RGB").save(f"{out_prefix}_full.png")
    # 嘴部默认落在脸部中下区，按经验裁 central 40%~75% 高度
    x0, x1 = int(im.width * 0.35), int(im.width * 0.72)
    y0, y1 = int(im.height * 0.28), int(im.height * 0.43)
    crop = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * 6, (y1 - y0) * 6))
    b2 = Image.new("RGBA", crop.size, (20, 28, 45, 255)); b2.alpha_composite(crop)
    d2 = ImageDraw.Draw(b2)
    for x in range(x0, x1 + 1, 5):
        px = (x - x0) * 6; d2.line([(px, 0), (px, b2.height)], fill=(255, 255, 0, 90), width=1)
        if x % 10 == 0: d2.text((px + 2, 2), str(x), fill=(255, 255, 0, 255))
    for y in range(y0, y1 + 1, 5):
        py = (y - y0) * 6; d2.line([(0, py), (b2.width, py)], fill=(255, 255, 0, 90), width=1)
        if y % 10 == 0: d2.text((2, py + 2), str(y), fill=(255, 255, 0, 255))
    b2.convert("RGB").save(f"{out_prefix}_mouth.png")
    print("calibration grids saved:", f"{out_prefix}_full.png", f"{out_prefix}_mouth.png")
    print("参考：嘴部中心应落在双眼中轴上；可用像素色差/双眼瞳孔中心交叉验证")


def audio_energy(mp3_path, duration, fps):
    """解码 mp3 为单声道 PCM，按帧计算归一化 RMS 能量包络。"""
    raw = subprocess.run(
        [FF, "-v", "error", "-i", mp3_path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
        capture_output=True).stdout
    pcm = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    n = int(round(duration * fps))
    hop = 16000 / fps
    env = np.zeros(n)
    for i in range(n):
        a = int(i * hop); b = min(len(pcm), int((i + 1) * hop))
        if b > a:
            env[i] = np.sqrt(np.mean(pcm[a:b] ** 2))
    env = np.convolve(env, np.ones(3) / 3, mode="same")
    hi = np.percentile(env, 96) if len(env) else 1.0
    if hi < 1e-4: hi = 1.0
    return np.clip(env / hi, 0, 1).tolist()


def build_energy(project_dir, fps=20):
    """遍历每幕配音，生成 energy.json（与画面帧数严格一一对应）。"""
    durations = json.load(open(os.path.join(project_dir, "durations.json")))
    envs = []
    for i, d in enumerate(durations):
        p = os.path.join(project_dir, "voice", f"{i:02d}.mp3")
        envs.append(audio_energy(p, d, fps))
    json.dump(envs, open(os.path.join(project_dir, "energy.json"), "w"))
    print("energy.json saved, frames per scene:", [len(e) for e in envs])
    return envs


class AvatarRenderer:
    def __init__(self, project_dir, fps=20, config=None):
        self.fps = fps
        self.cfg = {**DEFAULT_CONFIG, **(config or {})}
        cp = self.cfg.get("config_path")
        if cp and os.path.exists(cp):
            self.cfg.update(json.load(open(cp, encoding="utf-8")))
        else:
            local = os.path.join(project_dir, "avatar_config.json")
            if os.path.exists(local):
                self.cfg.update(json.load(open(local, encoding="utf-8")))
        cut = self.cfg["cutout"]
        if not os.path.isabs(cut):
            cut = os.path.join(project_dir, cut)
        self.AV = Image.open(cut).convert("RGBA")
        self.AW, self.AH = self.AV.size
        self.MX, self.MY, self.MW = self.cfg["mx"], self.cfg["my"], self.cfg["mw"]
        self.SKIN = tuple(self.cfg["skin"]) + (255,)
        self.MOUTH_DARK = tuple(self.cfg["mouth_dark"]) + (255,)
        self.MOUTH_LIGHT = tuple(self.cfg["mouth_light"]) + (255,)
        self.S = 4  # 手部超采样倍率

    def draw_mouth(self, base, openness):
        if openness < 0.08:
            return base
        img = base.copy(); d = ImageDraw.Draw(img)
        w = self.MW * (0.78 + 0.22 * min(1, openness * 1.3))
        h = 2 + 13 * openness
        x0, x1 = self.MX - w / 2, self.MX + w / 2
        y0, y1 = self.MY - h / 2, self.MY + h / 2
        d.ellipse([self.MX - self.MW / 2 - 2, self.MY - 3.5,
                   self.MX + self.MW / 2 + 2, self.MY + 3.5], fill=self.SKIN)
        d.ellipse([x0, y0, x1, y1], fill=self.MOUTH_DARK)
        if openness > 0.28:
            th = min(3.5, h * 0.32)
            d.rounded_rectangle([x0 + 2, y0 + 0.5, x1 - 2, y0 + th], radius=2, fill=(255, 250, 248, 255))
        if openness > 0.45:
            d.ellipse([self.MX - w * 0.28, self.MY + h * 0.05,
                       self.MX + w * 0.28, y1 - 0.5], fill=self.MOUTH_LIGHT)
        d.arc([x0 - 1, y0 - 1, x1 + 1, y1 + 1], 180, 360, fill=(168, 132, 128, 170), width=1)
        return img

    def _hand(self, pose, gesture, tilt):
        """画一只从袖口探出的 Q 版讲解手（4 倍超采样，锚点=手腕中心 (30,50)）。"""
        S = self.S; W, H = 60 * S, 60 * S
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        ax, ay = 30 * S, 50 * S
        rad = math.radians(tilt)
        def R(x, y):
            xr = x * math.cos(rad) - y * math.sin(rad)
            yr = x * math.sin(rad) + y * math.cos(rad)
            return (int(round(ax + xr * S)), int(round(ay + yr * S)))
        d.ellipse([R(-8, -4)[0], R(-8, -4)[1], R(8, 10)[0], R(8, 10)[1]], fill=self.SKIN)
        spread = 0.35 + 0.65 * gesture
        flen = 6 + 3 * gesture
        fw = 3.3
        for k in range(4):
            fx = -6 + k * 4.0
            ang = (k - 1.5) * 9 * spread
            dx = math.sin(math.radians(ang)) * flen * 0.6
            fy = -3 - flen * (0.86 + 0.14 * math.cos(math.radians(ang)))
            p0 = R(fx, -2); p1 = R(fx + dx, fy)
            d.line([p0, p1], fill=self.SKIN, width=int(fw * S))
            d.ellipse([p1[0] - int(fw / 2 * S), p1[1] - int(fw / 2 * S),
                       p1[0] + int(fw / 2 * S), p1[1] + int(fw / 2 * S)], fill=self.SKIN)
        sgn = -1 if pose == "L" else 1
        t0 = R(sgn * 7, 3); t1 = R(sgn * (11 + 3 * gesture), -4 - 3 * gesture)
        d.line([t0, t1], fill=self.SKIN, width=int(3.8 * S))
        d.ellipse([t1[0] - int(1.9 * S), t1[1] - int(1.9 * S),
                   t1[0] + int(1.9 * S), t1[1] + int(1.9 * S)], fill=self.SKIN)
        return img.resize((W // S, H // S), Image.LANCZOS)

    def compose(self, energy, t, scene_idx=0):
        bob = int(round(math.sin(t * 2.6) * self.cfg.get("bob_amp", 1.8)))
        frame = Image.new("RGBA", (self.AW, self.AH + 12), (0, 0, 0, 0))
        frame.alpha_composite(self.draw_mouth(self.AV, float(energy)), (0, max(0, bob)))
        if self.cfg.get("hands", True):
            e = float(energy)
            gL = max(0.05, min(1, 0.2 + 0.75 * e + 0.12 * math.sin(t * 2.0)))
            gR = max(0.05, min(1, 0.2 + 0.70 * e + 0.12 * math.sin(t * 2.0 + 1.8)))
            liftL = int(round(-3 - 12 * e - 3 * math.sin(t * 1.6)))
            liftR = int(round(-2 - 11 * e - 3 * math.sin(t * 1.6 + 1.3)))
            tiltL = 12 + 9 * e + 3 * math.sin(t * 1.5)
            tiltR = -12 - 9 * e - 3 * math.sin(t * 1.5 + 1.1)
            lx, ly = self.cfg["hand_l"]; rx, ry = self.cfg["hand_r"]
            frame.alpha_composite(self._hand("L", gL, tiltL), (int(lx - 30), int(ly - 50 + liftL + bob)))
            frame.alpha_composite(self._hand("R", gR, tiltR), (int(rx - 30), int(ry - 50 + liftR + bob)))
        return frame
