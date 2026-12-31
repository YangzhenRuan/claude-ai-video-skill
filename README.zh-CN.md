# Claude AI 视频 Skill：拆解爆款短视频，用自己的产品复刻拍法

[English](README.md) | 简体中文

![示意图：同一个小号，九条视频约三千播放，一条两百六十万：值得学的就是这一条](assets/hero.png)

免费开源的 [Claude Code](https://claude.com/claude-code) skill，其他支持 Agent Skill 的 AI 助手也能用。给小店和小品牌做**抖音、小红书、TikTok、Reels、YouTube Shorts 短视频**：从小号里找突然爆掉的拍法，拆出它为什么火，用自己的产品重做，从一条参考视频或一个点子做到带品牌的成片。画面可以只用静态图加代码，也可以用 **即梦 / Seedance**、可灵、Veo、Sora、Runway 等 AI 视频工具。每条做完都会复盘，下一条做得更好；也可以设成每天自动跑。

<img src="assets/example.gif" width="280" align="right" alt="一勺一勺做冰淇淋，字幕说别吃，火柴点着樱桃梗，原来是蜡烛">

**做出来是什么样**：右边这条就是[方法论](METHOD.zh-CN.md)里那个例子，一家虚构的香薰蜡烛店。只用了 11 张静态图和一个脚本，没有用视频模型，没有付费生成，配乐和音效也是代码写的。[带声音看](assets/example.mp4)。

**一行命令安装，然后直接让 Claude 做片子：**
```bash
git clone https://github.com/YangzhenRuan/claude-ai-video-skill.git && ./claude-ai-video-skill/install.sh
```
在 Claude Code 里用 Claude Opus 5.5 和 Claude Opus 5.6 做过片子；这条样片用的是 Opus 5.6 和 Codex 出图。

它不是提示词合集，而是一套**工程方法**：怎么拆一条视频，让每一轮修改都几乎不花钱；在哪里设便宜的关卡；生成要排队时怎么安排顺序；哪些东西要量、不靠眼睛看；还有一张 10 条的检查清单，把审片人会打回来的问题提前拦下。

## 先看方法
**[METHOD.zh-CN.md](METHOD.zh-CN.md)** 用大白话讲清楚整套做法：找小号爆款，用五行拆出它为什么火，用自己的产品重做，换人检查，把反馈写成规则。里面有一个从头到尾的例子，还有可以直接抄走的模板。三种用法：
1. **只用方法**：配任何 AI 聊天工具，不用安装。
2. **用 skill**：给一条参考，出一条片子。
3. **[每天自动跑](daily/README.zh-CN.md)**：每天自己找、做、检查两条，发到你邮箱，再从你的回复里学。

## 核心思路：AI 负责"活"，代码负责"准"
AI 视频擅长必须看起来真实的东西：人、光、撞击、捏压。它不擅长精确：产品会变形，logo 会坏字，数量会变，节奏对不准，而每次修改都要重新付费生成。所以每条视频先拆成两层：
- **AI 层**：越小越好，比如一个固定机位的镜头，或者一张不放产品的空场景底图。
- **代码层**：所有必须精确、或者改稿时可能要动的东西，包括产品长相、名字、字幕、logo、切点、排布、声音、片尾。

代码层的修改 0 积分，几秒钟就好。实际做下来，按这种方式做的视频改了很多轮都没花钱；全靠 AI 生成的视频，为了改一个细节就要重新付费生成整段。

## 里面有什么
| 路径 | 内容 |
|---|---|
| `METHOD.zh-CN.md` | 整套方法，写给人看的 |
| `SKILL.md` | 流程：拆参考片 → 一次问清 → 用静帧定样子 → 按排队情况安排生成顺序 → 成片写成脚本 → 用工具测量 → 检查清单 → 审片页面 → 复盘 |
| `ONBOARDING.md` | 首次使用的问答，生成你自己的私有品牌档案 `brand/`（规则、字体、logo、默认值） |
| `references/hooks.md` | 观众为什么停下来看：有研究依据的钩子类型，以及每条视频都要填的钩子卡（中英） |
| `references/jimeng.md` | 即梦 / Seedance 网页版的实战笔记：免费队列、价格、上传、原图和预览图的区别 |
| `scripts/` | Python / ffmpeg / Swift 工具：缩略图拼图、动作强度对比、按压和节拍帧检测、品牌字体文字、产品名和字幕、片尾、盒盖上的字修复、移动贴纸换真图、撞击变速、macOS Vision 抠图 |
| `brand.example/` | 品牌档案模板 |
| [`daily/`](daily/README.zh-CN.md) | 可选：每天自动跑的循环。找小号爆款的拍法，做两条，检查，发邮件，再把你的回复变成规则 |

## 安装
```bash
git clone https://github.com/YangzhenRuan/claude-ai-video-skill.git
cd claude-ai-video-skill
./install.sh                     # 装到 ~/.claude/skills/ai-video
# 或只装到某个项目：
./install.sh ./my-project/.claude/skills/ai-video
```
装好后对 Claude 说"帮我给我的品牌设置 ai-video skill"，它会按 `ONBOARDING.md` 问你一轮问题，然后写好 `brand/`。

已经有自己的私有品牌包（规则、复盘、logo、字体）？跳过问答，直接接上：
```bash
./install.sh <skill 目录> --profile <品牌包目录>   # brand/ 会链接到你的品牌包
```
之后复盘会直接写进你的品牌包，品牌包可以单独放一个私有仓库管理。以后更新：`git pull && ./install.sh <同一个目录>`。`brand/` 会保留，本地改过的文件会先自动备份。

**环境要求：** ffmpeg、Python 3（Pillow、NumPy）；品牌字体文字要用 Google Chrome 无头模式，或者在 macOS 上用 `swiftc` 编译不需要浏览器的渲染器；抠图工具需要 macOS。即梦笔记默认你在用浏览器自动化工具，比如 Claude in Chrome。

## 常见用法
- "照这条抖音给我们的产品复刻一条：<链接>"
- "做一条 10 秒的产品视频，每按一下铃换一个产品"
- "这条 AI 视频发之前帮我检查一下" / "复盘一下这条视频"

## 这个 skill 坚持的原则
- 先出静帧再出视频；审片人没看过带人物的静帧之前，不花视频积分。
- 切点用工具测出动作接触的那一帧，不靠眼睛估；声音落在同一帧。
- 画面里的字一律不让 AI 生成，后期再加，字要大，放在它说明的东西旁边。
- 品牌名写错或残缺，一律是"必须改"。
- 发布时打开平台的 AI 生成内容标签；AI 画面不能证明真实产品的手感。

## 常见问题
**怎么用 Claude Code 做抖音、小红书、TikTok 视频？** 装好 skill，把参考链接或想法、还有产品照片给 Claude，先确认一张静帧，再出整条片子。

**怎么找值得学的爆款？** 看小号，不看大号。一条片子的播放远高于这个号平时的水平，说明拍法本身有效，不靠粉丝。具体标准在 [METHOD.zh-CN.md](METHOD.zh-CN.md)；YouTube Shorts 和 TikTok 可以让 [`find_formats.py`](daily/find_formats.py) 来算。

**没有 AI 视频工具，能做产品短视频吗？** 能。镜头不动、每一拍只是换东西的片子，用静态图加代码就能做完，改多少次都不花钱。

**能每天自动出片吗？** 能，见[每天自动跑](daily/README.zh-CN.md)：每天自己找、做、检查两条，发到你邮箱。它不会自动发布，最后一眼由人来看。

**复刻爆款算抄袭吗？** 只学结构和逻辑，画面、音乐、人物、牌子和文案都用自己的。

**这样做出来的片子会火吗？** 还不知道。目前能通过严格的审片，播放数据还在积累。欢迎在 issue 里分享你的结果。

## 许可证
MIT，见 [LICENSE](LICENSE)。字体和 logo 请用你自己的，skill 本身不带任何品牌素材。
