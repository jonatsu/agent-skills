# shellcheck shell=bash
# Source from $WORK/podman before a Claude run against the stand-in model. Every value here is a dummy.
# proxy.py also listens on port 8080 and replaces the credential: http://runner-test-proxy:8080 reaches it.
RT_BIN=$(readlink -f "$(command -v claude)")
export RT_BIN RT_NET=runner-test-int
export RT_ENV="ANTHROPIC_BASE_URL ANTHROPIC_API_KEY HTTP_PROXY HTTPS_PROXY DISABLE_AUTOUPDATER \
CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC CLAUDE_CODE_DISABLE_AUTO_MEMORY"
export ANTHROPIC_BASE_URL=http://runner-test-model:8000 ANTHROPIC_API_KEY=dummy
export HTTP_PROXY=http://runner-test-proxy:3128 HTTPS_PROXY=http://runner-test-proxy:3128
export DISABLE_AUTOUPDATER=1 CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 CLAUDE_CODE_DISABLE_AUTO_MEMORY=1
