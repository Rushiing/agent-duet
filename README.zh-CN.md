# Agent Duet

[English](README.md) · [MIT 许可证](LICENSE)

在一个对话里让 Codex 和 Antigravity 共同完成任务。当前 Agent 负责整理需求、邀请对方、追问和验证，你不需要在窗口之间复制消息。

> 让 Gemini 给这个改动找一个会出错的输入。你先复现，确定有问题再改。

## 一条命令安装

准备好 macOS 或 Linux、Python 3.9+、Git 和 Node.js。发起方需要能加载 Agent Skills 并执行本地命令。**只需安装并登录要被调用的 CLI**。例如从 Codex 邀请 Gemini，需要 [Antigravity CLI](https://antigravity.google/docs/getting-started/)。双向协作再准备好 [Codex CLI](https://developers.openai.com/codex/cli/)。调用会消耗对方账号的额度。

在终端执行，或让你的 Agent 执行下面这条命令。如果已有自己改过的同名 Skill，请先备份。

```sh
npx -y skills@1.12.2 add Rushiing/agent-duet -g -s agent-duet -a codex antigravity -y
```

在 Claude Code 或 Cursor 中使用时，把最后的 `-a codex antigravity` 换成 `-a claude-code` 或 `-a cursor`。其他支持本地命令的宿主可以使用 [Skills CLI](https://github.com/vercel-labs/skills) 对应的标识。没有 Node.js 时，也可以把 [skills/agent-duet](skills/agent-duet) 整个目录复制到宿主的技能目录。

在可信项目里新开对话即可使用。首次执行本地命令时，宿主可能需要你确认。当前可邀请的对象是 Codex 和 Antigravity。

## 可以这样说

| 目的 | 示例 |
| --- | --- |
| 讨论 | 和 Gemini 分别评估这两个缓存方案，告诉我哪些分歧会影响选型。 |
| 分工 | 让 Codex 起草解析器补丁，你写测试，最后一起验证。 |
| 交接 | 让刚才的协作者接着处理空输入，沿用已确认的格式。 |
| 审查 | 用 agent-duet 请 Gemini 复核这次改动，优先找能复现的回归。 |

发起方负责修改和验证。双方通过任务说明、工作目录和对方的会话编号衔接，已有的桌面聊天记录不会自动同步。

## 排查与维护

按上面的命令全局安装后，在项目根目录执行以下命令。第一条检查路径，后两条会真实调用模型。

```sh
D="$HOME/.agents/skills/agent-duet/scripts/duet.py"
python3 "$D" doctor
echo '比较这两个缓存方案。' | python3 "$D" agy discuss
echo '检查空输入会不会导致解析失败。' | python3 "$D" codex review
```

- 路径显示 `null` 表示未发现对应程序。登录状态需要另行检查。桌面应用找不到命令时，可以在宿主环境中给 `AGENT_DUET_CODEX` 或 `AGENT_DUET_AGY` 设置项目目录外的可信程序绝对路径。
- 默认由对方 CLI 选择模型。可加 `--model ID` 指定，Antigravity 的可用列表用 `agy models` 查看。兼容旧用法的 `neon` 指向 `gemini-4-neon-high`。
- 脚本返回 JSON，含 `peer`、`answer` 和 `continuation`。手动续聊时在模式后加 `--continue-with 上轮编号`，保持目录、协作者名称和指定模型一致。日常使用由发起方管理。
- 更新用 `npx -y skills@1.12.2 update agent-duet -g -y`，卸载用 `npx -y skills@1.12.2 remove agent-duet -g -y`。卸载不会清除会话映射或服务商历史。

## 权限与隐私

协作方可能把项目内容发给另一家模型服务，并继承本地环境变量和 CLI 的工具配置。只在获准共享的项目中使用。若仅可共享部分材料，请准备独立目录和受限环境。Codex 使用只读沙箱，Antigravity 开启 `--sandbox` 并接收只读指令。这些措施无法保证所有工具都被隔离，应用补丁前仍需复核。

脚本按目录和协作者把会话编号保存在 `~/.local/state/agent-duet/`。CLI 和服务商另有自己的历史记录。防递归依赖子进程保留环境标记。macOS 下没有配置 HTTPS 代理环境变量时，agy 可沿用系统设置里的本机回环代理。

## 开发与验证

运行 `python3 -m unittest discover -s tests -v` 即可离线测试，无需账号。运行脚本仅依赖 Python 标准库。macOS 实测版本为 Codex CLI 0.179.0、agy 1.6.1。已验证安装路径和命令行调用，尚未逐个验收桌面端交互或原生 Windows。

灵感来自 [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/main/agent-cast)。
