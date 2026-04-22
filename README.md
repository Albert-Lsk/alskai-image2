# image2 — OpenAI gpt-image-2 生图 Skill

> 让 Claude Code 用一句 `/image2` 帮你调 OpenAI 最新的 gpt-image-2 模型生图,结果直接保存到本地。

这是 ALSKai 工具链里的一个轻量 skill,设计原则是**一条命令、无状态、本地落盘**。你不需要打开网页、不需要切 ChatGPT,直接在敲代码的终端里就能产出可用素材。

---

## 安装

### 方式 A: 一行命令(推荐,最快)

想全局使用(任何项目都能调用):

```bash
git clone https://github.com/Albert-Lsk/alskai-image2.git ~/.claude/skills/image2
```

想只在某个项目里用:

```bash
cd /path/to/your/project
git clone https://github.com/Albert-Lsk/alskai-image2.git .claude/skills/image2
```

完成后,Claude Code 下次启动会自动识别这个 skill。

### 方式 B: 下载 ZIP(无需 git)

1. 打开[仓库页面](https://github.com/Albert-Lsk/alskai-image2)
2. 点 **Code → Download ZIP**
3. 解压,把整个文件夹重命名为 `image2`
4. 放到 `~/.claude/skills/` (全局)或项目根目录的 `.claude/skills/` (项目级)

### 方式 C: 用 curl 单行安装(适合脚本化场景)

```bash
mkdir -p ~/.claude/skills && \
curl -sL https://github.com/Albert-Lsk/alskai-image2/archive/refs/heads/main.tar.gz | \
tar -xz -C ~/.claude/skills && \
mv ~/.claude/skills/alskai-image2-main ~/.claude/skills/image2
```

### 验证安装

在 Claude Code 会话里输入:

```
/image2
```

如果看到 Claude 回复"你想生成什么内容的图片?",说明 skill 已正确加载。如果没反应,检查:

- 文件是否在 `~/.claude/skills/image2/SKILL.md` (注意是 `image2` 不是 `alskai-image2`)
- 重启 Claude Code

---

## 快速开始

### 1. 安装依赖

```bash
pip install -r ~/.claude/skills/image2/scripts/requirements.txt
```

需要 Python 3.9+ 和 `openai>=1.50`。

### 2. 配置 OpenAI API Key(二选一)

**方式 A: 环境变量(推荐)**

这是最标准的做法,所有调用 OpenAI 的工具都能共享同一个 key。在你的 shell 配置文件(`~/.zshrc` / `~/.bashrc`)里追加:

```bash
export OPENAI_API_KEY="sk-..."
```

然后 `source ~/.zshrc` 或重开终端。

**方式 B: skill 目录下的 `.env` 文件**

如果你不想把 key 写进全局环境(比如你同时维护多个账号、或者这台机器是共享的),可以在 skill 目录内单独配置:

```bash
cp ~/.claude/skills/image2/.env.example ~/.claude/skills/image2/.env
# 用你的编辑器打开 .env,填入真实的 sk-... key
```

脚本会优先读环境变量,找不到时才读 `.env`。`.env` 已经加到 `.gitignore`,不会被误提交。

### 3. (国内用户)配置代理

如果你在中国大陆,直连 `api.openai.com` 会失败。脚本会自动识别以下环境变量:

```bash
export HTTPS_PROXY="http://127.0.0.1:7890"   # Clash/Mihomo 默认端口
export HTTP_PROXY="http://127.0.0.1:7890"
```

也可以在 `.env` 里设置 `OPENAI_BASE_URL` 指向你自己的反代域名(比如 Cloudflare Worker)。

### 4. 使用

在 Claude Code 会话里,有两种调用方式:

**显式命令**:

```
/image2 一只戴墨镜的橘猫,坐在复古黑胶唱机前,Dutch Orange #E8720C 主色调
```

**自然语言**(skill 描述里已声明以 `image2` 开头即触发):

```
image2 cyberpunk skyline at dusk, volumetric fog --size 1536x1024 --n 2
```

生成完毕后,图片保存在当前工作目录的 `./image2_outputs/` 下,文件名格式 `image2_20260422_153045_01.png`,Claude 会把路径贴给你、同时用 Markdown 图片语法在对话里展示。

---

## 可选参数

在 prompt 尾部追加 flag(Claude 会自动识别并从 prompt 中剥离):

| Flag | 说明 | 默认值 |
|---|---|---|
| `--size` | 图像尺寸 | `1024x1024`(另支持 `1536x1024` / `1024x1536`) |
| `--n` | 一次生成几张 | `1`(最大 4) |
| `--quality` | 质量档位 | `high`(可选 `low` / `medium` / `high`) |
| `--output-dir` | 自定义输出目录 | `./image2_outputs` |

**示例**:

```
/image2 黑胶唱片封面设计,构成主义风格,Dutch Orange 主色 --size 1024x1536 --n 3 --quality high
```

---

## 故障排查

**报错 `OPENAI_API_KEY not found`**
检查 `echo $OPENAI_API_KEY` 是否有输出。如果用的是 `.env` 方式,确认文件在 `~/.claude/skills/image2/.env` (不是项目根目录)。

**报错 `Connection error` 或超时**
多半是代理问题。先用 `curl -I https://api.openai.com/v1/models -H "Authorization: Bearer $OPENAI_API_KEY"` 验证能不能直连 OpenAI。通不过就检查 `HTTPS_PROXY` 设置。

**报错 `content_policy_violation`**
OpenAI 的审核把 prompt 拦下来了。换一种表述,避开涉及真人、敏感符号、品牌商标的描述。

**生成结果不符合预期**
gpt-image-2 对英文 prompt 的响应质量明显好于中文,尤其是涉及文字渲染(海报、UI)时。中文描述可以保留语义层,细节(如"构成主义"、"35mm 胶片颗粒感")用英文补充。

---

## 成本参考

按 OpenAI 当前定价,一张 1024×1024 高质量图约 $0.08–0.12(随 prompt 复杂度浮动)。批量生成前建议先用 `--n 1` 试一张。

---

## 版本

- **v1.0.0** (2026-04-22) — 初版,支持 gpt-image-2 文生图、尺寸与批量控制

## 作者

ALSKai · 一起用 AI 做有趣的事 · [alskai.com](https://alskai.com)
