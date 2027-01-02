# 融智 Octop 升级建议

本文适用于 `integration/rz-runtime-deps` 及其后续同系列集成分支，在 Ubuntu、k3s、Helm、PostgreSQL、CubeSandbox 环境中的升级。

## 一、以后升级使用 full 还是 lite

变体选择跟升级本身无关，只取决于需要的功能。

当前需求是浏览器和 agent，不启用桌面、本地向量和 OCR，代码基线仍在 main 或 integration 系列时，每次升级继续使用 `full`。当前这条代码系列的 `lite` 变体没有安装 Chromium，改用 lite 会导致浏览器功能不可用。

当前部署使用 full 镜像，但不启用桌面功能。full 只是保留完整运行依赖，不等于必须启动桌面。

只有在把旧 upgrade 分支的 lite Chromium 修复移植到 integration 分支并完成验证后，才可以切换到 lite。这个移植属于一次性的代码变更，完成后后续版本才可以稳定使用 lite。

同一次部署不要在 full 和 lite 之间来回切换。变体改变会让桌面、浏览器、本地向量或 OCR 等能力出现差异，排查问题时很难区分代码变化和镜像变体变化。确定一个变体后，升级只更换镜像标签，不更换变体。

## 二、升级是否需要删除旧镜像

不需要删除旧镜像。升级应采用“新标签并存，切换引用”的方式，旧镜像用于快速回滚。

### 1. 构建新镜像

每次构建使用新的唯一标签，例如：

```bash
docker buildx build --platform linux/amd64 \
  -f deploy/docker/Dockerfile \
  --build-arg OCTOP_IMAGE_VARIANT=full \
  --load -t docker.io/library/octop-rz:1.0.4b2-rz1 .
```

不要复用旧标签，也不要使用 `latest`。使用 `pullPolicy: Never` 时，同名标签会让 k3s 难以区分镜像内容，回滚也没有明确目标。

### 2. 传入服务器并导入

可以推送到服务器可访问的 registry，也可以导出后传输：

```bash
docker save docker.io/library/octop-rz:1.0.4b2-rz1 -o octop-rz-1.0.4b2-rz1.tar
```

在 k3s 节点导入新镜像：

```bash
sudo k3s ctr images import octop-rz-1.0.4b2-rz1.tar
sudo k3s ctr images list | grep octop-rz
```

新旧镜像会在 containerd 中并存，互不影响。不要删除旧镜像。

### 3. 备份并切换 Helm 镜像标签

升级前备份当前 values 和数据库。沿用原有 Secret、PVC、Ingress、CubeSandbox 配置，只修改 `image.tag`：

```bash
helm get values octop -n octop -o yaml > values-before-upgrade.yaml

helm upgrade octop ./deploy/helm/octop \
  -n octop \
  --reuse-values \
  --set image.repository=docker.io/library/octop-rz \
  --set image.tag=1.0.4b2-rz1 \
  --set image.pullPolicy=Never \
  --set postgresql.image.pullPolicy=Never \
  --wait --timeout 10m \
  --atomic
```

Helm 会滚动更新。新 Pod 就绪后，旧 Pod 才会退出。`--atomic` 是 Helm 的自动保护机制，升级在等待时间内失败时会自动回滚到上一个成功 revision。升级完成后检查：

```bash
kubectl -n octop rollout status deploy/octop --timeout=10m
kubectl -n octop get pods -o wide
kubectl -n octop get deploy octop -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
```

### 4. 出问题时回滚

将 `image.tag` 改回旧标签，再执行 Helm 升级。旧镜像仍在节点上时，回滚可以快速完成：

```bash
helm upgrade octop ./deploy/helm/octop \
  -n octop \
  --reuse-values \
  --set image.tag=1.0.4b1-rz1 \
  --set image.pullPolicy=Never \
  --set postgresql.image.pullPolicy=Never \
  --wait --timeout 10m
```

也可以使用 Helm revision 回滚，但需要确认该 revision 引用的镜像标签仍存在：

```bash
helm history octop -n octop
helm rollback octop <REVISION> -n octop --wait --timeout 10m
```

`helm history` 显示的 revision 是 Helm release 历史版本。选择已知正常的 revision 执行 `helm rollback`，例如旧部署记录中的 revision 16 或 17。回滚后仍需检查 Pod、镜像标签、`/acdata` 挂载和浏览器状态。

如果希望手动改回指定镜像标签，使用上一节的 `helm upgrade` 命令并替换 `image.tag`。如果希望回到整套旧 chart values 和镜像组合，使用 `helm rollback`。两种方式都保留数据库 PVC 和 Secret。

升级的标准骨架是唯一镜像标签、备份、`helm upgrade`、滚动切换和保留旧版本。`/acdata` hostPath 复查、离线镜像保留和浏览器启用标记复查属于当前 k3s 环境的额外运维步骤。

### 5. 何时清理旧镜像

新版本稳定运行一段时间并确认不再需要回滚后，再清理旧镜像释放磁盘。通常保留最近一到两个旧版本：

```bash
sudo k3s ctr images rm docker.io/library/octop-rz:1.0.3b12-rz1
```

删除前先确认该标签没有被当前 Pod 或其他 Helm release 使用。

## 升级时的两个已知提醒

### `/acdata` hostPath

`/acdata` 是手工 patch 到 Deployment 的 hostPath 挂载，不在当前 Helm chart 管理范围内。每次 `helm upgrade` 后检查它是否仍在：

```bash
kubectl -n octop get deploy octop \
  -o jsonpath='{.spec.template.spec.containers[0].volumeMounts[*].mountPath}{"\n"}'
```

如果没有 `/acdata`，按部署说明重新执行 hostPath patch。单节点可以继续使用同一宿主机目录，多节点应改用共享存储 PVC。

### 浏览器启用标记

浏览器启用标记位于 `/data/.octop`，当前 chart 使用 `emptyDir`。升级创建新 Pod 后，标记可能丢失，需要登录控制台重新确认浏览器。只有未来把 `browser.enableBundled` 初始化机制移植到 integration chart，或为 Octop home 使用持久卷后，才能消除这一步。
