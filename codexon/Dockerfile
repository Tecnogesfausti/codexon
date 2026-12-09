FROM ghcr.io/astral-sh/uv:0.13.13 AS uv_runtime

FROM node:26.14.0-bookworm-slim AS node_runtime

FROM ghcr.io/home-assistant/amd64-base-debian:bookworm

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

ARG BUILD_ARCH=amd64
ARG BUILD_VERSION=0.3.28
ARG NPM_VERSION="12.2.3"
ARG CODEX_NPM_PACKAGE="@openai/codex@0.174.0"
ARG OPENCODE_NPM_PACKAGE="opencode-ai@1.19.6"
ARG MCP_FILESYSTEM_NPM_PACKAGE="@modelcontextprotocol/server-filesystem@2.4.2"
ARG MCP_MEMORY_NPM_PACKAGE="@modelcontextprotocol/server-memory@2.2.3"
ARG ESPHOME_PIP_PACKAGE="esphome==2026.11.2"

LABEL \
  io.hass.name="Codexon" \
  io.hass.description="Codex CLI agent with broad Home Assistant Supervisor access" \
  io.hass.version="${BUILD_VERSION}" \
  io.hass.type="app" \
  io.hass.arch="${BUILD_ARCH}"

ENV \
  LANG=C.UTF-8 \
  LC_ALL=C.UTF-8 \
  NODE_ENV=production \
  CODEX_HOME=/data/codex \
  UV_PYTHON_INSTALL_DIR=/opt/uv-python \
  PLATFORMIO_CORE_DIR=/data/codex/platformio \
  PLATFORMIO_PACKAGES_DIR=/data/codex/platformio/packages

RUN apt-get update \
  && apt-get install -y --no-install-recommends \
    bash \
    bubblewrap \
    ca-certificates \
    curl \
    ffmpeg \
    fonts-dejavu-core \
    fonts-liberation \
    git \
    gh \
    ghostscript \
    jq \
    less \
    libatomic1 \
    nano \
    nginx \
    openssh-server \
    pandoc \
    poppler-utils \
    python3 \
    python3-pip \
    python3-venv \
    qpdf \
    ripgrep \
    rsync \
    shellcheck \
    sudo \
    texlive-lang-spanish \
    texlive-latex-base \
    texlive-latex-recommended \
    tmux \
    unzip \
    util-linux \
    vim-tiny \
    wkhtmltopdf \
    xauth \
    xvfb \
    yq \
  && apt-get clean \
  && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

COPY --from=uv_runtime /uv /usr/local/bin/uv
COPY --from=node_runtime /usr/local/bin/node /usr/local/bin/node
COPY --from=node_runtime /usr/local/lib/node_modules /usr/local/lib/node_modules
COPY whatsapp-core/ /opt/codexon/whatsapp-core/
COPY codexon/ /opt/codexon-src/

RUN ln -sf ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
  && ln -sf ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx \
  && npm install -g "npm@${NPM_VERSION}" \
  && npm install --allow-git=all --omit=dev --prefix /opt/codexon/whatsapp-core \
  && npm install -g --allow-scripts=opencode-ai "${CODEX_NPM_PACKAGE}" "${OPENCODE_NPM_PACKAGE}" \
  && npm install -g "${MCP_FILESYSTEM_NPM_PACKAGE}" "${MCP_MEMORY_NPM_PACKAGE}" \
  && node --version \
  && npm --version \
  && codex --version \
  && opencode --version \
  && uv venv --python 3.13 --seed /opt/esphome \
  && /opt/esphome/bin/pip install --no-cache-dir --upgrade pip wheel \
  && /opt/esphome/bin/pip install --no-cache-dir "${ESPHOME_PIP_PACKAGE}" \
  && /opt/esphome/bin/python --version \
  && /opt/esphome/bin/esphome version \
  && ln -sf /opt/esphome/bin/esphome /usr/local/bin/esphome \
  && python3 -m venv /opt/codexon \
  && /opt/codexon/bin/pip install --no-cache-dir --upgrade pip wheel \
  && /opt/codexon/bin/pip install --no-cache-dir -r /opt/codexon-src/requirements.txt \
  && mkdir -p /opt/codexon/app \
  && rsync -a --delete /opt/codexon-src/ /opt/codexon/app/ \
  && rm -rf /opt/codexon-src \
  && case "${BUILD_ARCH}" in \
      amd64) TTYD_ARCH="x86_64" ;; \
      aarch64) TTYD_ARCH="aarch64" ;; \
      *) echo "Unsupported ttyd architecture: ${BUILD_ARCH}" >&2; exit 1 ;; \
    esac \
  && curl -fsSL "https://github.com/tsl0922/ttyd/releases/download/1.7.7/ttyd.${TTYD_ARCH}" -o /usr/local/bin/ttyd \
  && chmod +x /usr/local/bin/ttyd \
  && rm -rf /tmp/* /var/tmp/*

COPY rootfs/ /
RUN chmod +x \
  /usr/local/bin/codexon-entrypoint \
  /usr/local/bin/codexon-shell \
  /usr/local/bin/codex-login-chatgpt \
  /usr/local/bin/esphome-version-check \
  /usr/local/bin/ha-api \
  /usr/local/bin/ha-call-service \
  /usr/local/bin/ha-services \
  /usr/local/bin/ha-states \
  /usr/local/bin/host-shell \
  /usr/local/bin/html-to-pdf \
  /usr/local/bin/web-terminal.sh \
  /usr/local/bin/supervisor-api \
  /usr/local/bin/codexon-console \
  /usr/local/bin/codexon-chat \
  /usr/local/bin/codexon-teach \
  /etc/profile.d/codexon-welcome.sh

# host_pid shares the host PID namespace: inherited /init (S6) cannot be PID 1.
# The entrypoint starts the services and execs nginx in the foreground.
ENTRYPOINT ["/usr/local/bin/codexon-entrypoint"]
CMD []
