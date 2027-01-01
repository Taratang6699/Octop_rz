# 融智 Octop 二次开发镜像构建与服务器部署

本文记录如何按 TencentCloud/Octop 的容器化方式，把融智版 Octop 与四个融智依赖包组装为一个可迁移的应用镜像，并部署到其他服务器。

## 交付结构

官方项目通过 `deploy/docker/Dockerfile` 构建前端和 Python 运行环境，再由 Helm chart 部署容器。融智版沿用这个结构。Octop 主仓库负责 dashboard、API、CLI 和依赖装配，四个运行库通过 Python 包依赖进入同一镜像。

| 组件 | Git 仓库 | 锁定来源 |
| --- | --- | --- |
| Octop 应用 | `Taratang6699/Octop_rz` | 本仓库提交 |
| Harness | `Taratang6699/octop-harness_rz` | `main`, `c95c721b1521e856ec0cf75ec75c60ce4e2a2cff`, `1.0.20` |
| Memory | `Taratang6699/octop-memory_rz` | `main`, `5dfa2d3f7db3ab9afa6679c55ade3b65567f8127`, `1.0.10` |
| Gateway | `Taratang6699/octop-gateway_rz` | `main`, `1ee4a9f396a85c03a490ce8bdc3df13e42370eda`, `1.0.9` |
| Browser | `Taratang6699/octop-browser_rz` | `main`, `147eca0dcf93dcec37ec5c3d39325a460706bb0f`, `1.0.1` |

表中四个运行库全部来自 `Taratang6699` 的二次开发仓库，没有引用 TencentCloud 官方仓库中的包。Git 来源和固定 commit 写在 `pyproject.toml` 的 `[tool.uv.sources]`，`uv.lock` 保存可复现的完整解析结果。Dockerfile 使用 `uv sync --frozen`，构建时按锁文件安装依赖。部署服务器只需要拿到最终镜像和配置，不需要分别安装或启动这四个仓库。

## 构建镜像

构建必须在包含 `pyproject.toml` 中 `[tool.uv.sources]` 和相应 `uv.lock` 的融智依赖锁定提交检出中进行。服务器应先检出已推送的集成分支：`git clone --branch integration/rz-runtime-deps https://github.com/Taratang6699/Octop_rz.git`，然后进入该目录。发布前确认这两个文件已随同一提交推送到远端。直接从尚未包含该提交的 `main` 克隆后构建，会回到 PyPI 依赖。在可访问 GitHub、PyPI、npm registry 和 Docker registry 的构建机上，从 Octop_rz 仓库根目录运行。镜像标签使用唯一版本，后续升级和回滚都以标签区分。

```bash
docker buildx build --platform linux/amd64 \
  -f deploy/docker/Dockerfile \
  --build-arg OCTOP_IMAGE_VARIANT=full \
  --load -t ghcr.io/taratang6699/octop-rz:1.0.4b1-rz1 .
```

本部署固定使用 `full` 变体，但运行配置不开启桌面功能。这样保留浏览器、agent 以及后续可能需要的完整运行依赖，当前 main 及 integration 分支也不会因为 lite 缺少 Chromium 而失去浏览器能力。不要把“使用 full 镜像”和“启用桌面”混为一回事，桌面能力由应用配置和用户操作决定。

先在构建机验证依赖来源和应用导入：

```bash
docker run --rm --entrypoint sh ghcr.io/taratang6699/octop-rz:1.0.4b1-rz1 -lc \
  'python -c "import octop, octop_harness, octop_memory, octop_gateway, octop_browser; print(\"imports-ok\")"'
```

构建平台需与服务器 CPU 架构匹配。上例针对 `linux/amd64`，ARM64 服务器改成 `linux/arm64`。多架构发布可用 Buildx 的 `--platform linux/amd64,linux/arm64 --push`，并去掉 `--load`。镜像仓库路径可按实际可写的 GHCR 或其他 registry 调整，推送 GHCR 前先登录并确保账号有该 package 的写权限。

### 传到目标服务器

优先推送到目标服务器可访问的镜像仓库，然后在服务器部署时引用同一个完整镜像名和标签：

```bash
docker push ghcr.io/taratang6699/octop-rz:1.0.4b1-rz1
```

若目标服务器无法访问镜像仓库，可在构建机导出镜像并通过已授权的文件传输方式复制到服务器：

```bash
docker save ghcr.io/taratang6699/octop-rz:1.0.4b1-rz1 -o octop-rz-1.0.4b1-rz1.tar
```

Docker 服务器导入：

```bash
docker load -i octop-rz-1.0.4b1-rz1.tar
```

k3s/containerd 服务器导入：

```bash
sudo k3s ctr images import octop-rz-1.0.4b1-rz1.tar
```

## Helm 部署到 Kubernetes 或 k3s

官方 chart 可继续负责 PostgreSQL、Service、Ingress 和应用配置。将仓库中的 `deploy/helm/octop` 作为 chart 来源，并在自有 values 文件指定融智镜像。示例 `rz-values.yaml`：

```yaml
image:
  repository: ghcr.io/taratang6699/octop-rz
  tag: 1.0.4b1-rz1
  pullPolicy: IfNotPresent
```

先创建命名空间和 chart 所需 Secret。密码替换为符合 chart 要求的独立强密码。生产环境也可由现有 Secret 管理流程创建这些 Secret。

```bash
kubectl create namespace octop
kubectl -n octop create secret generic octop-pg \
  --from-literal=user=octop \
  --from-literal=password='REPLACE_WITH_DATABASE_PASSWORD' \
  --from-literal=database=octop
kubectl -n octop create secret generic octop-admin \
  --from-literal=username=admin \
  --from-literal=password='REPLACE_WITH_ADMIN_PASSWORD'
kubectl -n octop create secret tls octop-tls \
  --cert=fullchain.pem --key=privkey.pem
```

目标集群能拉取镜像仓库时运行：

```bash
helm upgrade --install octop deploy/helm/octop \
  --namespace octop \
  --values rz-values.yaml \
  --set ingress.host=octop.example.com
```

如果镜像已通过 `k3s ctr images import` 导入，设置 `image.pullPolicy: Never` 后再执行升级。已有环境升级时沿用其 Secret、PVC 和 values，升级前备份现有 values 与数据库。

## Docker Compose 部署

单机 Docker 环境可使用 `deploy/docker/docker-compose.yml`。在 Compose 配置中把 `image` 指向已推送或已导入的融智镜像标签，再按服务器环境设置端口、持久化目录、环境变量和共享内存。启动命令：

```bash
docker compose -f deploy/docker/docker-compose.yml up -d
```

## 部署后检查

确认 Pod 或容器使用预期的融智镜像标签，再检查健康接口和应用日志：

```bash
kubectl -n octop rollout status deploy/octop
kubectl -n octop get pods -o wide
kubectl -n octop port-forward svc/octop 8088:8088
curl -fsS http://127.0.0.1:8088/api/health/ready
```

健康检查通过后，登录 dashboard 并验证融智 UI、agent 调用、memory、gateway 和 browser 功能。出现问题时将 Helm 镜像标签改回上一版并升级，保留数据库 PVC 和 Secrets。

## 版本更新

更新任一二次开发仓库时，先确认其包元数据和兼容性，再把该仓库的来源 commit 更新到 `pyproject.toml`，运行 `uv lock` 更新 `uv.lock`，构建并验证新的唯一镜像标签。将新镜像推送或传入目标服务器，更新 Helm values 中的 `image.tag` 后滚动升级。每次发布记录 Octop 与四个依赖仓库的 commit、镜像标签和 Helm values 变更，以便复现和回滚。

## Ubuntu、k3s、PostgreSQL 与 CubeSandbox 补充

以下内容适用于目标服务器为 Ubuntu、通过 Helm 部署、使用 PostgreSQL 和 CubeSandbox 的场景。镜像、Octop 源码与 chart 应来自同一个融智集成版本。

### k3s 与集群前置检查

官方 chart 要求 Kubernetes 1.25 或更新版本和 Helm 3。Ubuntu 的 k3s 管理终端先设置 kubeconfig，再检查节点、默认 StorageClass 和实际 IngressClass。k3s 默认配置文件通常位于 `/etc/rancher/k3s/k3s.yaml`。

```bash
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
kubectl get nodes -o wide
kubectl get storageclass
kubectl get ingressclass
helm version --short
```

内置 PostgreSQL 默认使用 `pgvector/pgvector:pg16`，需要可用的默认 StorageClass 和 20Gi ReadWriteOnce 卷。若部署节点无法从 registry 拉取镜像，也要将 PostgreSQL 镜像导入 k3s containerd，不能只导入 Octop 镜像。

main chart 默认两个 Octop 副本，滚动更新还会按 `maxSurge: 1` 临时创建一个额外 Pod。单节点资源紧张时，先检查 requests/limits 和节点可用资源，避免升级期间新 Pod 因资源不足卡在 Pending。该 chart 的 Deployment strategy 写在模板里，额外写 `strategy.rollingUpdate` 到 values 不会覆盖它。

```bash
docker pull pgvector/pgvector:pg16
docker save pgvector/pgvector:pg16 -o pgvector-pg16.tar
# 先将 pgvector-pg16.tar 传到 Ubuntu k3s 节点，再执行导入
sudo k3s ctr images import pgvector-pg16.tar
sudo k3s ctr images list | grep 'pgvector/pgvector'
```

本地导入的 Octop 镜像与 pgvector 镜像都要与 Helm values 中的 repository/tag 完全一致。应用镜像设置 `image.pullPolicy: Never`，PostgreSQL 镜像设置 `postgresql.image.pullPolicy: Never`。当前 chart 没有 `imagePullSecrets` values 支持。私有 registry 的镜像需要配置节点级拉取凭据、扩展 chart，或使用 k3s 离线导入。

```yaml
image:
  pullPolicy: Never
postgresql:
  image:
    pullPolicy: Never
```

### full、lite 与浏览器启用

本部署示例使用 `full` 变体。chart 默认 `shm.enabled` 为 `false`，使用 full 时必须设为 `true`，否则 `/dev/shm` 容量不足会影响桌面和 Chromium。`lite` 不带 Chromium 的修复只存在于旧的 `upgrade/octop-1.0.3b12` Dockerfile。当前 main 及 integration 分支的 Dockerfile 的 lite 变体将内置 browser 标记设为 `false`，选择 lite 时不能据此认为 Browser 已可用。

`browser.enableBundled: true` 只由旧的 `upgrade/octop-1.0.3b12` chart 实现。该 chart 用 initContainer 在每个 Pod 启动时写入浏览器启用标记。当前 main 及 integration 分支的 chart 不认识这个 values key，也没有对应 initContainer，因此把该字段加到 main 或 integration 的 values 文件不会生效。main 及 integration 应用的确认标记写在 `/data/.octop`，而 chart 把该目录挂为 `emptyDir`。副本各自有独立标记，Pod 重建后标记会丢失。要在 main 及 integration 分支可靠使用镜像内置浏览器，需要先把该启动初始化机制合入同一融智 chart，或为 Octop home 提供持久卷，再按实际 Pod 验证浏览器启用状态。

只有选择旧 upgrade 分支的应用、镜像和 chart 三者配套时，values 才能写成

```yaml
browser:
  enableBundled: true
```

这项配置不能拿来修复 main chart。若 main chart 尚未包含自动确认机制，full 镜像中的浏览器在控制台确认后仍需考虑每个 Pod 独立的 `emptyDir` 标记和重建丢失问题。

### Ingress 与 full 镜像 values

chart 默认 `ingress.className` 是 `nginx`。先用 `kubectl get ingressclass` 查目标集群实际控制器。只有当集群使用 Traefik 且没有 NGINX Ingress Controller 时，保留默认值才会导致域名路由不到 Octop。历史 k3s 测试集群使用的类名为 `traefik`。按目标集群修改 values，例如

```yaml
image:
  repository: ghcr.io/taratang6699/octop-rz
  tag: 1.0.4b1-rz1
  pullPolicy: Never

shm:
  enabled: true

ingress:
  className: traefik
  host: octop.example.com
```

Ingress TLS 默认开启，`octop-tls` 证书的域名需匹配 `ingress.host`。Traefik 不会应用 NGINX 专用注解。多副本场景还要按官方 chart 说明配置对应入口控制器的会话保持和 WebSocket 超时。

### CubeSandbox 配置

启用 CubeSandbox 时，先创建 `octop-cube` Secret，再安装或升级 chart。`lock-dsn` 是必需键，指向所有 Octop 副本都能访问的 PostgreSQL，可使用本 chart 的数据库。`api-key` 在 CubeAPI 开启鉴权时必需。`workspace-backup` 可选，内容为带 `type` 字段的 JSON。

```yaml
cubeSandbox:
  enabled: true
  apiUrl: "http://<CubeAPI地址>:3000"
  proxyNodeIP: "<Octop Pod可访问的数据面IP>"
  proxyPortHTTP: "8099"
  existingSecret: octop-cube
```

本 chart 内置 PostgreSQL 的服务名为 `octop-pgvector`。创建 Secret 时把数据库密码 URL 编码后填入 DSN，并将 API key 替换为 CubeAPI 实际密钥。

```bash
kubectl -n octop create secret generic octop-cube \
  --from-literal=lock-dsn='postgresql://octop:<URL编码后的数据库密码>@octop-pgvector:5432/octop' \
  --from-literal=api-key='<CubeAPI密钥>'
```

全新 PostgreSQL 数据库没有旧库中的 `storage_backends` 配置。Octop 首次启动后，在管理控制台重新添加 CubeSandbox 存储后端，填写当前状态为 `READY` 的 Template ID，运行连通性测试，再将后端分配给需要使用它的专家。不要引用已经删除或非 READY 的模板。Secret 更新后执行 `kubectl -n octop rollout restart deploy/octop`，让 Pod 重新读取环境变量。

### `/acdata` 用户目录

Octop chart 当前不提供 `extraVolumes` 或 `hostPath` values。历史故障中，宿主机存在 `/acdata` 但容器内没有该路径，用户在控制台选择 `/acdata` 创建目录会返回 400。单节点 k3s 可在宿主机先创建目录，再给 Deployment 添加 hostPath 挂载。

```bash
sudo mkdir -p /acdata
kubectl -n octop patch deploy octop --type=json -p '[
  {"op":"add","path":"/spec/template/spec/volumes/-",
   "value":{"name":"acdata","hostPath":{"path":"/acdata","type":"Directory"}}},
  {"op":"add","path":"/spec/template/spec/containers/0/volumeMounts/-",
   "value":{"name":"acdata","mountPath":"/acdata"}}]'
kubectl -n octop rollout status deploy/octop
kubectl -n octop exec deploy/octop -- sh -c 'test -d /acdata && ls -ld /acdata'
```

该 patch 不在 Helm chart 管理范围内。每次 `helm upgrade` 后都要检查卷和挂载是否仍存在，缺失时再补 patch。单节点的两个 Pod 可共享同一 hostPath。多节点部署应改用共享存储 PVC，不能依赖各节点互不相同的本地 `/acdata`。

### 初始化凭据与健康检查

首次启动的 admin 密码至少 8 位，包含字母和数字，并且不能是常见密码。不符合条件时不会创建管理员账号，Pod 会进入 setup wizard。PostgreSQL 首次初始化后，单改 `octop-pg` Secret 不会修改数据库中已经创建的角色密码。

已有 Helm release 升级时，先备份当前 values，并将新镜像与本节新增的配置合并后再升级，避免丢失服务器原有的 ingress、CubeSandbox 和资源设置。已有 namespace 或 Secret 不要重复执行 `kubectl create`。更换已经初始化的 PostgreSQL 用户密码时，需先在数据库内修改角色，再更新 `octop-pg` Secret。

当前 main 及 integration 分支应用和 chart 的 readiness 路径是 `/api/health/ready`。使用旧的 `upgrade/octop-1.0.3b12` 镜像和同分支 chart 时，健康检查路径为 `/api/health`。不可将旧镜像与 main 或 integration chart 混配。

