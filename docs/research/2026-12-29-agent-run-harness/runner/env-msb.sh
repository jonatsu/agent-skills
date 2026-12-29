# shellcheck shell=bash
# Source from $WORK/msb before a Claude run against the stand-in model on port 18765. Every value here is a dummy.
RT_BIN=$(readlink -f "$(command -v claude)")
export RT_BIN RT_NET_ARGS="--net-default deny --net-rule allow@host:tcp:18765"
export RT_ENV="ANTHROPIC_BASE_URL ANTHROPIC_API_KEY DISABLE_AUTOUPDATER \
CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC CLAUDE_CODE_DISABLE_AUTO_MEMORY"
export ANTHROPIC_BASE_URL=http://host.microsandbox.internal:18765 ANTHROPIC_API_KEY=dummy
export DISABLE_AUTOUPDATER=1 CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 CLAUDE_CODE_DISABLE_AUTO_MEMORY=1
