# 融智 UI 定制与升级恢复说明

记录日期：2026-12-09。项目：`Octop_rz`。本文记录本次对话中的前端入口隐藏及工作台默认地址修改，供合并上游更新后恢复定制使用。定位以文件名、组件名及搜索关键词为准，不依赖固定行号。

品牌 Logo、标题等既有定制另见根目录《融智品牌修改说明.md》。Harness 提示词中 `Octop` → `融智` 的修改不属于 UI，另见 `vendor/octop-harness/README.md` 和 `rongzhi-prompts.patch`。

## 1. 修改范围和最终效果

本轮修改归本仓库 `dashboard/` 所有，仅修改前端展示和默认地址，没有修改后端功能、数据库、权限或 API。隐藏入口不等于禁用服务：例如 `/bridge` 页面、云服务器服务和更新 API 仍保留。

| 页面位置 | 最终效果 | 源码文件（相对项目根目录） |
| --- | --- | --- |
| 对话导航 | 仅显示“专家”“团队”；隐藏“云端”Tab 及其“添加云端”“添加云端协同”和空状态说明 | `dashboard/src/pages/Chat/utils/chatNavScope.ts` |
| 专家 → 我的专家 | 隐藏筛选栏中的“云端”；隐藏工具栏和空状态中的“添加云端专家”按钮 | `dashboard/src/pages/Experts/index.tsx` |
| 专家 → 我的团队 | 隐藏筛选栏中的“云端” | `dashboard/src/pages/Experts/index.tsx` |
| 左侧菜单中的云端协同 | 移除“云端协同”菜单入口，包括用户自定义分组、折叠菜单使用的菜单数据源 | `dashboard/src/layouts/sidebarNav.tsx` |
| 环境 → 工作台 → 浏览器 | 默认地址为 `https://www.baidu.com` | `dashboard/src/pages/Control/RemoteBrowser/index.tsx` |
| 环境 → 工作台 | 隐藏“云服务器”Tab 及对应面板，仅保留“浏览器”“终端” | `dashboard/src/pages/Control/Workbench/index.tsx` |
| 管理 → 应用设置 | 隐藏“应用更新”Tab 及对应页面内容 | `dashboard/src/pages/Settings/AdvancedSettings/index.tsx` |
| 左下角用户/管理员弹出菜单 | 隐藏“帮助与反馈”“项目地址”“检查更新” | `dashboard/src/components/AvatarDropdown.tsx` |

菜单分组名称可能因上游版本、翻译或自定义分组而变化。当前源码曾把 `bridge` 放在 `settingsItems` 中，恢复时应按 `key: "bridge"` 定位，而不是只找名为“控制”的分组。

## 2. 对话页：隐藏云端导航

文件：`dashboard/src/pages/Chat/utils/chatNavScope.ts`。

将可显示的导航列表保持为：

```ts
export const CHAT_NAV_SCOPES: readonly ChatNavScope[] = ["experts", "teams"];
```

经典对话导航 `SessionList` 与极简对话导航 `MinimalAgentSessionNav` 均通过 `ChatNavScopeTabs` 使用这个列表。初始标签由 `initialChatNavScope()` 决定，只会是专家或团队，因此不提供云端切换后，相应创建按钮和空状态不会显示。

本次保留了 `ChatNavScope` 的 `"cloud"` 类型、远端数据匹配逻辑和 `ChatNavScopeTabs.tsx` 中原有云端文案/分支；只是取消可到达的 UI 入口。不要为隐藏标签而批量删除 `cloud` 字符串或国际化键。

注意：已有的云端专家仍可出现在“专家”列表，云端团队仍可出现在“团队”列表。本次没有过滤掉这些资源。

相关测试：`dashboard/src/pages/Chat/components/SessionList.navScope.test.tsx`。原来点击云端标签、打开云端抽屉的预期已调整为：

- 经典和极简导航均没有“云端”标签。
- 专家/团队切换正常。
- 空团队仍能创建团队，云端空状态及添加入口不显示。

## 3. 专家页：隐藏云端筛选和添加按钮

文件：`dashboard/src/pages/Experts/index.tsx`。

在 `myExpertsContent` 中单独渲染筛选器，省略 `includeCloud`。“我的团队”继续使用带 `includeCloud` 的 `locationFilterControl`。如果当前选中“云端”，进入“我的专家”时用“全部”显示和筛选。

```tsx
<ResourceAudienceFilter
  value={expertLocationFilter}
  onChange={(value) => setLocationFilter(value as ExpertLocationFilter)}
/>
```

共享组件 `dashboard/src/components/ResourceAudienceFilter/index.tsx` 的 `includeCloud` 默认值为 `false`，本次没有修改该组件。保留“全部”“本地”“共享”以及现有资源筛选逻辑；“全部”仍可能包含已有云端资源。

还需移除同一页面的两处“添加云端专家”：

1. 空专家列表 `StreamSetupGuide` 的 `extraAction`。
2. 已有专家时工具栏中包裹 `Tooltip` 的添加按钮。

对应定位词：`experts.addCloudExpert`、`experts.addCloudExpertHint`、`canAddCloudExpert`、`openCloudCollab`、`/bridge?create=1`。移除这些专用变量、回调及孤立导入 `Cloudy`、`useCurrentUser`、`navAllowed`、`useNavigate`，并清理相关 `useMemo` 依赖项。`Tooltip` 等仍有其他用途的导入应保留。

## 4. 侧边栏：隐藏云端协同菜单

文件：`dashboard/src/layouts/sidebarNav.tsx`，函数：`buildNavSections()`。

移除向菜单加入以下条目的整个条件分支：

```tsx
if (navAllowed(user, "bridge")) {
  settingsItems.push({
    key: "bridge",
    path: "/bridge",
    icon: <Cloudy size={iconSize} strokeWidth={iconStroke} />,
    labelKey: "nav.bridge",
  });
}
```

同时移除不再使用的 `Cloudy` 导入。共享菜单数据源中没有该条目后，侧边栏展开、折叠和自定义分组均不会生成这个入口；旧自定义分组记录不能凭空生成已移除的菜单条目。

本次保留 `SIDEBAR_NAV_KEYS`、`SIDEBAR_GROUPED_NAV_KEYS` 中的 `bridge`，维持与既有偏好/路由标识兼容；没有删除 `/bridge` 路由或修改权限。

相关测试：`dashboard/src/layouts/sidebarNav.test.ts`。管理员导航覆盖测试应比较可见键集合：

```ts
new Set(SIDEBAR_NAV_KEYS.filter((key) => key !== "bridge"))
```

## 5. 工作台：默认地址和云服务器标签

### 5.1 浏览器默认地址

文件：`dashboard/src/pages/Control/RemoteBrowser/index.tsx`。

```ts
const DEFAULT_START_URL = "https://www.baidu.com";
```

该常量用于地址栏初始值及启动浏览器流时的默认地址。工作台通过 `RemoteBrowserPage` 显示浏览器，所以应修改这里。

另一个组件 `dashboard/src/components/BrowserWorkspace/index.tsx` 的默认地址也设置为 `https://www.baidu.com`。仅改动浏览器默认入口，保留服务商 API、登录入口和其他真实服务地址。

现有已打开的远端浏览器会话可能继续显示原页面；默认地址修改不代表强制导航所有现有会话。

### 5.2 隐藏云服务器

文件：`dashboard/src/pages/Control/Workbench/index.tsx`。

需同时处理以下位置：

1. `WorkbenchTab` 仅保留 `"terminal" | "browser"`。
2. `WORKBENCH_TABS` 仅保留 `"browser"`、`"terminal"`。
3. `defaultTab` 从 `WORKBENCH_TABS` 中查找有权限的标签，回退到 `"browser"`，不能再从包含 `cloud` 的独立数组中选取。
4. 移除 `TAB_ICONS.cloud` 和 `Server` 导入。
5. 移除 `CloudHostsPage` 导入及 `isMounted("cloud")` 对应面板 JSX。

`usePathTabs()` 只识别 `WORKBENCH_TABS` 内的标签，所以旧的 `octop:workbench:tab = cloud` 或 `/workbench/cloud` 会回退到可用标签。共享 Hook、云服务器页面源码、后端服务和权限仍保留。

## 6. 应用设置：隐藏应用更新标签和内容

文件：`dashboard/src/pages/Settings/AdvancedSettings/index.tsx`。

恢复时同时移除四个位置：

1. `TabKey` 中的 `"updates"`。
2. `TABS` 中 `{ key: "updates", labelKey: "nav.checkUpdates" }`。
3. `parseTab()` 中 `raw === "updates"` 的判断。
4. `renderTab()` 中 `case "updates": return <UpdateConfig />`，并移除 `UpdateConfig` 导入。

旧入口 `/admin/updates`、`/updates` 仍会重定向到 `/admin/advanced?tab=updates`，但该值已不属于当前标签，页面最终显示默认/首个有权限的设置内容，不会挂载 `UpdateConfig`。不必为这项 UI 定制删除后端更新代码或路由。

当前服务器更新源由 `src/octop/infra/setup/self_update.py` 定义，为 PyPI 的 `octop` 包（`https://pypi.org/pypi/octop/json`），上游项目为 `https://github.com/TencentCloud/Octop`。本次只隐藏更新页面，没有停止后台版本检查或删除 API；桌面端独立更新机制也没有改动。

## 7. 用户菜单：隐藏帮助、项目和检查更新

文件：`dashboard/src/components/AvatarDropdown.tsx`，定位：`menuContent`。

删除以下渲染块：

| 文案键 | 原功能 |
| --- | --- |
| `account.helpFeedback` | 外链 `https://octop.cloud` |
| `account.projectUrl` | 外链 `https://github.com/TencentCloud/Octop` |
| `account.checkUpdates` | 在 `userCan(user, "update")` 条件下跳转 `/admin/advanced?tab=updates` |

清理不再使用的 `CircleHelp`、`Github`、`RefreshCw`、`userCan` 导入及 `GITHUB_URL`、`HELP_FEEDBACK_URL` 常量。`navigate` 仍用于退出登录，不能删除。

这些入口对普通用户和管理员均不显示；外观、欢迎引导、自定义导航、个人设置、账号安全及退出登录保留。

本次没有修改侧栏的 `AppVersionBadge`、其他版本徽标或后台更新检测；这里的范围是用户弹出菜单里的三个入口。

## 8. 升级后恢复流程

1. 备份本文及以上源码差异，再合并上游。建议把定制文件纳入自己的 Git 提交；本次未自动提交或推送。
2. 按第 2～7 节重新定位组件和入口。上游移动文件时，可用下方关键词检索，不要依赖旧行号。
3. 重新应用隐藏规则和默认地址，清理由删除 JSX 产生的孤立导入、回调及 Hook 依赖。
4. 同步相关测试预期，然后执行验证与构建。
5. 部署新构建产物；刷新浏览器，必要时更新 Service Worker 缓存。源码变更本身不会自动更新已经部署的旧静态文件。

在项目根目录搜索（PowerShell）：

```powershell
rg -n 'CHAT_NAV_SCOPES|includeCloud|addCloudExpert' dashboard/src
rg -n 'nav.bridge|key: "bridge"' dashboard/src/layouts
rg -n 'DEFAULT_START_URL|WORKBENCH_TABS|CloudHostsPage' dashboard/src/pages/Control
rg -n 'nav.checkUpdates|UpdateConfig|account.helpFeedback|account.projectUrl|account.checkUpdates' dashboard/src
```

搜索结果中存在保留的类型、文案、测试或独立组件，并不代表入口仍显示。应沿渲染路径确认。

## 9. 验证命令与本次结果

在 `dashboard/` 下执行：

```powershell
npx vitest run src/pages/Chat/components/SessionList.navScope.test.tsx src/pages/Chat/components/ChatNavCreateButton.test.tsx src/pages/Chat/utils/chatNavScope.test.ts src/layouts/sidebarNav.test.ts src/layouts/sidebarNavLayout.test.ts src/layouts/SidebarCollapsedIconNav.test.tsx src/components/AvatarDropdown.displayName.test.tsx
npx eslint src/pages/Experts/index.tsx src/layouts/sidebarNav.tsx src/layouts/sidebarNav.test.ts src/pages/Control/RemoteBrowser/index.tsx src/pages/Control/Workbench/index.tsx src/pages/Settings/AdvancedSettings/index.tsx src/components/AvatarDropdown.tsx
npx prettier --check src/pages/Chat/utils/chatNavScope.ts src/pages/Chat/components/SessionList.navScope.test.tsx src/pages/Experts/index.tsx src/layouts/sidebarNav.tsx src/layouts/sidebarNav.test.ts src/pages/Control/RemoteBrowser/index.tsx src/pages/Control/Workbench/index.tsx src/pages/Settings/AdvancedSettings/index.tsx src/components/AvatarDropdown.tsx
npm run build
```

构建命令包含 `tsc -b` 和 `vite build`，输出到 `src/octop/dashboard/`。该目录是构建产物，应通过构建生成，不能手工修改。

在项目根目录执行仓库完整检查：

```powershell
make all
git diff --check
```

本次分批验证结果：对话导航相关 10 项测试通过，侧边栏相关 17 项测试通过，用户菜单相关 3 项测试通过，共 30 项；对应文件格式检查、ESLint 及前端类型检查/构建通过。`RemoteBrowser/index.tsx` 有 4 条原有 Hook 依赖警告，ESLint 无错误。用户菜单测试有 jsdom/Ant Design 环境警告，但测试通过。

`make all` 在当前 Windows 环境因无法调用 `pwd`、`ruff` 而失败，不能视为完整质量门禁通过。上游更新后应在依赖完整的环境重新执行；前端构建中的大包、动态导入和 Browserslist 数据过旧提示也不是本次隐藏入口新增的功能错误。

## 10. 桌面客户端与本地部署

网页版与桌面客户端共用本轮修改的 Dashboard 源码，所以这些页面不需要在 Electron 中再实现一遍。但重新构建仓库里的 Dashboard，不会自动更新已安装客户端内的静态资源。

桌面加载位置可在 `desktop/src/main/index.ts` 的 `dashboardRoot()` 和 `desktop/src/electron-builder.config.ts` 中确认：正式客户端读取便携运行包里的 `packages/octop/dashboard`，也可通过 `OCTOP_DASHBOARD_DIR` 指向其他资源目录。

部署分三种情况：

| 本地运行方式 | 使修改生效的方式 |
| --- | --- |
| 直接从当前源码目录运行后端 | 使用本轮生成的 `src/octop/dashboard/`，刷新页面；若静态资源路径或缓存尚未更新，重启对应服务并更新缓存 |
| 已安装的正式桌面客户端 | 将新 Dashboard 纳入便携运行包，再重新打包客户端并安装/部署；仅执行 Electron 的 `build` 不会自动把仓库新页面放入旧便携包 |
| 桌面开发模式 | 使用开发 Dashboard，或配置 `OCTOP_DASHBOARD_DIR` 指向本仓库 `src/octop/dashboard/`，重启开发客户端 |

### 本轮 Windows 客户端重新打包记录

已重新生成 `desktop/src/release/Octop-desktop-windows-amd64-1.0.3b9.exe`。版本号沿用 `1.0.3b9`，不能仅凭版本号判断是否已包含本次定制。

- 安装包 SHA-256：`22f8f48ca3c6a8825995dc2be75459290fde788acfc1c04cd258f285ee2bff56`。
- 旧安装包、旧便携运行包及元数据备份：`dist/client-rebuild-20261209-backup/`。
- 本轮复用原 Windows Python 运行时及依赖，在便携 zip 中替换全部 Dashboard 资源和项目当前定制 harness wheel 内容，并更新 `octop` 的资源 RECORD 与 `portable-version.json` 校验值；未重新安装其余 Python 依赖。
- 便携 zip 已通过 CRC 检查，Dashboard/harness 内容与当前构建/wheel 逐字节比对通过。Electron 壳层类型检查和构建通过，安装包打包完成，包中便携 zip 与已校验的新 zip 一致。
- 本机原安装目录：`C:\Users\yidit\AppData\Local\Programs\octop-desktop`。用户授权卸载旧版再安装新版，卸载保留用户配置和数据。
- 已按授权卸载旧客户端并完成新版安装，两次安装程序退出码均为 `0`。安装后核验 483 个 Dashboard 文件均与当前构建一致，客户端 EXE 与新安装包解包目录一致，harness 工具提示词与新 wheel 一致。

后续再次更新时需要重复更新便携包中的 Dashboard、刷新包校验信息并重新打包；仅执行 Electron 的构建不能替换便携包中的页面。

## 11. 页面验收清单

- 对话页两种布局都只显示专家/团队；无云端标签、云端添加按钮及对应空状态。
- 专家页“我的专家”“我的团队”无云端筛选；空列表和已有专家列表都无“添加云端专家”。
- 普通用户和管理员的侧栏均无云端协同；检查展开、折叠、移动端及旧自定义导航分组。
- 工作台只显示浏览器和终端；用旧 `/workbench/cloud` 地址或旧标签记忆进入时也不显示云服务器。
- 工作台新浏览器默认地址为 `https://www.baidu.com`。
- 应用设置无应用更新标签；旧更新链接不会显示更新页面。
- 用户及管理员弹出菜单都无帮助与反馈、项目地址和检查更新；账号设置和退出登录仍可使用。


## 9. 2026-12-26 官方升级后的 UI 定制

本节对应官方 Octop `ba107b3`，记录本次覆盖升级后重新应用的展示定制。升级时按下列文件和搜索词恢复，不要批量替换技术标识。

| 页面位置 | 修改结果 | 文件 |
| --- | --- | --- |
| 环境侧栏 | 隐藏“智能体协作”菜单项，保留 `/acp` 路由和权限定义 | `dashboard/src/layouts/sidebarNav.tsx` |
| 对话页右侧浮动工具 | 隐藏“安装为桌面应用”和“打开终端”两个图标；其它浮动工具及工作台终端能力保留 | `dashboard/src/pages/Chat/index.tsx` |
| 环境变量 Tab | 只显示环境变量说明，隐藏腾讯云密钥提示与“前往获取”链接 | `dashboard/src/pages/Settings/Environments/components/PageHeader.tsx` |
| 应用设置 | 隐藏“检查更新”Tab 和更新配置面板 | `dashboard/src/pages/Settings/AdvancedSettings/index.tsx` |
| 全站版本提示 | 隐藏 PWA 新版本弹窗、侧栏新版本徽标、页头/账户菜单版本入口 | `dashboard/src/App.tsx`、`dashboard/src/layouts/Sidebar.tsx`、`dashboard/src/layouts/SidebarCollapsedIconNav.tsx`、`dashboard/src/layouts/Header.tsx`、`dashboard/src/components/AvatarDropdown.tsx` |
| 工作台浏览器 | 默认打开百度 `https://www.baidu.com` | `dashboard/src/pages/Control/RemoteBrowser/index.tsx`、`dashboard/src/components/BrowserWorkspace/index.tsx` |

恢复“智能体协作”菜单时，在 `sidebarNav.tsx` 的 `buildNavSections()` 中定位 `key: "acp"`；恢复对话浮动工具时，在 `Chat/index.tsx` 搜索 `PwaInstallPrompt` 和 `toggleTerminalPanel`。环境变量提示由 `PageHeader` 的 `TabPanelHeader.description` 控制。更新界面可从 Advanced Settings 的 `TABS`、`PwaUpdatePrompt`、`SidebarCollapsedIconNav` 搜索恢复。

此次只隐藏前端入口和提示。升级 API、后台更新能力、PWA/桌面安装机制、终端路由和 ACP 功能仍保留。品牌文案修改见《融智品牌修改说明.md》。


## GitHub Star 邀请弹窗

在 `dashboard/src/layouts/MainLayout/index.tsx` 移除 `useGitHubStarInvite` 的导入、调用和 `guideReadyFor` 状态。在 `dashboard/src/layouts/Sidebar.tsx` 移除仅供邀请弹窗使用的 `onGuideReady` 与 `guideDoneFor` 联动。验收时使用已完成新手引导的账号在聊天页验证「融智 帮到你了吗？」邀请不再出现。

## 浏览器标签页图标

`dashboard/public/favico.png` 由根目录的 `融智Logo设计 (4).jpeg` 居中裁剪并缩放至 64 × 64 像素。升级时恢复该 PNG，将 `dashboard/index.html` 的 `<link rel="icon">` 指向它，并同步 `dashboard/src/context/branding.ts` 的默认图标路径和 MIME 类型 `image/png`。实例配置了品牌标记时，浏览器优先使用配置的图片。

## 品牌文案范围

面向用户显示的产品名和提示词统一使用“融智”。升级恢复时只处理 UI 文案、ACP 客户端标题、内置技能作者名和产品身份提示词。`octop-*` 包名、`octop_*` Python 模块、`metadata.octop` 配置键、MCP/HTTP 字段、Tencent 云服务商名称、TencentOS 等系统名称及真实服务 URL 均按技术身份保留。
