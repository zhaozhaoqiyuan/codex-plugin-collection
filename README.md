# Codex 官方插件合集与恢复工具

保留官方名称、版本、发布者和原始图标。下载这个仓库，可以重新安装其中的 **13 个插件包**，并按 **41 项完整清单**恢复其余官方插件。

这是个人整理的合集仓库，**不是 OpenAI 官方仓库**。第三方插件保持各自的许可和品牌；仓库不包含个人登录凭证。

**[一键下载 ZIP](https://github.com/zhaozhaoqiyuan/codex-plugin-collection/archive/refs/heads/main.zip)** · **[复制给 Codex 的安装提示词](CODEX_INSTALL_PROMPT.md)** · **[插件清单](CATALOG.md)** · **[发行版](https://github.com/zhaozhaoqiyuan/codex-plugin-collection/releases/latest)**

## 下载后安装

需要已安装 Codex CLI 和 Python 3。命令行运行 `codex --version`、`python --version` 可以检查。

1. 点击上面的「一键下载 ZIP」，解压到一个固定目录。
2. Windows 双击 **`Install-Windows.cmd`**。
3. 如果 Codex 尚未登录，安装器先启动官方登录。随后安装打包插件，再尝试从官方目录安装其余云端插件。
4. 安装结束后，向导依次打开需要连接的应用官方页面。用户在浏览器完成登录和授权，再回终端按 Enter 检查；应用可用后才进入下一项。`s` 跳过、`r` 重新打开、`q` 停止。
5. 完成后查看安装和连接 JSON 报告，重启 Codex。

官方云端安装要求 Codex 已登录且插件对当前账号可用。密码、账号选择和权限确认由用户本人完成。只运行基础安装命令时不会自动登录或授权。安装成功表示插件包已安装，不表示远程服务已经授权或通过功能测试。

**连接页与授权页的区别：** 官方接口通常返回 `chatgpt.com/apps/...` 应用连接页。向导会直接弹出这个官方入口；部分应用还需要点击「连接」，才能跳转到第三方 OAuth 授权界面。仓库不伪造或固定第三方 OAuth 链接。Windows 优先用 Edge 新标签页打开，其他系统使用默认浏览器。

单独补做授权：双击 `Authorize-Windows.cmd`，或运行 `python scripts/authorize.py`。向导只读取官方应用元数据和可用状态，不接收密码或处理授权令牌。当前 Codex 没有返回连接入口时会标记为手动处理，不伪报授权成功。该功能依赖当前版本的实验性 app-server 接口；若版本不支持，可升级 Codex 或在官方插件页面连接。

如果没有 Codex CLI，可先运行：

```powershell
npm install -g @openai/codex
```

只安装仓库里现成的 13 个插件包：

```powershell
python scripts/install.py --mode bundled
```

macOS / Linux 在解压目录运行：

```sh
sh install.sh --mode bundled
```

## 给别人的 Codex 一段话即可

将下面这段话和仓库地址发给对方：

> 请实际下载并安装 https://github.com/zhaozhaoqiyuan/codex-plugin-collection ，先读取仓库的 CODEX_INSTALL_PROMPT.md，按其中流程执行。保留官方名称和图标，安装后逐个弹出官方应用连接页面，让我依次完成账号授权。不要覆盖我的整个 Codex 配置。

也可以先添加本仓库作为 Codex 插件市场，再选装插件：

```powershell
codex plugin marketplace add zhaozhaoqiyuan/codex-plugin-collection --ref main
codex plugin add notion@codex-plugin-collection
```

## 本地配置丢失后的恢复

重新下载本仓库，安装 Codex CLI，再运行 `Install-Windows.cmd`。仓库内的 13 个包可以从仓库本身恢复，不需要原电脑上的插件缓存。安装器使用官方 `codex plugin` 命令，不整体复制或覆盖 `config.toml`。

本仓库保存的是插件包和安装清单，不能完整代替 Codex 客户端、官方云服务或账号。其余 20 个云端插件通过官方目录重新获取；8 个桌面/运行时组件依赖官方客户端重新提供。表格、演示文稿等插件的文件虽已备份，完整功能仍依赖官方运行时和相应连接器。

官方安装受账号、地区、客户端版本及服务可用性影响；不承诺 41 项在任何电脑上均能自动安装或离线运行。原本的开关偏好记录在 `catalog.json` 的 `snapshotEnabled` 字段；安装器不会自动恢复所有开关。

## 查看计划与重试

```powershell
# 只看执行计划，不改任何配置
python scripts/install.py --preview

# 按原始技术标识单独安装或重试，可重复指定 --plugin
python scripts/install.py --plugin notion

# 只试一个官方云端插件
python scripts/install.py --plugin figma

# 完整安装，并在最后逐个打开官方应用连接页
python scripts/install.py --authorize

# 只检查授权计划，不打开浏览器
python scripts/authorize.py --preview
```

结果保存在 `~/.codex/plugin-collection-report-日期时间.json`；设置了 `CODEX_HOME` 时保存在该目录。脚本遇到失败会继续处理其他项目，并用非零退出码提醒检查报告。超时的官方安装可以检查登录、网络后重试。

## 仓库内容与校验

- `plugins/`：13 个原始插件包，其中 9 个云端应用插件包、4 个文档运行时插件包。
- `.agents/plugins/marketplace.json`：可直接添加到 Codex 的插件市场。
- `catalog.json` / `CATALOG.md`：41 项快照及官方技术标识。
- `SHA256SUMS.json`：所有 427 个原始插件文件的 SHA-256；安装前自动核对。
- `scripts/install.py`：仅依赖 Python 标准库的安装器。
- `scripts/authorize.py`：从官方接口读取当前用户的连接页面，逐项打开并检查可用状态。
- `CODEX_INSTALL_PROMPT.md`：可直接复制给其他人 Codex 的完整安装提示词。
- `THIRD_PARTY_NOTICES.md`：第三方许可说明。

没有收录 `.env`、登录令牌、个人 `auth.json`、完整 `config.toml`、聊天记录、记忆、浏览器数据或私人 MCP 密钥。快照日期：2026-12-15。

验证记录：在全新的独立 `CODEX_HOME` 中，市场注册成功，13 个打包插件全部经 CLI 安装成功；授权向导的顺序打开、已可用跳过、停止和官方 URL 校验测试通过，并实测获取 Canva / Notion 官方连接入口。未替用户完成第三方授权，也未验证远程业务功能。使用本仓库前应检查安装器与插件内容。

插件市场格式和安装方式参考 [OpenAI 插件打包文档](https://developers.openai.com/plugins/build/plugins)；服务连接规则参考 [OpenAI 插件说明](https://developers.openai.com/codex/plugins)。
