# -*- coding: utf-8 -*-
"""一键流式合成主入口（双 FIFO 零落盘，规避磁盘空间不足）。

用法：
  python render.py <project_dir> [--no-avatar] [--regen-voice] [--voice xiaoxiao] [--rate +22%]

流程：
  1) 读 scene.json / project.json
  2) 若无配音则调用 voice.py 生成（edge-tts）+ durations.json
  3) 若启用虚拟形象，调用 avatar.py 生成 energy.json
  4) 拼接完整音轨 full.m4a（体积很小）
  5) 双 FIFO：头像 RGBA 帧流 + 浏览器截图 JPEG 帧流 → ffmpeg overlay → 最终 MP4
     全程不落盘大体积中间帧或无损透明视频，磁盘峰值最低。
"""
import os, re, sys, json, subprocess, threading, argparse
import imageio_ffmpeg

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_types as st
import animator as an
import avatar as av
import voice as vc
from playwright.sync_api import sync_playwright

FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H = 1920, 1080


def load_cfg(project_dir):
    p = os.path.join(project_dir, "project.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def concat_audio(project_dir, tmp):
    durations = json.load(open(os.path.join(project_dir, "durations.json")))
    alist = os.path.join(tmp, "audio.txt")
    with open(alist, "w") as f:
        for i in range(len(durations)):
            f.write(f"file '{os.path.join(project_dir, 'voice', f'{i:02d}.mp3')}'\n")
    aud = os.path.join(tmp, "full.m4a")
    subprocess.run([FF, "-y", "-f", "concat", "-safe", "0", "-i", alist,
                    "-c:a", "aac", "-b:a", "160k", "-ar", "44100", aud],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return aud


def run(project_dir, no_avatar=False, regen_voice=False, voice_name="xiaoxiao", rate="+22%"):
    cfg = load_cfg(project_dir)
    scenes = json.load(open(os.path.join(project_dir, "scene.json"), encoding="utf-8"))
    fps = cfg.get("fps", 20)
    intro = cfg.get("intro_sec", 2.4)
    loop = cfg.get("loop_sec", 3.6)
    n_intro = int(round(fps * intro))
    n_loop = int(round(fps * loop))
    brand = cfg.get("brand", "EXPLAINER")
    out_name = cfg.get("output", "科普讲解视频.mp4")
    final = os.path.join(project_dir, out_name)
    acfg = cfg.get("avatar", {})
    use_avatar = (not no_avatar) and acfg.get("enabled", True)

    # 1) 配音
    vp = os.path.join(project_dir, "voice", "00.mp3")
    if regen_voice or not os.path.exists(vp):
        vc.gen_all(project_dir, vc.VOICE_PRESETS.get(voice_name, voice_name), rate)
    durations = json.load(open(os.path.join(project_dir, "durations.json")))
    if len(durations) != len(scenes):
        raise ValueError("durations.json 与 scene.json 幕数不一致")

    tmp = os.path.join(project_dir, "_render_tmp")
    os.makedirs(tmp, exist_ok=True)
    aud = concat_audio(project_dir, tmp)

    # 2) 虚拟形象与能量
    renderer = None
    envs = None
    if use_avatar:
        ep = os.path.join(project_dir, "energy.json")
        if not os.path.exists(ep):
            envs = av.build_energy(project_dir, fps)
        else:
            envs = json.load(open(ep))
        renderer = av.AvatarRenderer(project_dir, fps, config=acfg)
        flat_env = [float(e) for env in envs for e in env]
    else:
        flat_env = []

    # 每幕帧数严格按 energy（=duration*fps）推导，保证音画同步
    scene_frames = [len(e) for e in envs] if use_avatar else [int(round(d * fps)) for d in durations]
    total_frames = sum(scene_frames)

    # 3) 组装 ffmpeg 命令
    cmd = [FF, "-y"]
    if use_avatar:
        afifo = os.path.join(tmp, "av.fifo")
        if os.path.exists(afifo): os.remove(afifo)
        os.mkfifo(afifo)
        av_h = acfg.get("display_height", 430)
        av_w = int(renderer.AW * av_h / (renderer.AH + 12))
        x = W - av_w - acfg.get("pad_right", 34)
        y = H - av_h - acfg.get("pad_bottom", 22)
        fc = (f"[0:v]scale={av_w}:{av_h}[av];"
              f"[1:v][av]overlay={x}:{y}:shortest=1[v]")
        cmd += ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{renderer.AW}x{renderer.AH+12}",
                "-r", str(fps), "-i", afifo]
    cmd += ["-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(fps), "-i", "-",
            "-i", aud]
    if use_avatar:
        cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "2:a"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a", "-vf", "format=yuv420p"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
            "-c:a", "copy", "-movflags", "+faststart", final]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    # 4) 头像帧写入线程（帧数与主画面严格对齐）
    if use_avatar:
        def avatar_writer():
            try:
                with open(afifo, "wb") as f:
                    for cnt in range(total_frames):
                        e = flat_env[cnt] if cnt < len(flat_env) else 0.0
                        f.write(renderer.compose(e, cnt / fps, 0).tobytes())
                print("avatar stream done:", total_frames, flush=True)
            except Exception as ex:
                print("avatar writer error:", ex, flush=True)
        th = threading.Thread(target=avatar_writer, daemon=True)
        th.start()

    # 5) 主画面逐帧写入（JPEG 直接管道，零落盘）
    written = 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        for i, s in enumerate(scenes):
            hp = os.path.join(tmp, f"h{i:02d}.html")
            open(hp, "w", encoding="utf-8").write(an.animated_html(s, i, len(scenes), cfg, brand))
            pg.goto("file://" + hp)
            for k in range(scene_frames[i]):
                ms = (k * (1000.0 / fps) if k < n_intro
                      else (intro + ((k - n_intro) % n_loop) * (1.0 / fps)) * 1000.0)
                pg.evaluate(f"window.__setTime({ms})")
                proc.stdin.write(pg.screenshot(type="jpeg", quality=92))
                written += 1
            os.remove(hp)
            print(f"scene {i+1:02d}/{len(scenes)} frames={scene_frames[i]} total={written}", flush=True)
        b.close()
    try: proc.stdin.close()
    except Exception: pass
    if use_avatar: th.join()
    err = proc.stderr.read().decode("utf-8", "ignore")
    rc = proc.wait()
    if rc != 0:
        print("FFMPEG ERROR:", err[-2500:])
        raise SystemExit(rc)

    # 清理临时（FIFO 不是普通文件，isfile() 会返回 False，需直接 remove）
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    r = subprocess.run([FF, "-i", final], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", r.stderr)
    print(f"\nFINAL: {final}  {os.path.getsize(final)/1024/1024:.1f} MB  Duration: {m.group(0) if m else '?'}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--no-avatar", action="store_true", help="不叠加虚拟讲解形象")
    ap.add_argument("--regen-voice", action="store_true", help="重新生成全部配音")
    ap.add_argument("--voice", default="xiaoxiao", help="音色预设：xiaoxiao/yunxi/yunyang/xiaoyi")
    ap.add_argument("--rate", default="+22%", help="语速，如 +22%")
    a = ap.parse_args()
    run(a.project_dir, a.no_avatar, a.regen_voice, a.voice, a.rate)
