# 模型论：为什么数学家敢让函数吃下一个虚数？

![poster](poster.png)

一部 **17 分钟**的数学科普片。它不开在"复数函数"这门课上，而是从 **e^i = ?** 这一个动作出发，追问一个更大的问题：

> 为什么我们有理由把一个原本定义在实数上的函数，推广到复数、矩阵、有限域和其他数学结构？

**成片**：[bilibili · BV1pzyJzWEhV](https://www.bilibili.com/video/BV1pzyJzWEhV/)　｜　1920×1080 · 30 fps · 17:00　｜　本仓库收录字幕、海报与插片源码（成片 317 MB，不入库）。

---

## 一、片子在讲什么

七幕，27 个镜头：

| 幕 | 时间 | 这一幕在做什么 |
|---|---|---|
| 一 · 一个问题 | 0:00–1:40 | 指数函数机器吞下 i，屏幕只剩 `e^i = ?`；把"凭什么扩大定义域"摆上台面 |
| 二 · 公理化与模型 | 1:40–4:20 | 欧几里得五公设 → 定理树悬空 → 平面/空间/超立方三种模型 → 模型论框架：一致 ⟺ 有模型 |
| 三 · 同一规则，不同世界 | 4:20–6:55 | 垂线在二维必平行、三维可异面；数系是四种结构；1÷2 失败 → 填洞 → 完备 → 代数闭 |
| 四 · 代数推广 | 6:55–9:10 | `x²+2x+1` 吃下矩阵与有限域；`(x+1)²` 仍成立、`AB≠BA`；代数到此为止 |
| 五 · 距离与极限 | 9:10–12:20 | e^√2 靠有理数逼近；度量四公理；模长与乘法相容；`\|i\| = 1` |
| 六 · 复分析 | 12:20–14:40 | 幂级数定义 e^z；代入 i；实虚部分开；欧拉公式；指数就是旋转 |
| 七 · 回看 | 14:40–17:00 | 结构网络；"规则决定可能性，模型呈现可能性" |

---

## 二、怎么做的

片子用 **DeepSeek Harness（DSH）** 编排：分镜表 → 场景代码 → 渲染 → 抽帧检查 → 回填，全部在一个任务里推进。

- **画面**：Remotion 场景（`scene-0…26.tsx`）+ 真 WebGL2 片元着色器背景——7 块色斑沿 24–40 s 闭环漂移、加色叠成 mesh gradient，带抖动抗色带；不是 CSS 渐变。
- **插片**：Manim CE 0.19 渲染幂级数螺旋（部分和在复平面上收敛到 `cos1 + i·sin1`），黑底渲染后用 `screen` 混合叠进画面，见 [`manim/inserts2.py`](manim/inserts2.py)。
- **配音**：143 句 edge-tts 中文旁白（zh-CN-XiaoxiaoNeural，−4%），离线混成一条音床。
- **字幕**：143 条烧入画面，另附 [`subtitles.srt`](subtitles.srt)。
- **质检**：抽帧查色带、响度（−19.5 LUFS / 真峰值 −4.8 dBFS）、音画对位。

### 三个绕不开的坑

1. **143 条音轨会把 Remotion/ffmpeg 的表达式解析器撑爆**。所以配音先离线混成一条 `voice-all.mp3`，见 [`manim/mix_voice.py`](manim/mix_voice.py)；再把音床写回 timeline，音轨从 143 条降到 1 条。
2. **每帧音量回调会被编译成嵌套 if()**，300 级淡入淡出直接溢出。所以底噪与配音的增益也在离线阶段烘死，见 [`manim/bake_mix.py`](manim/bake_mix.py)。
3. **Manim 的黑底与 Remotion 的深色背景会互相打架**。插片只画几何、不画文字（字形交给 Remotion 图层），再用 `screen` 混合，让线条像"长"在背景上。

---

## 三、仓库内容

```
README.md
poster.png                 海报帧（5:57）
subtitles.srt              143 条字幕（可导入剪映 / PR）
manim/
  inserts2.py              Manim 插片场景（EulerSpiral 等）
  mix_voice.py             143 句配音 → 一条对位音床
  bake_mix.py              配音 + 底噪 → 最终混音
  write_srt.py             timeline → subtitles.srt
  flatten_audio.py         把 143 条 voice cue 压成 1 条
  clear_audio.py           清空音轨（重混前用）
  preview-phasor.png       插片预览：相量
  preview-euler.png        插片预览：欧拉公式
```

## 四、重跑插片与混音

脚本默认读 `$MATH_VIDEO_ROOT`（DSH motion 工程目录，含 `timeline.json` 与 `assets/`）：

```bash
export MATH_VIDEO_ROOT=/path/to/.drawai-motion/v2/<hash>

# 1) 渲染插片（需要 manim）
manim -qh manim/inserts2.py EulerSpiral

# 2) 143 句配音 → 一条音床
python manim/mix_voice.py

# 3) 配音 + 底噪 → 最终混音，并写回 timeline
python manim/bake_mix.py

# 4) 导出字幕
python manim/write_srt.py
```

成片在 DSH 里用 `motion_render {action:"start"}` 渲染；渲完把音轨混回去（Remotion 的 audio 表达式在 17 分钟、143 条音轨时会撑爆 ffmpeg）：

```bash
ffmpeg -i .out/film-master.mp4 -i assets/audio/mix.mp3 \
       -map 0:v:0 -map 1:a:0 -c:v libx264 -crf 22 -preset medium -c:a aac -b:a 192k \
       -shortest -movflags +faststart .out/film.mp4
```

## 五、已知取舍

- 深色大渐变在 8 bit 下仍有轻微色带（535 s 处最长 17 级阶梯），肉眼不明显；彻底消掉要走 10 bit。
- 底噪是合成的低频 drone（55/82.5/110 Hz + 棕噪声），不是配乐。
- 节奏偏"安静的纪录片"，不少镜头只有一两条线加一句旁白——这是选择，不是省事。

## 六、许可

- 代码（`manim/*.py`）：MIT
- 影片、字幕、海报：© 邓俊伟，保留权利；引用请注明出处并附原片链接。

---

## English

A 17-minute math documentary on why we are entitled to extend a function defined on the reals to the complex plane, matrices and finite fields — told through `e^i = ?`, Euclid's postulates, model theory, metric spaces and complex analysis. Built end-to-end with DeepSeek Harness: Remotion scenes, a real WebGL2 fragment-shader background, Manim inserts composited with a screen blend, 143 TTS narration lines mixed offline, and burned-in subtitles. This repo ships the subtitles, poster and Manim/audio tooling; the film itself is on [bilibili](https://www.bilibili.com/video/BV1pzyJzWEhV/).
