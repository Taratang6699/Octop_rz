# syntax=docker/dockerfile:1
# =============================================================================
# Octop 閳?婢舵岸妯佸▓?Docker 閺嬪嫬缂?
#
# 闂冭埖顔?1: 閺嬪嫬缂?React/TypeScript 閸撳秶顏?
# 闂冭埖顔?2: Python 鏉╂劘顢戦弮?+ 妫板嫭鐎鍝勫缁?
#
# 閻劍纭堕敍鍫濇躬娴犳挸绨遍弽鍦窗瑜版洘澧界悰宀嬬礉閺嬪嫬缂撴稉濠佺瑓閺傚洣璐熼弽鍦窗瑜版洩绱?
#   docker build -f deploy/docker/Dockerfile -t octop:latest .
#   docker run -d -p 8088:8088 --shm-size=1g -v octop-data:/data/.octop -e HOME=/data octop:latest
#
# --shm-size=1g 閺勵垰鎯庨悽銊ㄧ箼缁嬪顢戦棃銏″韫囧懘娓堕惃鍕┾偓渚眔cker 姒涙顓?/dev/shm 閸欘亝婀?64MB閿涘vnc 娴兼俺鎹ｆ稉宥嗘降閵?
# compose 閺傚洣娆㈤柌灞藉嚒缂佸繐鍟撴禍?shm_size: 1gb閵?
#
# 閸ヨ棄鍞撮崝鐘烩偓鐕傜礄閸欘垶鈧绱濋棁鈧?BuildKit閿涘畳eploy/docker/docker_build.sh 姒涙顓诲鎻掔磻閸氼垽绱?
#   PIP_INDEX_URL=https://mirrors.cloud.tencent.com/pypi/simple \
#   PIP_TRUSTED_HOST=mirrors.cloud.tencent.com \
#   NPM_REGISTRY=https://mirrors.cloud.tencent.com/npm/ \
#   APT_MIRROR=mirrors.cloud.tencent.com \
#   bash deploy/docker/docker_build.sh
#
# 閹存牜娲块幒銉ょ炊 build-arg:
#   docker build \
#     -f deploy/docker/Dockerfile \
#     --build-arg PIP_INDEX_URL=https://mirrors.cloud.tencent.com/pypi/simple \
#     --build-arg PIP_TRUSTED_HOST=mirrors.cloud.tencent.com \
#     --build-arg NPM_REGISTRY=https://mirrors.cloud.tencent.com/npm/ \
#     --build-arg APT_MIRROR=mirrors.cloud.tencent.com \
#     -t octop:latest .
#
# 閸愬懎鐡ㄦ稉宥堝喕 4GB 閻ㄥ嫭鐎鐑樻簚閸欘垯浜掓潻钘夊 --build-arg NODE_MAX_OLD_SPACE_SIZE=1024
# 閿涘牓绮拋?4096閿涘苯褰ч弰顖欑瑐闂勬劧绱濇稉宥勭窗妫板嫬宕伴敍澶堚偓?
#
# 閹存牔濞囬悽?Compose:
#   docker compose -f deploy/docker/docker-compose.yml up -d
#
# 姒涙顓?OCTOP_IMAGE_VARIANT=full閿涙俺娅勯幏鐔割攽闂堫潿鈧胶閮寸紒鐔哥セ鐟欏牆娅掗妴浣规拱閸︽澘鎮滈柌蹇撴嫲 OCR 闁棄婀梹婊冨剼闁插矉绱?
# 濡楀矂娼版稉宥勭窗閸氼垰濮╅敍宀€鏁ら幋宄版躬閹貉冨煑閸欐壆鈥樼拋銈呮倵閹靛秴鎯庨悽銊ｂ偓鍌涱攽闂堛垹鐣ㄧ憗鍛嚒缂佸繐鐢稉?Chromium閿涘奔绗夐崘宥呭綗娑?
# Playwright 濞村繗顫嶉崳銊ｂ偓淇礽te 閸樼粯甯€鏉╂瑤绨洪柌宥勭贩鐠ф牭绱濋梹婊冨剼閺囨潙鐨敍灞藉絺鐢啯鐖ｇ粵鐐Ц :<version>-lite閵?
# 鏉╂劘顢戦弮璺虹敨 Node.js 20閿涘潱ode / npm / npx閿涘绱濇笟娑楃贩鐠?Node 閻ㄥ嫭濡ч懗鎴掑▏閻劊鈧?
# 閸欙箒顥婄純鎴犵捕閹恒垺绁村銉ュ徔閿涙ing閵嗕苟c閵嗕辜elnet閿涘奔浜掗崣?dnsutils閿涘潐ig / nslookup / host閿涘鈧?
# Laya 娑撳秵澧︽潻娑㈡殔閸嶅骏绱癈PU 閻?PyTorch 閸旂姴顦跨拠顓♀枅濡偓閺屻儳鍋ｆ径褏瀹崇憰?4 GB 绾句胶娲忛妴浣哄 2 GB 閸愬懎鐡ㄩ妴?
# =============================================================================

# ---------------------------------------------------------------------------
# 闂冭埖顔?1 閳?閸撳秶顏弸鍕紦
# ---------------------------------------------------------------------------
FROM node:20-slim AS frontend-builder

ARG NPM_REGISTRY=
# Vite 閻㈢喍楠囬幍鎾冲瘶閸?rendering chunks 閺冭泛鍢查崐鍏煎复鏉?2GB閵?048 娴兼艾婀?GC 閸樺濮忔稉瀣╀簰
# 闁偓閸戣櫣鐖?134閿涘湸8 heap out of memory閿涘鑵戝顫礉閸氬奔绔村▎锛勭叐闂冪敻鍣烽張澶屾畱閺嬭埖鐎潻鍥モ偓浣规箒閻ㄥ嫪绗夋潻鍥モ偓?
# 4096 娑?`make build-frontend`閵嗕公nos-build-fpk 娑撯偓閼锋番鈧倽绻栭弰顖欑瑐闂勬劧绱濇稉宥勭窗妫板嫬宕伴妴?
# 閸愬懎鐡ㄦ稉宥堝喕 4GB 閻ㄥ嫭婧€閸ｃ劎鏁?--build-arg NODE_MAX_OLD_SPACE_SIZE=1024 鐠嬪啩缍嗛妴?
ARG NODE_MAX_OLD_SPACE_SIZE=4096
WORKDIR /build/dashboard

COPY dashboard/package.json dashboard/package-lock.json ./
RUN --mount=type=cache,target=/root/.npm,sharing=locked \
    set -eu; \
    if [ -n "$NPM_REGISTRY" ]; then npm config set registry "$NPM_REGISTRY"; fi; \
    npm ci --no-audit \
    || { echo "npm ci failed 閳?retrying clean"; rm -rf node_modules; npm ci --no-audit; }; \
    test -x node_modules/.bin/vite

COPY dashboard/ ./
COPY src/octop/infra/gateway/channels/catalog.json /build/src/octop/infra/gateway/channels/catalog.json

RUN mkdir -p ../src/octop/dashboard

# 闂€婊冨剼閺嬪嫬缂撶捄瀹犵箖鐎瑰本鏆?tsc閿涙稓鏁撴禍褎澧﹂崠鍛暠 vite/esbuild 鐎瑰本鍨氶敍鍫滃▏閻?lockfile 娑擃厾娈?vite閿涘奔绗夐悽?npx閿?
RUN NODE_ENV=production NODE_OPTIONS="--max-old-space-size=${NODE_MAX_OLD_SPACE_SIZE}" npm run build:docker


# ---------------------------------------------------------------------------
# 闂冭埖顔?2 閳?Python 鏉╂劘顢戦弮?
# ---------------------------------------------------------------------------
FROM python:3.12-slim AS runtime

LABEL maintainer="OrcaKit Team"
LABEL org.opencontainers.image.title="Octop"
LABEL org.opencontainers.image.description="Smarter self-hosted AI assistant 閳?multi-user, multi-agent."
LABEL org.opencontainers.image.source="https://github.com/TencentCloud/orca"
LABEL org.opencontainers.image.licenses="MIT"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOME=/data \
    OCTOP_BIND_HOST=0.0.0.0 \
    OCTOP_PORT=8088 \
    OCTOP_LOG_LEVEL=info \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

ARG PIP_INDEX_URL=
ARG PIP_TRUSTED_HOST=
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
        openssh-client \
        postgresql-client \
        ripgrep \
        sshpass \
        unzip \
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

# 閸忓牆鐣ㄧ憗鍛存敚鐎规矮绶风挧鏍电礉娴犲懏鏁煎┃鎰垳閺冭泛褰叉径宥囨暏濮濄倕鐪扮紓鎾崇摠閵?
# full閿涙碍顢戦棃顫偓浣规拱閸︽澘鎮滈柌蹇嬧偓涓盋R閵嗕康ite閿涙艾褰ч悾娆掔箥鐞涘本澧嶉棁鈧惃?browser extra閵?
ARG OCTOP_IMAGE_VARIANT=full
COPY pyproject.toml uv.lock README.md LICENSE ./
COPY vendor/wheels/ ./vendor/wheels/
RUN --mount=type=cache,target=/root/.cache/uv \
    if [ -n "$PIP_INDEX_URL" ]; then \
        export UV_INDEX_URL="$PIP_INDEX_URL"; \
        if [ -n "$PIP_TRUSTED_HOST" ]; then export UV_INSECURE_HOST="$PIP_TRUSTED_HOST"; fi; \
    fi \
    && case "$OCTOP_IMAGE_VARIANT" in \
         full|lite) ;; \
         *) echo "OCTOP_IMAGE_VARIANT must be full or lite" >&2; exit 1 ;; \
       esac \
    && apt-get update && apt-get install -y --no-install-recommends build-essential \
    && if [ "$OCTOP_IMAGE_VARIANT" = "lite" ]; then \
         uv sync --frozen --no-install-project --no-dev --extra browser; \
       else \
         uv sync --frozen --no-install-project --no-dev \
           --extra browser --extra desktop --extra local-embedding --extra knowledge-ocr; \
       fi \
    && apt-get purge -y --auto-remove build-essential \
    && rm -rf /var/lib/apt/lists/*

ENV PATH="/app/.venv/bin:$PATH" \
    PLAYWRIGHT_BROWSERS_PATH=/root/.cache/ms-playwright

COPY src/ ./src/
COPY --from=frontend-builder /build/src/octop/dashboard/ ./src/octop/dashboard/

COPY .env.example ./
COPY deploy/docker/docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
COPY deploy/docker/bake-desktop.sh /usr/local/bin/bake-desktop.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh /usr/local/bin/bake-desktop.sh

# pynput 閸?import 閺冩湹绱版潻鐐村复 X閵嗕咖ull 閻ㄥ嫭妫ゆ径瀛樼€鍝勫涧绾喛顓婚崠鍛嚒鐎瑰顥婇敍灞肩瑝閸旂姾娴囬崥搴ｎ伂閵?
ARG OCTOP_IMAGE_VARIANT=full
ARG PLAYWRIGHT_DOWNLOAD_HOST=https://cdn.npmmirror.com/binaries/playwright
RUN --mount=type=cache,target=/root/.cache/uv \
    if [ -n "$PIP_INDEX_URL" ]; then \
        export UV_INDEX_URL="$PIP_INDEX_URL"; \
        if [ -n "$PIP_TRUSTED_HOST" ]; then export UV_INSECURE_HOST="$PIP_TRUSTED_HOST"; fi; \
    fi \
    && if [ "$OCTOP_IMAGE_VARIANT" = "lite" ]; then \
         uv sync --frozen --no-dev --extra browser \
         && PLAYWRIGHT_DOWNLOAD_HOST="$PLAYWRIGHT_DOWNLOAD_HOST" \
            .venv/bin/python -m playwright install --with-deps chromium \
         && .venv/bin/python -c "import subprocess; from octop_browser.cdp.launcher import find_chrome; chrome = find_chrome(); assert chrome, 'Playwright Chromium was not found'; subprocess.run([chrome, '--version'], check=True, stdout=subprocess.DEVNULL)" \
         && .venv/bin/python -c "import octop"; \
       else \
         uv sync --frozen --no-dev \
           --extra browser --extra desktop --extra local-embedding --extra knowledge-ocr \
         && .venv/bin/python -c "import cv2, fastembed, huggingface_hub, mss, rapidocr, onnxruntime, pymupdf; import importlib.util; assert importlib.util.find_spec('pynput')" \
         && apt-get update && apt-get install -y --no-install-recommends fonts-noto-cjk; \
       fi \
    && .venv/bin/python -c "import cubesandbox; from octop_harness.backends.cube_sandbox import CubeSandbox" \
    && if dpkg -s build-essential >/dev/null 2>&1; then \
         # 娓氭繆绂嗙仦鍌氬嚒閸楀憡甯€缂傛牞鐦ч崳銊ｂ偓淇礽te 濞屸剝婀?apt 閸掓銆冮敍灞炬弓鐎瑰顥婄亸杈儲鏉╁洢鈧?
         apt-get purge -y --auto-remove build-essential; \
       fi \
    && rm -rf /var/lib/apt/lists/* /tmp/*

# full 閸欘亣顥婂宀勬桨閸栧拑绱濇稉宥呮儙閸?Xvnc閵嗕康ite 閸愭瑦妲戦張顏呭磱缂佹垶顢戦棃銏犳嫲濞村繗顫嶉崳銊ｂ偓?
# full 閸氬本妞傜憗鍛暩閼存垶鎼烽幒褑绻嶇悰灞炬閿涘潵pen-computer-use閿涘绱濇稉鎾愁啀閸欘垰婀€电鐦介柌灞炬惙娴ｆ粏绻欑粙瀣攽闂堫潿鈧?
ARG OCTOP_IMAGE_VARIANT=full
ARG NPM_REGISTRY=
RUN if [ "$OCTOP_IMAGE_VARIANT" = "lite" ]; then \
      mkdir -p /etc/octop \
      && printf '%s\n' '{"desktop": false, "browser": true, "laya": false}' \
        > /etc/octop/bundled-components.json; \
    else \
      bash /usr/local/bin/bake-desktop.sh; \
    fi

RUN mkdir -p /data/.octop

EXPOSE 8088

HEALTHCHECK --interval=30s --timeout=10s --start-period=90s --retries=3 \
    CMD ["sh", "-c", "curl -f http://localhost:${OCTOP_PORT:-8088}/api/health || exit 1"]

ENTRYPOINT ["docker-entrypoint.sh"]
CMD []
