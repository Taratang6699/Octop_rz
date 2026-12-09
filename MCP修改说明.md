# MCP 会话复用修改说明

修改日期：2026-12-08。目标：修复 Octop 连续调用 TIS 的 `get_query_context`、`execute_query` 时使用不同 MCP 会话，导致 `CONTEXT_UNAVAILABLE` 的问题。

## 浏览器与桌面客户端的范围

- 浏览器端：已修改连接器配置编辑代码，保留新增的 `session_mode`，并重新构建 `src/octop/dashboard`。
- 共享后端：已修改 Octop 的 MCP 加载、对话绑定、连接器失效和关闭逻辑。
- 桌面客户端：复用同一 Dashboard 和 Python 后端，不需要在 Electron 主进程中复制 MCP 调用逻辑。入口可见 `desktop/src/main/index.ts` 的 `dashboardRoot()` 和 sidecar 启动逻辑。
- **已制作 Windows x64 桌面安装包，并按用户要求先卸载旧 Octop，再安装和启动新版。** 包内同时包含修改后的 Octop、Dashboard、octop-harness。已验证安装后后台健康检查成功、数据库可用、原有 1 个用户和 1 个 Agent 正常加载；没有进行模型自动选工具的 GUI 端到端验收。
- 两台远程服务器的代码、配置、业务数据均未修改，没有执行部署、重启或密码重置。

## 连接器配置

在原 TIS 服务器配置中增加 `"session_mode": "persistent"`：

```json
{
  "mcpServers": {
    "transport": "streamable_http",
    "enabled": true,
    "display_name": "Ontology",
    "visibility": "owner",
    "shared": false,
    "url": "http://10.4.34.1:8080/tjs/mcp",
    "session_mode": "persistent"
  }
}
```

这里沿用原示例中的服务器键名 `mcpServers`；已有连接器可以保留自己的名字。省略该字段或设置为 `stateless`，保持旧行为。没有修改真实账号下保存的连接器配置，本次使用独立测试实例验证。

## 全部源码改动

以下路径均相对于各自仓库。

| 仓库 | 文件 | 修改内容 |
|---|---|---|
| Octop_rz | `src/octop/infra/agents/manager.py` | 按 Agent、对话和调用用户选择会话；加载持久工具；在删除对话、停止/重建 Agent、连接器失效、后台退出时关闭会话 |
| Octop_rz | `src/octop/infra/connectors/custom_mcp.py` | 校验和保留 `session_mode` 配置 |
| Octop_rz | `src/octop/infra/connectors/mcp_tool_cache.py` | 将会话模式纳入配置指纹，避免切换模式仍复用旧工具 |
| Octop_rz | `dashboard/src/api/modules/connectors.ts` | 增加会话模式类型 |
| Octop_rz | `dashboard/src/pages/Agent/Connectors/customMcpUtils.ts` | JSON 与卡片转换时保留会话模式，拒绝无效值 |
| Octop_rz | `dashboard/src/pages/Agent/Connectors/customMcpUtils.test.ts` | 验证 JSON 编辑和保存不会丢失持久会话选项 |
| Octop_rz | `tests/unit/connectors/test_custom_mcp.py` | 验证后端配置归一化、透传和非法值校验 |
| Octop_rz | `tests/unit/agents/test_mcp_tool_cache.py` | 通过真实本地 MCP 子进程验证跨调用保持状态、不同用户/Agent 隔离和连接器失效 |
| Octop_rz | `scripts/verify_tis_mcp_sessions.py` | 仅监听本机的独立后台验证脚本，使用真实 OctopServer 和工具加载代码访问 TIS |
| Octop_rz | `MCP修改说明.md` | 本次修改、验证、使用及回退记录 |
| octop-harness | `src/octop_harness/mcp_sessions.py` | 新增按调用作用域复用 MCP 会话的工具模块，使用专属后台任务管理传输生命周期 |
| octop-harness | `src/octop_harness/mcp_client.py` | 转发工具调用回调等参数，并允许调用方选择请求超时；原默认超时保留 |
| octop-harness | `src/octop_harness/__init__.py` | 导出 `MCPToolSessions` |
| octop-harness | `tests/test_mcp_sessions.py` | 验证对话隔离、关闭、配置失效和断线后不自动重连/重放 |
| octop-harness | `tests/fixtures/stateful_mcp.py` | 增加可模拟连接断开的真实 MCP 测试服务工具 |
| octop-harness | `tests/test_mcp_client.py` | 更新测试工具清单断言 |
| octop-harness | `README.md` | 说明新模块的调用方式和生命周期要求 |
| octop-harness | `CHANGELOG.md` | 记录新增能力 |
| Octop_rz | `vendor/wheels/octop_harness-1.0.14+tis.1-py3-none-any.whl` | 配套库的可分发修复 wheel，不再要求目标机器存在兄弟源码目录 |
| Octop_rz | `vendor/octop-harness/persistent-sessions.patch`、`provenance.json`、`README.md`、`LICENSE` | 可审查的配套库完整补丁、上游基线、wheel SHA-256、使用方式和许可证 |
| Octop_rz | `vendor/wheels/.gitignore`、`.gitignore` | 仅允许提交本次配套修复 wheel |
| Octop_rz | `pyproject.toml`、`uv.lock` | 锁定配套 fork 版本，并以仓库内相对 wheel 路径提供 uv source；其他依赖版本未升级 |
| Octop_rz | `deploy/docker/Dockerfile` | 在 uv 安装依赖前复制项目内配套 wheel，确保服务器镜像可解析本地依赖路径 |
| Octop_rz | `fnos/docker/Dockerfile` | 源码构建镜像同样带入并安装配套 wheel，避免 fork 版本被错误地从 PyPI 解析 |
| Octop_rz | `desktop/src/bun.lock` | 使用 bun 安装桌面构建依赖时生成的锁文件 |

通用 MCP 逻辑按仓库约束放在 `C:\Users\yidit\Workspace\octop-harness`，没有复制进 Octop 应用层。为支持独立提交和打包，新增配套 fork wheel 并更新锁文件；开发虚拟环境已通过包管理器安装该 wheel，未直接手改 site-packages。没有修改 Electron 主进程源码或数据库结构。

## 行为与限制

工具定义可以缓存；业务会话按 `(agent_id, thread_id, invoking_user)` 隔离，连接器 owner、服务器名、配置指纹构成独立命名空间。不同对话不会复用同一个有状态会话。

传输打开和关闭由同一个后台任务执行。关闭对话会使已进入该作用域的旧请求失效，旧请求不能重新打开连接。调用失败不会自动重放；传输断开后显式失败，需要新建对话或重载连接器，再重新获取业务上下文。当前没有空闲超时回收，已创建会话在上述生命周期事件发生时释放。

上游 octop-harness 1.0.14 不含新增导出；最初测试通过 `PYTHONPATH` 加载配套源码，最终版本已改为项目内 wheel `1.0.14+tis.1`。独立检出后使用 `uv sync --frozen`，无需兄弟源码目录。使用 pip 安装构建出的 Octop wheel 时，需先安装项目提供的配套 harness wheel，避免尝试从 PyPI 获取未发布的 fork 版本。

## 真实 TIS 验证

本地 `127.0.0.1:8099` 的独立诊断后台启动真实 `OctopServer`，使用应用内的配置归一化、工具加载、共享工具包装和对话绑定逻辑。没有使用现有本地账号数据，也没有调用模型；未覆盖模型自动选择工具或桌面 GUI 操作。

域：`hengjiuying_ai`。问题：恒玖迎商城本月 GMV 是多少。按本体默认平台净 GMV 口径，执行只读 SQL：

```sql
SELECT SUM(gmv_yuan) AS platform_gmv_yuan
FROM v_platform_order_day
WHERE dt >= '2026-12-01' AND dt < '2026-12-09'
```

| 场景 | 结果 | reqId |
|---|---|---|
| 原 stateless 模式 | `CONTEXT_UNAVAILABLE`，`executed=false` | `20261208162551-a078379a7fc7406e96c5b847bdf4be91` |
| persistent 模式，同一对话分两次调用 | 成功，`executed=true`，返回 **4,853,962.12 元** | `20261208162558-0c43cac2ca764a439e117804a1fbcf70` |
| 另一对话提交上述 contextId | 正确拒绝，`CONTEXT_UNAVAILABLE`，`executed=false` | `20261208162602-9dd344ccc9664335bb4cb71bad671c88` |

完整业务结果：`C:\Users\yidit\Workspace\mcp-session-fix-20261208\tis-verification.json`。

## 测试状态

- Octop Agent 生命周期、工具缓存、连接器相关测试：654 通过、2 跳过。
- 最终 MCP 库及连接器组合回归：95 项全部通过，含 5 项会话生命周期用例。
- 前端配置编辑测试：9 通过。
- Octop 全量严格类型检查：755 个源码文件通过。
- octop-harness 全量严格类型检查：213 个源码文件通过。
- 两个仓库 Python lint 及格式检查通过；修改的前端文件 lint、格式、类型检查通过；前端生产构建通过。
- octop-harness 全量非 live 测试：2262 通过、36 跳过、49 失败；使用修改前源码重跑这 49 个用例，49 个全部再次失败，失败列表一致，没有新增失败。涉及 Windows 路径、资源文件换行及环境变量等既有问题。
- Octop 应用全量非 live 测试：6453 通过、251 跳过、36 失败。使用修改前的两套源码重跑这 36 个用例，36 个全部再次失败，失败列表一致，没有新增失败；涉及数据库迁移、Shell 和打包脚本等既有问题。
- **结论：本次 MCP 专项测试及真实 TIS 验证通过。** 原/新失败列表及比较结果见记录目录的 `baseline-comparison.json`，全量测试的既有失败按用户要求不纳入本次修复范围。
- 配套 wheel 独立安装后、不使用兄弟源码路径：Octop MCP 配置和工具缓存测试 33 项通过。
- Windows 桌面壳类型检查和生产构建通过。桌面壳源码没有本次改动；其原有测试的其他平台/环境问题未在本次任务中修复。
- 源码提交钩子保留并成功运行：全量 Python lint、格式、类型检查通过；相关测试 186 通过、1 跳过；前端生产构建通过。核心提交：`3bc0cfb1`，分支：`fix/mcp-persistent-sessions`。

## Windows 安装包与本地重装

安装文件保留在项目内：

`desktop/src/release/Octop-desktop-windows-amd64-1.0.3b9.exe`

大小：353,444,731 字节。SHA-256：

```text
f708eae04aa6329d1d4e95193cc5f36cb1b1ecbf0121bd97a6439118a198a28f
```

同目录有 `.exe.sha256` 校验文件，安装程序包含全部便携依赖，可直接发给同事，无需另外安装 Python 或复制兄弟源码。大型安装文件留在本地，不加入 Git 源码提交。

本地操作：先备份 `.octop` 的数据库、配置及安全材料到记录目录的 `before-desktop-reinstall`，旧版卸载返回 0，新版安装返回 0；保留原 `.octop` 数据。新安装路径：

`C:\Users\yidit\AppData\Local\Programs\octop-desktop\融智.exe`

新客户端已启动；其本地后台 `/api/health` 返回 `ok=true`、`db=true`、`users_loaded=1`、`agents_running=1`。

使用安装包内的 CPython 3.12 和依赖再次执行真实 TIS 验证成功：同会话查询返回 4,853,962.12 元，跨对话被正确拒绝。成功请求：`20261208171515-05d7e322b50b454aad1fd60dbcebe010`。首次包内请求曾在用户开启代理时遇到 502；关闭代理并对内网直连后通过。访问内网 TIS 时需使用能直达 `10.4.34.1` 的网络路径。

本次修复为可选模式，真实连接器仍需在后台 JSON 中加入 `"session_mode": "persistent"`，配置示例见上文。没有擅自替换用户已保存的连接器文档。

## 10.4.34.3 服务器部署记录

该服务器已从 `octop-rz:fafeb8b` 切换到 `octop-rz:c6d04f2-mcp`，源码基线为 GitHub main 合并提交 `c6d04f2857aa86bd4a89589039ec4494c8d62ca8`，PR #1。数据挂载仍为 `/opt/octop-deployment/data:/data/.octop`，应用由 `/opt/octop-deployment/compose.yaml` 管理。

仓库 `deploy/docker/Dockerfile` 已补齐依赖安装前的 `COPY vendor/wheels/ ./vendor/wheels/`；`fnos/docker/Dockerfile` 同样复制并安装配套 wheel，确保后续源码构建可复现。

此次服务器实际部署没有重建整套基础依赖，而是使用独立构建文件 `/opt/octop-deployment/mcp-context-c6d04f2/Dockerfile`，基于服务器原镜像添加修复层。其构建上下文包含合并后的源码、服务器重新构建的 Dashboard 及配套 harness wheel；使用 `uv pip install --no-deps --reinstall` 安装本次应用和库，保留原有其他依赖。Python 下载源配置为阿里云，前端通过 Bun 和 npmmirror 获取依赖；镜像标签标记合并提交。原部署目录 Dockerfile 留存且未覆盖，后续全量源码重建应使用仓库新版 Dockerfile。

部署前已备份数据、配置、安全材料和 Compose，位置：`/opt/octop-deployment/backups/mcp-20261208-180235`。数据库完整性检查为 `ok`，正式容器停止后又生成 `octop-pre-switch.db` 快照；旧镜像保留。

切换前临时候选容器不挂载真实数据，真实 TIS 对照验证通过：原模式失败、persistent 模式成功返回 4,853,962.12 元、跨对话复用被拒绝。成功 reqId：`20261208181314-4e61b544d8c0435ea5ddf690cda0547d`，结果保存为备份目录下的 `candidate-tis-verification.json`。

随后通过应用加密存储逻辑，仅将用户 1 的 TIS 连接器 `mcpServers` 增加 `session_mode=persistent`，其余解密配置经精确比对保持一致，并写入审计记录。Compose 镜像标签更新并重建 Octop 容器；正式 `/api/health` 返回 `ok=true`、`db=true`、`users_loaded=2`、`agents_running=3`，Docker 状态为 healthy。部署记录位于备份目录的 `deployment-result.json`。未执行模型驱动的真实对话端到端查询。

## 重新验证

在 Octop_rz 目录的 PowerShell 中：

```powershell
$env:PYTHONPATH = "$((Resolve-Path ../octop-harness/src).Path);$((Resolve-Path src).Path)"
uv run --no-sync python scripts/verify_tis_mcp_sessions.py --home ../mcp-session-fix-20261208/local-backend --port 8099
```

另开终端：

```powershell
Invoke-RestMethod http://127.0.0.1:8099/verify -Method Post -TimeoutSec 120
```

## 记录与备份

记录目录：`C:\Users\yidit\Workspace\mcp-session-fix-20261208`。含原文件、两个仓库补丁、原/新校验值、原前端构建、验证结果和测试日志。

本次相关测试、真实 TIS 验证和提交钩子通过后，按用户要求移除了本地回滚和变更快照辅助脚本；保留补丁、原文件、校验值、测试日志和本地重装前的账号数据备份。没有远程代码修改，因此无需对两台服务器执行回滚。
