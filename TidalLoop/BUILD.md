# 制作与署名 · Production & credits

[返回项目 · Back to Tidal Loop](../README.md) · [镜头与算法笔记 · Scene notes (中文)](DESIGN.md)

## 查看模型 · Explore the models

运行 `python TidalLoop/serve.py --open`，或者在 Windows 上双击 `TidalLoop/打开互动版.cmd`。点击「记忆之桥」查看第十章，拖动潮汐仪选章，滚轮缩放。点击「旋转模型」可查看茄子、番茄和虎斑猫。查看模型无需 Blender。<br>
Run `python TidalLoop/serve.py --open` or double-click `TidalLoop/打开互动版.cmd` on Windows. Select **记忆之桥** for chapter ten, drag the orrery to change chapters and scroll to zoom. Select **旋转模型** to inspect the eggplant, tomato and tabby. No Blender installation is needed to view the models.

## 本地重建 · Local render

1. 另存一份工作副本，构建会改写网页数据、插图和 Blender 文件。使用 Windows、Python 3.12、Blender 4.5、Node.js、OpenGL 3.3、支持 H.264 NVENC 的 NVIDIA 显卡，以及至少 35 GB 的缓存空间。Blender 不在 PATH 时设置 `BLENDER_EXE`。<br>
   Work in a separate copy. Rendering rewrites web data, artwork and Blender files. The production setup used Windows, Python 3.12, Blender 4.5, Node.js, OpenGL 3.3, an NVIDIA GPU with H.264 NVENC and at least 35 GB for the cache. Set `BLENDER_EXE` if Blender is outside PATH.

2. 在仓库根目录放入自己有权使用的 `Mili*.m4a` 和 `Mili*.srt`，各一个。乐曲时长约 212.32 秒。SRT 采用 UTF-8，英文在前，中文可省略。分镜依据这首歌的 [129 条时间码](timings.csv) 编排。<br>
   Place one audio file named `Mili*.m4a` and one UTF-8 subtitle file named `Mili*.srt` in the repository root. Use media you have permission to use. This edit follows a 212.32-second recording and [129 timed cues](timings.csv). Put English first in each cue. The Chinese translation is optional.

3. 从仓库根目录执行下列命令。首次运行会生成潮汐仪网格、字符画稿和黑洞序列。<br>
   Run these commands from the repository root. The first build generates the orrery mesh, character art and black hole sequence.

```powershell
cd TidalLoop
python -m pip install -r requirements.txt
python build.py 3 --rebuild-instrument
python serve.py --open
```

构建完成后重启播放器并刷新网页。播放器会从工程预览切换到两版 1080p60 成片。`C` 切换英文歌词与对白，`M` 切换声音。完整构建会重写 `current.js`。本地构建不会自动发布影片。<br>
After the build, restart the local server and reload. The regenerated `current.js` switches the player from the project viewer to the two 1080p60 masters. Press `C` to toggle the English lyrics and dialogue or `M` to mute. Local builds stay offline until you publish them.

## 网站管理 · GitHub Pages

[主入口](https://world-reflect-us.lishuiqiao.workers.dev/) 由 Cloudflare Workers 提供静态网页。[原体验网址](https://lishuiqiao.github.io/world-execute-me/) 保留完整播放器，提供两部影片和拖动预览图。主入口需要这些媒体文件。撤片时请同时处理两个站点。<br>
The [main site](https://world-reflect-us.lishuiqiao.workers.dev/) serves the player through Cloudflare Workers. [GitHub Pages](https://lishuiqiao.github.io/world-execute-me/) hosts the full fallback player, both films and the seek previews. If you withdraw the films, update both sites.

维护者在 [Actions → GitHub Pages](https://github.com/lishuiqiao/world-execute-me/actions/workflows/pages.yml) 选择 **Run workflow**，使用 `main` 分支。推送源码不会自动替换网站。<br>
Maintainers can open [Actions → GitHub Pages](https://github.com/lishuiqiao/world-execute-me/actions/workflows/pages.yml), select **Run workflow** and choose `main`. Pushing code leaves the live site unchanged.

| 操作 · Mode | 网站和上传包 · Website and upload |
| --- | --- |
| `publish` | 发布 world.reflect(us); 双片版。两份草稿均须通过校验。<br>Deploy the double feature. Both verified drafts are required. |
| `remove-upload` | 只删除两份发布草稿及其分包。网站继续播放，重新发布完整版前要恢复上传包。<br>Delete only the two drafts and their parts. The live film stays available. Restore the upload before publishing it again. |
| `withdraw` | 先部署不含影片的工程页，成功后清理剩余上传包。保留原网址、分镜、潮汐仪和模型。<br>Deploy the project viewer to the same URL, then clear any remaining upload after success. Stills, orrery and models stay online. |

上传包是一个 ZIP 文件，包含 `DeepSeek-ASCII.mp4` 和 `strips/a*.webp`，按每份 12 MiB 切分，从 `movie-000.part` 开始，放入 `tidal-pages-media-v1` 发布草稿。完整 ZIP 的 SHA-256 同时写入草稿说明和 [scripts/pages.py](../scripts/pages.py)。请在本地保留备份。已经下载或缓存的副本无法远程收回。<br>
Keep a local backup of the ZIP containing `DeepSeek-ASCII.mp4` and `strips/a*.webp`. The `tidal-pages-media-v1` draft holds consecutive 12 MiB parts starting with `movie-000.part`. The draft description and [scripts/pages.py](../scripts/pages.py) must include the whole ZIP's SHA-256. Taking the film offline cannot recall copies already downloaded or cached.

合并版另有 `world-reflect-us-pages-v1` 草稿，保存《寻迹成花》两种字幕状态的影片、交互素材、镜海过渡和播放器。它沿用 12 MiB 分包方式，完整 ZIP 的 SHA-256 为 `e5339fc55e2a1b3c8c64d0e141af81567a2dd71d3138da3b5d617e44d719963e`。两个草稿都保持未发布状态，公开可访问的是 Pages 上的网页和播放资源。<br>
A second draft, `world-reflect-us-pages-v1`, contains the captioned and clean editions of *Where Traces Bloom*, the interactive components and the crossing. It uses the same 12 MiB parts. Keep both uploads as drafts. The deployed player and its media are publicly accessible.

恢复已删除的上传包时，先登录 GitHub CLI。只运行缺失的那份备份对应的命令，路径替换为本地文件路径。上传完成后，再选择 `publish`。<br>
Sign in to GitHub CLI. From the repository root, run only the commands corresponding to missing drafts, with the local backup paths. Then select `publish`.

```sh
python scripts/pages.py restore --repo lishuiqiao/world-execute-me --bundle ../TidalLoop-Pages-fda36603.zip
python scripts/pages.py restore --repo lishuiqiao/world-execute-me --reflect-bundle ../world-reflect-us-e5339fc5.zip
```

## 署名 · Credits

- 《寻迹成花》 · *Where Traces Bloom* — Mili, `world.search(you);`. [GPT 龙娘原设 · GPT dragon character](https://genderswapai.com/zh-CN/ai-gijinka/gpt) by ZipZipPipe. 片中及镜海过渡的角色由插画描摹成矢量并以代码驱动。The illustrated characters in the first film and the crossing are vectorized and animated in code.

- 音乐与歌词 · Music and lyrics — Mili, [`world.execute(me);`](https://www.youtube.com/watch?v=ESx_hy1n7HA). 网页完整版含原曲，Git 源码不含原曲、原视频或字幕文件。The web film includes the recording. The Git checkout excludes the original recording, video and subtitle files.
- 鲸鱼娘溟月 · Mingyue — 原设 / original design by 上善无形，女仆版 / maid design by ZipZipPipe. 角色以 SVG 重绘并转成 ASCII，配饰改为银蓝。The character was redrawn in SVG, set in ASCII and given silver-blue accents. 角色衍生画稿 / derivative character art — [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
- 视觉风格参考 · Visual references — [Bilibili](https://www.bilibili.com/video/BV13gn66nEBR/) · [Nyankomintsu](https://github.com/Nyankomintsu/world-execute-me-lyric-mv). 《潮汐回环》正片的画面与模型由代码生成。The graphics and models in the original Tidal Loop film were generated with code.
- [Three.js · MIT](three-LICENSE.txt). 非商业同人项目 · Noncommercial fan project.
