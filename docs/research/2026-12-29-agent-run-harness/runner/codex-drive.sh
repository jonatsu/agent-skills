#!/usr/bin/env bash
# One Codex run with one tool call against the stand-in: codex-drive.sh BASE_URL LAUNCHER...
url=$1; shift
exec "$@" exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox --ephemeral -m gpt-6.2-sol \
  -c model_provider=stand -c "model_providers.stand={name='stand',base_url='${url}/v1',wire_api='responses',env_key='OPENAI_API_KEY'}" \
  -c check_for_update_on_startup=false -c analytics.enabled=false probe < /dev/null
