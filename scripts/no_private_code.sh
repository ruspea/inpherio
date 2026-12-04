#!/bin/sh
# Fails if anything from the private platform lands in this public repo.
# Connector, router, backend, signing and admin code stay private (Russ, 2026-12-04).
set -e
bad=$(git ls-files | grep -E -i '(^|/)(connector|inpherio_connector|router|scheduler|backend|admin|ha_|signing|keys?)(/|_|\.|$)|\.(pem|key)$|Cargo\.toml$' || true)
words=$(git grep -l -i -E 'tunnel_token|connector_key|ed25519 private|spend_hold|node_allowlist|SECRET_KEY=' -- . ':!scripts/no_private_code.sh' || true)
if [ -n "$bad$words" ]; then
  echo "Private platform code or secrets must not be in this repo:"; echo "$bad"; echo "$words"; exit 1
fi
echo "OK: no private platform code"
