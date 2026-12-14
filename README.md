# 酒泉家乡概念片 · Jiuquan Opus-Style Film (v4)

基于 [Kevin-730325/Opus5.5-Promo-skill](https://github.com/Kevin-730325/Opus5.5-Promo-skill) 的跨文化实测作品与改进实践：**甘肃酒泉（Jiuquan, Gansu）**主题概念宣传片（**v4 终版**）。

> **核心实践结论 / Core Takeaway:**
> 在把 Opus 5.5 风格从原版“微观器物《咫尺万象》”迁移到“城市、地标、地貌与美食”时，不应为了强行套用圆弧遮罩而牺牲主体本身的识别度与几何结构；这一风格的灵魂在于 **严丝合缝的鼓点卡点转场 + 主体鲜明的几何特征 + 上半区纯净留白**，让弧线仅在器物碗沿、夜光杯口、沙丘与地平线等处自然存在。

---

## 成品观看与下载（1080p 有声成片）

- **仓库内直接下载 v4 终版 MP4**：[`output/Jiuquan_Hometown_OpusStyle_v4.mp4`](output/Jiuquan_Hometown_OpusStyle_v4.mp4)（`1920×1080` · `25 fps` · `502` 帧 · `20.08 s` · H.264 + 48 kHz 立体声 AAC）
- **GitHub Releases 下载（含 v4 终版 + v3 强行圆弧对照版完整有声 1080p MP4）**：[Releases v4.0](https://github.com/whao91211-dotcom/jiuquan-opus-style-film/releases/tag/v4.0)

---

## 效果对比：v3（强行圆弧化） vs v4（保留主体几何特征 + 卡点转场）

### 1. 同步卡点转场对比（全长 20.08 s · 38 镜）
> 左：`v3` 强行圆弧遮罩切块；右：`v4` 保留主体几何骨架与自然弧线

![v3 vs v4 side-by-side beat comparison](docs/v3_vs_v4_beat_comparison.gif)

### 2. 代表性镜头对比（莫高窟 / 玉门关 / 月牙泉 / 金塔胡杨林 / 酒泉酿皮 / 敦煌光热电站）
![Before vs After Key Shots](docs/v3_vs_v4_hero_comparison.jpg)

### 3. 全片 38 镜分镜总览对比（Contact Sheet）
![38-Shot Contact Sheet Comparison](docs/v3_vs_v4_contact_sheets.jpg)

---

## 项目特点与制作结构

1. **全画幅纯合成视觉体系（37 镜不重样，Shot 38 首尾闭环）**
   - 全部 37 个独立场景均为 Nano Banana 纯合成视觉资产（`assets/gen_v2/` 16 张 + `assets/gen_v4/` 21 张），覆盖 35mm 胶片摄影、敦煌矿物设色/水彩赛璐璐、手工撕纸拼贴与微距质感纹理；其中最后 2 个后半段超短切镜（`n19_pavilion_night.jpg`、`n20_mogao_eaves.jpg`）因生成配额限制，从同系列高清全景画幅中长焦裁切月泉阁夜景与莫高窟九层楼飞檐，保持纯合成视觉一致性。
2. **中英双语五体书法渐进排版**
   - **前半段（Shots 1–14，0.00–8.76 s）**：9 张无编号中英双语酒泉风物卡（楷体 `STKAITI` + `Georgia`），按每镜上方背景明暗自动切换象牙白 / 墨黑极性；
   - **后半段（Shots 15–37，8.76–16.00 s）**：小篆（自汉关）→ 隶书（入烟火）→ 魏碑（越祁连）→ 行楷（向星辰）逐级放大的弯月曲线基线排版，3× 超采样与仿印墨迹颗粒；并为 4 个主体较高的镜头自动添加渐变 `top_pad` 顶部留白防遮挡；
   - **片尾升空（Shot 38，16.00–20.08 s）**：与开场祁连日出呼应的升空闭环镜头，「大漠向星辰 / From Silk Road to the Stars」渐变为楷体「酒  泉 / Jiuquan · Gansu」。
3. **严格对齐上游鼓点时间轴**
   - 直接读取上游 `circular-world-film/assets/timeline.json`（`25 fps`、`502` 帧、`38` 个硬切点）并无损复用 `reference-score.m4a`。

---

## 本地复现指南

> 为尊重原 Skill 版权与商用字体许可，本公开仓库未直接内置 `circular-world-film/`（原片配乐与帧表在原作者压缩包内）及商用小篆字体文件，按以下步骤即可在本地完整重现渲染：

1. **安装 Python 依赖**
   ```bash
   pip install -r requirements.txt
   ```
2. **放置上游时间表与配乐**
   - 从 [Kevin-730325/Opus5.5-Promo-skill](https://github.com/Kevin-730325/Opus5.5-Promo-skill) 下载 `circular-world-film-skill.zip`，解压后将 `circular-world-film/` 放到本仓库根目录（使 `circular-world-film/assets/timeline.json` 与 `circular-world-film/assets/audio/reference-score.m4a` 可用）。
3. **准备字体**
   - 将小篆字体放到 `assets/fonts/fangzhengxiaozhuan.TTF`（Windows 环境下脚本默认调用系统内置的 `STLITI.TTF`、`STXINWEI.TTF`、`STXINGKA.TTF`、`STKAITI.TTF`、`georgia.ttf`）。
4. **预检、预览与渲染**
   ```bash
   python build_jiuquan_v4.py --check
   python build_jiuquan_v4.py --preview
   python build_jiuquan_v4.py
   ```
   渲染完成后将输出至 `output/Jiuquan_Hometown_OpusStyle_v4.mp4`。

---

## 致谢与上游反馈

- 致谢原作者 [@Kevin-730325](https://github.com/Kevin-730325) 开源 [Opus5.5-Promo-skill](https://github.com/Kevin-730325/Opus5.5-Promo-skill)。
- 我们已整理向后兼容的 `subject_geometry` 构图模式增强建议并向原仓库发起 PR：[Kevin-730325/Opus5.5-Promo-skill#1](https://github.com/Kevin-730325/Opus5.5-Promo-skill/pull/1)，以便后续创作者在保留原版圆弧工作流的同时，也能更顺畅地制作城市、建筑与风物题材作品。
