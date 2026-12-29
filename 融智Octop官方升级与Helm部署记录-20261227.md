# 融智 Octop 官方升级与 Helm 部署记录

## 适用范围

本文记录测试服务器 `10.4.34.3` 的官方 Octop Helm 升级流程，适用于后续升级参考。

服务器使用 k3s Kubernetes，namespace 为 `octop`，Helm release 为 `octop`，Ingress Controller 为 Traefik。

## 版本与镜像

- Octop 官方升级基线：`1.0.3b12`
- 融智代码分支：`upgrade/octop-1.0.3b12`
- 融智提交：`e37fd1a537a9489f188f2a44b5754108dc2a54cd`
- 构建镜像：`docker.io/library/octop-rz:1.0.3b12-rz`
- 镜像变体：`lite`
- Helm Chart：项目中的 `deploy/helm/octop`

## 升级前检查与备份

```bash
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
kubectl -n octop get deploy,pods -o wide
helm list -n octop
helm get values octop -n octop -o yaml > /opt/octop-deployment/backups/values-before-UPGRADE.yaml
kubectl -n octop get deploy octop -o yaml > /opt/octop-deployment/backups/deployment-before-UPGRADE.yaml
```

确认当前部署由 Helm 管理，保留数据库和已有 Secret。

## 获取代码

```bash
cd /opt
rm -rf Octop_rz_upgrade
git clone --depth 1 --branch upgrade/octop-1.0.3b12 https://github.com/Taratang6699/Octop_rz.git Octop_rz_upgrade
cd /opt/Octop_rz_upgrade
```

## 国内源构建镜像

```bash
DOCKER_BUILDKIT=1 docker build \
  --build-arg OCTOP_IMAGE_VARIANT=lite \
  --build-arg PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple \
  --build-arg PIP_TRUSTED_HOST=pypi.tuna.tsinghua.edu.cn \
  --build-arg NPM_REGISTRY=https://registry.npmmirror.com \
  --build-arg APT_MIRROR=mirrors.cloud.tencent.com \
  -t docker.io/library/octop-rz:1.0.3b12-rz \
  -f deploy/docker/Dockerfile .

docker save docker.io/library/octop-rz:1.0.3b12-rz | k3s ctr images import -
```

服务器使用 k3s containerd。Docker 构建出的镜像必须导入 k3s，且 Helm 的 `image.pullPolicy` 使用 `Never`。

## Helm values

```bash
helm get values octop -n octop -o yaml > current-values.yaml
```

确认或调整以下配置：

```yaml
replicaCount: 2
image:
  repository: docker.io/library/octop-rz
  tag: 1.0.3b12-rz
  pullPolicy: Never
resources:
  requests:
    cpu: 1
    memory: 2Gi
  limits:
    cpu: "2"
    memory: 4Gi
ingress:
  className: traefik
  host: rz-test.hengjiuying.com
cubeSandbox:
  enabled: true
  apiUrl: http://140.143.226.58:3000
  proxyNodeIP: 140.143.226.58
  proxyPortHTTP: "8099"
  existingSecret: octop-cube
```

集群使用 Traefik，`ingress.className` 不能使用 `nginx`，否则域名访问会返回 404。单节点使用 `1 CPU / 2 GiB` requests，limits 保持 `2 CPU / 4 GiB`。

## CubeSandbox Secret

`octop-cube` 必须包含 `lock-dsn`、`workspace-backup`、`api-key`。如果 API 密钥位于旧的 `octop-cube-api` Secret，先复制：

```bash
key=$(kubectl -n octop get secret octop-cube-api -o jsonpath='{.data.api-key}')
kubectl -n octop patch secret octop-cube --type=merge \
  -p "{\"data\":{\"api-key\":\"$key\"}}"
```

Secret 更新后重启 Pod，环境变量不会自动刷新：

```bash
kubectl -n octop rollout restart deploy/octop
```

## Helm 升级

```bash
helm upgrade octop ./deploy/helm/octop \
  -n octop -f current-values.yaml \
  --wait --timeout 10m --history-max 10
```

如果单节点滚动升级因资源不足卡在 Pending，可临时将 `replicaCount` 改为 `1` 完成镜像切换，再恢复为 `2`。必要时使用：

```yaml
strategy:
  rollingUpdate:
    maxSurge: 0
    maxUnavailable: 1
```

## 升级后验证

```bash
kubectl -n octop rollout status deploy/octop --timeout=5m
kubectl -n octop get deploy,pods -o wide
kubectl -n octop get ingress octop -o jsonpath='{.spec.ingressClassName}{"\n"}'
kubectl -n octop get deploy octop -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
kubectl -n octop exec deploy/octop -- sh -c 'curl -fsS http://127.0.0.1:8088/api/health'
kubectl -n octop exec deploy/octop -- sh -c 'test -n "$CUBE_API_KEY" && echo CUBE_API_KEY_PRESENT'
```

期望结果是两个 Octop Pod 为 `1/1 Running`，镜像为 `1.0.3b12-rz`，Ingress Class 为 `traefik`，健康检查返回 `{"ok":true,"db":true}`。

通过 Traefik NodePort 验证域名路由：

```bash
curl -k -H 'Host: rz-test.hengjiuying.com' https://127.0.0.1:30443/api/health
```

## 清理旧 ReplicaSet

只删除旧版本且 `DESIRED`、`CURRENT`、`READY` 都为 `0` 的 ReplicaSet。不要删除当前版本 ReplicaSet 或运行中的 Pod。

```bash
kubectl -n octop get rs -l app.kubernetes.io/instance=octop \
  -o custom-columns='NAME:.metadata.name,DESIRED:.spec.replicas,CURRENT:.status.replicas,READY:.status.readyReplicas,IMAGE:.spec.template.spec.containers[0].image'
kubectl -n octop delete rs <旧版本ReplicaSet名称>
```

## 常见故障

### 域名 404

检查 `kubectl get ingressclass`。如果默认 Controller 是 Traefik，确保 `ingress.className: traefik`。

### 专家全部启动失败

```bash
kubectl -n octop logs deploy/octop --since=10m | grep -E 'AuthenticationError|Missing authentication'
```

出现 CubeSandbox 认证错误时，补齐 `octop-cube` 的 `api-key` 并重启 Deployment。

### Pod Pending

```bash
kubectl -n octop describe pod <pod-name> | grep -A5 -B2 FailedScheduling
kubectl describe node ubuntu24 | sed -n '/Allocated resources:/,/Events:/p'
```

重点检查单节点剩余 CPU、内存和 Pod requests。

### CubeSandbox 模板不存在导致专家启动失败

升级后如果专家启动日志出现以下错误：

```text
TemplateNotFoundError: template <template-id> not found
```

先在 CubeSandbox 服务器上查询当前模板：

```bash
set -a
source /usr/local/services/cubetoolbox/.one-click.env
set +a
curl -sS -H "X-API-Key: $CUBE_API_KEY" \
  http://127.0.0.1:3000/templates
```

确认模板状态为 `READY`，再查询 Octop 的 CubeSandbox 存储后端：

```bash
kubectl -n octop exec octop-pgvector-0 -- \
  psql -U octop -d octop -c \
  "SELECT name,kind,bucket FROM storage_backends WHERE kind='cubesandbox';"
```

本次故障的原因是 `agent-runtime-default` 仍引用已删除的模板
`tpl-39a79e2e3eb044fb820ddaef5`。CubeSandbox 当前可用模板为
`tpl-octop-v090-20261218`，状态为 `READY`。

修复存储后端引用：

```bash
kubectl -n octop exec octop-pgvector-0 -- \
  psql -U octop -d octop -c \
  "UPDATE storage_backends
   SET bucket='tpl-octop-v090-20261218'
   WHERE name='agent-runtime-default'
     AND kind='cubesandbox';"
```

然后重启 Octop，让运行中的专家重新读取存储后端配置：

```bash
kubectl -n octop rollout restart deployment/octop
kubectl -n octop rollout status deployment/octop --timeout=180s
kubectl -n octop logs deploy/octop --since=5m | \
  grep -E 'TemplateNotFound|SandboxNotFound|Traceback|ERROR'
```

本次修复还检查了全部专家配置。直接使用 CubeSandbox 模板的专家和使用
`agent-runtime-default` 命名后端的专家均已指向有效模板。修复后两个 Octop Pod
均为 `Running`，日志未再出现模板不存在错误。

### lite 镜像缺少 Chromium 导致浏览器启动失败

浏览器页面报错 `Chrome/Chromium not found` 时，先检查 Octop 镜像是否为 lite。官方普通版和 `-lite` 镜像仅安装 browser Python extra，不包含 Chromium，并把 `browser` 组件标记为 `false`。官方 `-full` 镜像通过桌面安装脚本尝试安装系统 Chromium，部分平台可能回退到 Firefox。

本次融智测试环境使用 lite 镜像。修复方式是在 `deploy/docker/Dockerfile` 的 lite 依赖安装分支中，使用 Playwright 从 npmmirror 下载 Chromium 及运行依赖，然后用 `octop_browser.cdp.launcher.find_chrome()` 检查发现结果并运行 `--version`。lite 镜像组件标记改为 `browser: true`。full 镜像继续沿用官方桌面脚本，不重复下载 Playwright 浏览器。`deploy/docker/docker_build.sh` 支持用 `PLAYWRIGHT_DOWNLOAD_HOST` 覆盖浏览器下载源。

修复代码必须构建成新镜像标签并导入 k3s containerd，再更新 Helm 的 `image.tag` 后滚动部署。不要只在运行中的 Pod 内安装浏览器，否则 Pod 重建后会丢失。部署后检查组件标记和浏览器发现：

```bash
kubectl -n octop exec deploy/octop -- cat /etc/octop/bundled-components.json
kubectl -n octop exec deploy/octop -- \
  /app/.venv/bin/python -c \
  'from octop_browser.cdp.launcher import find_chrome; print(find_chrome() or "NOT_FOUND")'
```

期望组件标记中 `browser` 为 `true`，第二条命令输出 Chromium 可执行文件路径。之后登录浏览器页面确认环境状态正常，并检查 Octop 日志中不再出现 `Chrome/Chromium not found`。

2026-12-27 在测试服务器上以现有 `octop-rz:1.0.3b12-rz` 为基础构建 `octop-rz:1.0.3b12-rz-browserfix1`，通过 npmmirror 安装 Playwright Chromium 和系统依赖。服务器镜像清单摘要为 `sha256:6906614aabc6f4b43a593534ea8e0509ff34a32f8cf27e14700a7a957bf2c5c7`。导入 k3s 后，用现有 Chart 和 `--reuse-values --atomic` 更新镜像标签，Helm revision 为 16。两个 Pod 均就绪并通过 Chromium 149.0.7827.55 版本检查，组件标记均为 `browser: true`。服务器本机通过 HTTP 和站点 Host 头访问入口返回 200。外部 HTTPS 与登录后的浏览器页面待验收。
### 浏览器已安装但未启用

`The browser is installed but not enabled` 表示镜像内已有 Chromium，但 Pod 缺少 `/data/.octop/browser.enabled`。测试集群的 Octop home 使用 `emptyDir`，Pod 重建后会清空。更新 `deploy/helm/octop` 后，测试环境执行 Helm 升级时设置 `--set browser.enableBundled=true`。初始化容器会调用 Octop 自带的 `confirm_browser_enabled()`，在每个新 Pod 的 home 卷写入标记。

测试环境 Helm revision 17 已完成滚动更新。两个新 Pod 均为 Ready，`browser_enabled()` 检查通过，并分别用 Playwright 启动 Chromium 打开测试页面。
