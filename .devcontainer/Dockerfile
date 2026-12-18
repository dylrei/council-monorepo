# The Council devcontainer image (AUTO 0.3.0). Built from the repository root by `make start`,
# through `.devcontainer/compose.local.yaml` (rendered by `make setup`). The base image is pinned by
# tag and digest, and every tool by exact version (R4).
FROM python:3.14-slim-trixie@sha256:03d49e06b761277805c529646a538515c22d7b1e2240fc62b704b0e027a2ae2e

ARG CLAUDE_CODE_VERSION=2.1.352
ARG UV_VERSION=0.13.17
ARG GH_VERSION=2.108.0

# No sudo is installed (R6).
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates curl dnsutils git iproute2 ipset iptables make procps vim \
 && rm -rf /var/lib/apt/lists/*

# PyCharm over SSH: sshd and the libraries JetBrains' remote-dev backend loads. sshd is never run as
# a service and listens on no port: each connection is `sshd -i` as `council`, over `docker exec`
# (council-sshd). The package's own host keys are removed; council-sshd makes its own.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      openssh-server fontconfig libfreetype6 libxext6 libxi6 libxrender1 libxtst6 \
 && rm -f /etc/ssh/ssh_host_* \
 && rm -rf /var/lib/apt/lists/*

RUN arch="$(dpkg --print-architecture)" \
 && curl -fsSL "https://github.com/cli/cli/releases/download/v${GH_VERSION}/gh_${GH_VERSION}_linux_${arch}.tar.gz" \
    | tar -xz -C /tmp \
 && install -m 0755 "/tmp/gh_${GH_VERSION}_linux_${arch}/bin/gh" /usr/local/bin/gh \
 && rm -rf /tmp/gh_*

RUN pip install --no-cache-dir "uv==${UV_VERSION}"

# The non-root user every session and shell runs as (R6). The clone and Claude login folders exist
# in the image, owned by `council`, so the named volumes mounted there start out owned by it.
RUN useradd --create-home --shell /bin/bash council \
 && mkdir -p /workspace/council-monorepo /home/council/.claude /home/council/.cache/council \
      /home/council/.cache/JetBrains \
 && chown -R council:council /workspace /home/council

USER council
ENV PATH=/home/council/.local/bin:$PATH
RUN curl -fsSL https://claude.ai/install.sh | bash -s ${CLAUDE_CODE_VERSION}
USER root

# Claude Code keeps its login and settings in the login volume, and does not update itself; uv
# uses the image's Python and does not download another.
ENV CLAUDE_CONFIG_DIR=/home/council/.claude \
    DISABLE_AUTOUPDATER=1 \
    UV_PYTHON_DOWNLOADS=never

# The App's credential helper, in the image's system git config (R12).
RUN pip install --no-cache-dir "pyjwt[crypto]==2.15.1" "pyyaml==6.0.4"
COPY --chmod=0755 scripts/github_app_token.py /usr/local/lib/council/scripts/github_app_token.py
COPY .devcontainer/gitconfig /etc/gitconfig

# The image's managed settings (R15): sessions run without permission prompts and without
# Claude Code's sandbox, behind the firewall, and cannot push to main or force-push. Root's, so
# `council` cannot change them.
COPY .devcontainer/managed-settings.json /etc/claude-code/managed-settings.json

# The firewall and its allowlist are root's; `council` can read but not change them (R6, R7).
COPY .devcontainer/allowlist.txt /etc/council/allowlist.txt
COPY --chmod=0755 .devcontainer/init-firewall.sh /usr/local/sbin/init-firewall.sh
COPY --chmod=0755 .devcontainer/keep-running.sh /usr/local/sbin/keep-running.sh
COPY .devcontainer/refresh_hosts.py /usr/local/lib/council/refresh_hosts.py
COPY --chmod=0755 .devcontainer/entrypoint.sh /usr/local/sbin/entrypoint.sh

# The Task commands run from the image, never from a clone (AUTO 0.4.0 R12): clones are on different
# branches, and several versions of the code on one database would conflict. The Task database and
# the Task clones are on volumes, which start out owned by `council` as these folders are.
COPY src/council_monorepo/*.py /usr/local/lib/python3.14/site-packages/council_monorepo/
RUN for command in council-task:council_task council-task-session:task_session \
      council-dispatch:dispatch; do \
      printf '#!/bin/sh\nexec /usr/local/bin/python3 -I -m council_monorepo.%s "$@"\n' \
        "${command#*:}" > "/usr/local/bin/${command%%:*}" \
      && chmod 0755 "/usr/local/bin/${command%%:*}" || exit 1; \
    done \
 && mkdir -p /var/lib/council/tasks /var/lib/council/task-clones \
 && chown -R council:council /var/lib/council

# PyCharm's SSH entry point, root's so `council` cannot change it.
COPY --chmod=0644 .devcontainer/sshd_config /etc/council/sshd_config
COPY --chmod=0755 .devcontainer/council-sshd /usr/local/bin/council-sshd

WORKDIR /workspace/council-monorepo
ENTRYPOINT ["/usr/local/sbin/entrypoint.sh"]
