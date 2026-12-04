#!/bin/sh
# Write API keys supplied as environment variables into the files the lab's code reads, so the same code runs on a
# machine where keys come from the environment (Claude Code cloud environments, CI) instead of files.
#
#   OPENALEX_API_KEY   -> ~/.config/openalex/api_key
#   AT_API_KEY         -> ~/.config/at/key            (Auckland Transport; quota shared with the owner's public map)
#   ESNZ_API_KEY       -> ~/.config/esnz/key
#   ESNZ_CUSTOMER_ID   -> ~/.config/esnz/customer_id
#   HIRDS_API_KEY      -> ~/.config/niwa-hirds/key
#   ELSEVIER_API_KEY   -> ~/.config/elsevier/api_key  (entitlement is by University network, so may fail elsewhere)
#   HF_TOKEN           -> ~/.config/hf/token          (Hugging Face libraries also read HF_TOKEN directly)
#   GRB_WLSACCESSID, GRB_WLSSECRET, GRB_LICENSEID -> ~/gurobi.lic (Gurobi WLS licence; all three needed)
#
# Unset or empty variables are skipped, and a file is rewritten only when its value differs. Files are mode 600 in
# directories of mode 700. Prints which files it wrote, never a value. Safe to run at every session start.
umask 077

put() { # VAR FILE
  eval "v=\${$1:-}"
  [ -n "$v" ] || return 0
  d=$(dirname "$2")
  mkdir -p "$d" && chmod 700 "$d"
  if [ ! -f "$2" ] || [ "$(cat "$2")" != "$v" ]; then
    printf '%s\n' "$v" > "$2" && chmod 600 "$2" && echo "keys_from_env: wrote $2 from \$$1"
  fi
}

put OPENALEX_API_KEY "$HOME/.config/openalex/api_key"
put AT_API_KEY       "$HOME/.config/at/key"
put ESNZ_API_KEY     "$HOME/.config/esnz/key"
put ESNZ_CUSTOMER_ID "$HOME/.config/esnz/customer_id"
put HIRDS_API_KEY    "$HOME/.config/niwa-hirds/key"
put ELSEVIER_API_KEY "$HOME/.config/elsevier/api_key"
put HF_TOKEN         "$HOME/.config/hf/token"

if [ -n "${GRB_WLSACCESSID:-}" ] && [ -n "${GRB_WLSSECRET:-}" ] && [ -n "${GRB_LICENSEID:-}" ]; then
  lic=$(printf 'WLSACCESSID=%s\nWLSSECRET=%s\nLICENSEID=%s' "$GRB_WLSACCESSID" "$GRB_WLSSECRET" "$GRB_LICENSEID")
  if [ ! -f "$HOME/gurobi.lic" ] || [ "$(cat "$HOME/gurobi.lic")" != "$lic" ]; then
    printf '%s\n' "$lic" > "$HOME/gurobi.lic" && chmod 600 "$HOME/gurobi.lic" && echo "keys_from_env: wrote ~/gurobi.lic"
  fi
fi
exit 0
