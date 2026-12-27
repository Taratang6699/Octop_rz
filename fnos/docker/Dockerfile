# syntax=docker/dockerfile:1
# =============================================================================
# Octop 閳?閸欘垶鈧娈戝┃鎰垳闂€婊冨剼閿涘牓顥ｉ悧?FPK 娑撳秳濞囬悽銊︽拱閺傚洣娆㈤敍?
#
# 妞嬬偟澧?Docker 閻楀牆鐣ㄧ憗鍛瘶婢跺秶鏁?docker-publish 閹恒劑鈧胶娈?
# ghcr.io/tencentcloud/octop:{version}閿涘矂鍋呮禒浠嬫殔閸嶅繒鏁?deploy/docker/Dockerfile 閺嬪嫬缂撻妴?
# 閺堫剚鏋冩禒璺哄涧閸︺劍妯夊蹇斿⒔鐞涘奔绗呴棃銏㈡畱閸涙垝鎶ら弮鏈靛▏閻㈩煉绱濋弸鍕紦娑撳﹣绗呴弬鍥﹁礋娴犳挸绨遍弽鍦窗瑜版洩绱?
#   docker build -f fnos/docker/Dockerfile -t octop:fnos-source .
#
# 娑撳簼绗傚〒鍝ユ祲濮ｆ柧绻氶悾?desktop閿涘苯鑻熼崥灞剧壉閹垫捁绻橀張顒€婀撮惌銉ㄧ槕鎼存捁绻嶇悰灞炬閿?
#   - desktop          閿涘潰ss / pynput / pillow閿涘本顢戦棃銏″付閸掑爼妾崝鐘电矋娴犺绱?
#   - local-embedding  閿涘潚astembed閿涘本婀伴崷?ONNX 閻儴鐦戞惔鎿勭礆
#   - knowledge-ocr    閿涘澁apidocr / onnxruntime / pymupdf閿?
# 鏉╂瑤绨烘笟婵婄韫囧懘銆忛崷銊╂殔閸嶅繐鐪伴妴鍌濐棅鏉╂稑顔愰崳銊ュ讲閸愭瑥鐪伴惃鍕瘶娴兼艾婀柌宥呯紦閸氬簼娑径鎲嬬礉
# 閺佺増宓侀崡鐑藉櫡閻ㄥ嫯顔曠純顔兼嫲缁便垹绱╅崡纾嬬箷閸︺劊鈧?
# 閸欙箑顦婚悽?bake-desktop.sh 鐟佸懎鍙嗛搹姘珯濡楀矂娼伴崪宀€閮寸紒?Chromium閿涘奔绲炬稉宥呮儙閸斻劊鈧?
# 濡楀矂娼扮紒鍕瀹告彃瀵橀崥顐ｇセ鐟欏牆娅掗敍灞肩瑝閸愬秴褰熸稉?Playwright Chromium閵?
# 鏉╂劘顢戦弮璺虹敨 Node.js 20閿涘潱ode / npm / npx閿涘绱濇笟娑楃贩鐠?Node 閻ㄥ嫭濡ч懗鎴掑▏閻劊鈧?
# 閸欙箒顥婄純鎴犵捕閹恒垺绁村銉ュ徔閿涙ing閵嗕苟c閵嗕辜elnet閿涘奔浜掗崣?dnsutils閿涘潐ig / nslookup / host閿涘鈧?
# 妞嬬偟澧?Docker 閻楀牆鐣ㄧ憗鍛瘶娑撳秵鐎鐑樻拱閺傚洣娆㈤敍宀冣偓灞炬Ц閹峰褰囬悽?deploy/docker/Dockerfile 閹垫挸鍤惃鍕殔閸嶅骏绱?
# 娑撱倓鍞?Dockerfile 閻?Node 鏉╂劘顢戦弮鏈电箽閹镐椒绔撮懛娣偓?
# Laya 娑撳秵澧︽潻娑㈡殔閸嶅骏绱癈PU 閻?PyTorch 閸旂姴顦跨拠顓♀枅濡偓閺屻儳鍋ｆ径褏瀹崇憰?4 GB 绾句胶娲忛妴?
#
# 閸ヨ棄鍞撮崝鐘烩偓鐕傜礄閸欘垶鈧?build-arg閿涘绱?
#   PIP_INDEX_URL / PIP_TRUSTED_HOST / NPM_REGISTRY / APT_MIRROR
# =============================================================================

# ---------------------------------------------------------------------------
# 闂冭埖顔?1 閳?閸撳秶顏弸鍕紦閿涘湩eact / TypeScript 閳?src/octop/dashboard閿?
# ---------------------------------------------------------------------------
FROM node:20-slim AS frontend-builder

# 娑?docker/Dockerfile 閻╃鎮撻敍?048 閸?Vite chunk 濞撳弶鐓嬮弮鏈电窗鐟欙箓銆?abort閿涘牓鈧偓閸戣櫣鐖?134閿涘鈧?
ARG NODE_MAX_OLD_SPACE_SIZE=4096
ARG NPM_REGISTRY=
WORKDIR /build/dashboard

COPY dashboard/package.json dashboard/package-lock.json ./
RUN --mount=type=cache,target=/root/.npm \
    if [ -n "$NPM_REGISTRY" ]; then npm config set registry "$NPM_REGISTRY"; fi \
    && npm ci --prefer-offline --no-audit

COPY dashboard/ ./
COPY src/octop/infra/gateway/channels/catalog.json /build/src/octop/infra/gateway/channels/catalog.json

RUN mkdir -p ../src/octop/dashboard
RUN NODE_ENV=production NODE_OPTIONS="--max-old-space-size=${NODE_MAX_OLD_SPACE_SIZE}" npx vite build

# ---------------------------------------------------------------------------
# 闂冭埖顔?2 閳?Python 鏉╂劘顢戦弮?+ 妫板嫭鐎鍝勫缁?+ 閸忋劑鍎撮梽鍕缂佸嫪娆?
# ---------------------------------------------------------------------------
FROM python:3.12-slim AS runtime

LABEL maintainer="TencentCloud"
LABEL org.opencontainers.image.title="Octop"
LABEL org.opencontainers.image.description="Smarter self-hosted AI assistant 閳?multi-user, multi-agent (FnOS build with all addons)."
LABEL org.opencontainers.image.source="https://github.com/TencentCloud/Octop"
LABEL org.opencontainers.image.licenses="MIT"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOME=/data \
    OCTOP_BIND_HOST=0.0.0.0 \
    OCTOP_PORT=8088 \
    OCTOP_LOG_LEVEL=info \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PIP_INDEX_URL=https://mirrors.aliyun.com/pypi/simple \
    PIP_TRUSTED_HOST=mirrors.aliyun.com

ARG APT_MIRROR=

RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,target=/var/lib/apt,sharing=locked \
    if [ -n "$APT_MIRROR" ]; then \
        printf 'Types: deb\nURIs: https://%s/debian\nSuites: trixie trixie-updates\nComponents: main contrib non-free non-free-firmware\n\nTypes: deb\nURIs: https://%s/debian-security\nSuites: trixie-security\nComponents: main contrib non-free non-free-firmware\n' \
            "$APT_MIRROR" "$APT_MIRROR" > /etc/apt/sources.list.d/debian.sources; \
    fi \
    && apt-get update && apt-get install -y --no-install-recommends \
        libffi-dev \
        libgl1 \
        libglib2.0-0 \
        curl \
        git \
        postgresql-client \
        ripgrep \
        dnsutils \
        iputils-ping \
        netcat-openbsd \
        telnet \
    && rm -rf /var/lib/apt/lists/*

# 閹垛偓閼宠棄鎷版稉鎾愁啀 shell 娴兼俺鐨熼悽?node / npm / npx閵嗗倷绮犻崜宥囶伂閺嬪嫬缂撻梼鑸殿唽婢跺秶鏁?Node 20閵?
# Docker 閹风柉绀夋导姘潔瀵偓鏉烆垶鎽奸幒銉礉閸ョ姵顒?npm / npx 閸︺劏绻栭柌灞惧瘻閸樼喕鐭惧鍕櫢瀵ゆ亽鈧?
COPY --from=frontend-builder /usr/local/bin/node /usr/local/bin/node
COPY --from=frontend-builder /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -sf ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
    && ln -sf ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx \
    && node --version && npm --version && npx --version

COPY --from=ghcr.io/astral-sh/uv:0.7 /uv /uvx /bin/

WORKDIR /app

# 娴犲懏鏁煎┃鎰垳閺冭泛褰叉径宥囨暏濮濄倕鐪扮紓鎾崇摠閿涘牏鏁?uv pip 鐎瑰顥婇敍宀勪缉閸?uv.lock 閸愯崵绮ㄩ崘鑼崐閿?
COPY pyproject.toml README.md LICENSE ./
COPY vendor/wheels/ ./vendor/wheels/
COPY src/ ./src/
COPY --from=frontend-builder /build/src/octop/dashboard/ ./src/octop/dashboard/

COPY deploy/docker/docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
COPY deploy/docker/bake-desktop.sh /usr/local/bin/bake-desktop.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh /usr/local/bin/bake-desktop.sh

# 鐎瑰顥婃い鍦窗娑撳酣妾崝鐘电矋娴犺翰鈧咖ull 閸氼偅顢戦棃顫偓浣规拱閸︽澘鎮滈柌蹇撴嫲 OCR閿涘瞼鏁遍崥搴ㄦ桨閻?bake-desktop.sh 鐟佸懎鍙?
# 濡楀矂娼版担鍡曠瑝娴兼艾鎯庨崝銊ｂ偓淇礽te 閸欘亞鏆€ browser extra閵嗕繃V_INDEX_URL 妫ｆ牠鈧妯嬮柌灞肩隘闂€婊冨剼閸旂娀鈧噦绱?
# UV_DEFAULT_INDEX 娣囨繄鏆€ PyPI 娴ｆ粈璐熼崗婊冪俺閵?
# pynput 閸?import 閺冩湹绱版潻鐐村复 X閵嗕咖ull 閻ㄥ嫭妫ゆ径瀛樼€鍝勫涧绾喛顓婚崠鍛嚒鐎瑰顥婇敍灞肩瑝閸旂姾娴囬崥搴ｎ伂閵?
ARG OCTOP_IMAGE_VARIANT=full
RUN --mount=type=cache,target=/root/.cache/uv \
    uv venv /app/.venv \
    && UV_DEFAULT_INDEX=https://pypi.org/simple \
       UV_INDEX_URL=https://mirrors.aliyun.com/pypi/simple \
       UV_INSECURE_HOST=mirrors.aliyun.com \
    && case "$OCTOP_IMAGE_VARIANT" in \
         full|lite) ;; \
         *) echo "OCTOP_IMAGE_VARIANT must be full or lite" >&2; exit 1 ;; \
       esac \
    && apt-get update && apt-get install -y --no-install-recommends build-essential \
    && if [ "$OCTOP_IMAGE_VARIANT" = "lite" ]; then \
         uv pip install --python /app/.venv ".[browser]" \
         && /app/.venv/bin/python -c "import octop"; \
       else \
         uv pip install --python /app/.venv ".[desktop,local-embedding,knowledge-ocr]" \
         && /app/.venv/bin/python -c "import cv2, fastembed, huggingface_hub, mss, rapidocr, onnxruntime, pymupdf; import importlib.util; assert importlib.util.find_spec('pynput')"; \
       fi \
    && if [ "$OCTOP_IMAGE_VARIANT" != "lite" ]; then \
         apt-get update && apt-get install -y --no-install-recommends fonts-noto-cjk; \
       fi \
    && apt-get purge -y --auto-remove build-essential \
    && rm -rf /var/lib/apt/lists/* /tmp/*

# full 閸欘亣顥婂宀勬桨閸栧拑绱濇稉宥呮儙閸?Xvnc閵嗕康ite 閸愭瑦妲戦張顏呭磱缂佹垶顢戦棃銏犳嫲濞村繗顫嶉崳銊ｂ偓?
ARG OCTOP_IMAGE_VARIANT=full
RUN if [ "$OCTOP_IMAGE_VARIANT" = "lite" ]; then \
      mkdir -p /etc/octop \
      && printf '%s\n' '{"desktop": false, "browser": false, "laya": false}' \
        > /etc/octop/bundled-components.json; \
    else \
      bash /usr/local/bin/bake-desktop.sh; \
    fi

ENV PATH="/app/.venv/bin:$PATH" \
    PLAYWRIGHT_BROWSERS_PATH=/root/.cache/ms-playwright

RUN mkdir -p /data/.octop

EXPOSE 8088

HEALTHCHECK --interval=30s --timeout=10s --start-period=120s --retries=3 \
    CMD ["sh", "-c", "curl -f http://localhost:${OCTOP_PORT:-8088}/api/health || exit 1"]

ENTRYPOINT ["docker-entrypoint.sh"]
CMD []
