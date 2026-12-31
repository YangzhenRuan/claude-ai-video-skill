# 每日循环：从小号的爆款里找拍法，用自己的产品重做，再从每次反馈里变好

[English](README.md) | 简体中文

这个仓库的 skill 负责把一条片子做好。这个文件夹负责让它每天自己跑，不用人盯：找最近在中小号上突然爆掉的拍法，用同样的逻辑、自己的画面做两条，让第二个 Claude 检查，发到你邮箱，再把你的回复变成第二天的规则。

```
你回复昨天那封邮件
      │
      ▼
1 复盘 ──► 2 找爆款 ──► 3 拆解并制作 ──► 4 换人复查   ──► 5 发邮件 ──► 你回复，或者不回
rules.md   小号的爆款    两种新拍法       通过 / 不通过      两条片子         │
      ▲                                   可返修一次                         │
      └──────────────────────────────────────────────────────────────────────┘
```

## 方法
一步一步的讲解、例子和模板都在 [METHOD.zh-CN.md](../METHOD.zh-CN.md)。自动循环另外做了这些：
- **倍数由脚本来算。** `find_formats.py` 把每条新片和这个号其他片子的中位数比，列出高出 5 倍以上、播放超过 2 万的；制作时再从 30 万以上的里面挑。通过话题找到的号，粉丝少于 5 万；关注名单里的，少于 30 万。
- **不下载参考视频。** `look.py` 把平台自带的预览小图拼成一张。
- **三次独立的 Claude 运行**：一次把你的回复变成规则，一次制作，一次检查，检查的没参与制作。不通过的返修一次，还不行就扣下，邮件里写明原因。
- **规则是一个文件，不靠记性。** 每次开工前都读 `rules.md`，最多 25 条，旁边附你的原话；每次修改前的版本留在 `history/`。

## 它不会做的事
不发布，不花钱，不给别人发邮件，不提交或推送代码，不部署，也不改自己的定时。就算你在回复里写「以后你直接发」，它也不会照做，只会在下一封邮件里请你当面确认。它只认自己发出的那几封邮件下面的回复，而且要来自你的地址，并通过邮件服务商的发件人验证。

## 平台
| | 自己发现新号 | 盯固定名单 |
|---|---|---|
| YouTube Shorts | 能，通过话题标签 | 能 |
| TikTok | 能，通过 YouTube 上的同名账号 | 能 |
| Instagram、Facebook | 不能，不登录看不到有用的数据 | 不能 |
| 抖音、小红书 | 不能 | 不能 |

它不会去搜的平台，你可以自己把链接或录屏发给 Claude，后面的拆解和制作是一样的。

用个人账号登录去批量抓 Instagram 或 Facebook，账号可能被限制，所以这里不这么做。近期爆过两次以上的号会自动加进关注名单（`learned.json`），最后一次爆款过去 45 天就自动移出。

## 文件
| | |
|---|---|
| `run.sh` | 一整天的流程；另有 `--smoke`、`--status`、`--retro`、`--check`、`--feedback "……"`、`--send 日期` |
| `find_formats.py`、`config.example.json` | 找爆款：话题标签、关注名单、主题词 |
| `look.py` | 把 YouTube 或 TikTok 链接的预览小图拼成一张 |
| `ONBOARDING.md` | 让 Claude 带着你把它装好 |
| `prompt.md`、`check.md`、`retro.md` | 给制作、检查、复盘三个环节的说明 |
| `feedback.py` | 读你对每日邮件的回复 |
| `rules.example.md`、`settings.example.sh` | 私有文件的模板 |

## 安装（macOS）
最省事：在 Claude Code 里打开这个仓库，说「按 daily/ONBOARDING.md 帮我设置每天自动出片」。自己动手的话：

需要：一台到点时开着并已登录的 Mac，一个每天够跑几个小时的 Claude 套餐（完整一次最长约 6 小时，失败重试会更久），装好 skill 并填好 `brand/`，登录 Claude Code，Python 3（Pillow、NumPy），ffmpeg，读 TikTok 名单用的 [yt-dlp](https://github.com/yt-dlp/yt-dlp)，一个 Claude 能在命令行调用的图片工具（比如 Codex CLI，出图包含在 ChatGPT 套餐里），一个命令行邮件工具。脚本默认用 [`gog`](https://github.com/steipete/gogcli) 收发 Gmail，按它自己的说明登录一次就行；换别的，改 `run.sh` 里的 `mail_` 和 `feedback.py` 里那一处调用。

```bash
cd daily
cp settings.example.sh settings.sh      # 路径、邮箱、审片人、文字
cp config.example.json config.json      # 你的话题标签和主题词
cp rules.example.md rules.md && touch log.md
./run.sh --smoke                        # 检查工具、登录和路径，不出片，不发邮件
```
然后把路径填进 `com.example.video-daily.plist`，复制到 `~/Library/LaunchAgents/`，用 `launchctl bootstrap gui/$(id -u) <文件>` 加载。它每天启动两次（把 `settings.sh` 里的 `LAST_SLOT` 设成第二次的钟点，从那个钟点起才会发「今天没出片」的邮件）：片子已经发出时，第二次什么都不做；第一次失败时，第二次补上。

第一次跑之前先读一遍 `prompt.md`，改成你自己的。运行时没有人回答问题，`Bash` 是放行的，邮件、浏览器、推送、部署、定时按关键词禁止。这只是护栏，不是沙盒，请在你能接受这一点的电脑和账号上用。

## 还没做的
现在它跟着审片人的反馈学，还没有跟着播放数据学。片子发布以后，3 秒留存、完播、分享这些数字应该写回 `formats.md`，到那时以数字为准，个人喜好往后放。
