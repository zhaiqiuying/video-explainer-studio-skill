# -*- coding: utf-8 -*-
"""神经网络中文配音：edge-tts 生成口语化旁白 + 每幕时长清单。

依赖：pip install edge-tts imageio-ffmpeg（需联网）
默认音色 zh-CN-XiaoxiaoNeural（女声·新闻/小说·Warm，最贴近真人讲解）。
可选男声：zh-CN-YunxiNeural（云希·活泼）、zh-CN-YunyangNeural（云扬·专业新闻）。
"""
import os, re, json, asyncio, subprocess, argparse
import edge_tts, imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()

VOICE_PRESETS = {
    "xiaoxiao": "zh-CN-XiaoxiaoNeural",   # 女声·自然讲解（推荐）
    "yunxi": "zh-CN-YunxiNeural",         # 男声·年轻活泼
    "yunyang": "zh-CN-YunyangNeural",     # 男声·专业新闻
    "xiaoyi": "zh-CN-XiaoyiNeural",       # 女声·温柔
}


def duration(path):
    """用 ffmpeg -i 的 stderr 解析时长，避免依赖 ffprobe。"""
    r = subprocess.run([FF, "-i", path], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", r.stderr)
    if m:
        h, mi, se = m.groups()
        return int(h) * 3600 + int(mi) * 60 + float(se)
    return 4.0


def gen_all(project_dir, voice_name="zh-CN-XiaoxiaoNeural", rate="+22%", only=None):
    scenes = json.load(open(os.path.join(project_dir, "scene.json"), encoding="utf-8"))
    vdir = os.path.join(project_dir, "voice")
    os.makedirs(vdir, exist_ok=True)
    durations = [0.0] * len(scenes)
    for i, s in enumerate(scenes):
        if only is not None and i not in only:
            p = os.path.join(vdir, f"{i:02d}.mp3")
            if os.path.exists(p):
                durations[i] = round(duration(p), 2)
            continue
        text = s.get("voice", "").replace("\n", "")
        if not text:
            raise ValueError(f"第 {i+1} 幕缺少 voice 旁白文本")
        out = os.path.join(vdir, f"{i:02d}.mp3")
        c = edge_tts.Communicate(text, voice_name, rate=rate)
        asyncio.run(c.save(out))
        d = duration(out)
        durations[i] = round(d, 2)
        print(f"[{i+1:02d}/{len(scenes)}] {d:5.1f}s", flush=True)
    total = sum(durations)
    json.dump(durations, open(os.path.join(project_dir, "durations.json"), "w"))
    print(f"\n总时长: {total:.1f}s = {total/60:.2f} min")
    return durations


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--voice", default="xiaoxiao", help="音色预设或完整 edge-tts 语音名")
    ap.add_argument("--rate", default="+22%", help="语速，如 +22% / -5%")
    ap.add_argument("--only", default="", help="只重生成指定幕序号，逗号分隔，如 0,3,5")
    a = ap.parse_args()
    vname = VOICE_PRESETS.get(a.voice, a.voice)
    only = set(int(x) for x in a.only.split(",") if x.strip()) if a.only else None
    gen_all(a.project_dir, vname, a.rate, only)
