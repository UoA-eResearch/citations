#!/bin/sh
# Pre-commit secret check for this public repository. Run from the repo root after `git add`, before `git commit`.
# Prints the number of staged lines that look like a secret; it must print 0.
#
# Key values are never written on a command line: each key file is matched with `grep -F -f FILE`. The key files live
# outside the repository (one per service under ~/.config/); a missing file is skipped. Add a line for every new key.
# The Auckland Transport key is exempt only inside .github/workflows/at-gtfsrt-collector.yml: it is already public in
# UoA-eResearch/AT_realtime, and the owner approved putting it there (2026-12-02). It stays out of everything else.
G=/usr/bin/grep   # plain grep: in some shells `grep` is a function or alias with different syntax
self=":!research-lab/tools/secret_check.sh"   # this file names the patterns, not any key
d=$(git diff --cached -- . "$self" ":!.github/workflows/at-gtfsrt-collector.yml")
d_all=$(git diff --cached -- . "$self")
n=$(printf "%s" "$d_all" | $G -cE "ghp_|github_pat_|gho_|hf_[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY|AGE-SECRET-KEY-")
for f in ~/.config/openalex/api_key ~/.config/at/key ~/.config/esnz/key ~/.config/esnz/customer_id \
         ~/.config/niwa-hirds/key ~/.config/elsevier/api_key ~/.config/hf/token; do
  if [ "$f" = ~/.config/at/key ]; then src="$d"; else src="$d_all"; fi
  [ -s "$f" ] && n=$((n + $(printf '%s' "$src" | $G -cF -f "$f")))
done
# Gurobi licence values (WLSACCESSID / WLSSECRET / LICENSEID), not the whole lines
t=$(mktemp); trap 'rm -f "$t"' EXIT
if [ -s ~/gurobi.lic ]; then
  awk -F= '!/^#/ && NF > 1 {print $2}' ~/gurobi.lic > "$t"
  [ -s "$t" ] && n=$((n + $(printf '%s' "$d_all" | $G -cF -f "$t")))
fi
# Keys supplied as environment variables (cloud sessions; see keys_from_env.sh), matched through a temp file
for v in OPENALEX_API_KEY AT_API_KEY ESNZ_API_KEY ESNZ_CUSTOMER_ID HIRDS_API_KEY ELSEVIER_API_KEY HF_TOKEN \
         GRB_WLSACCESSID GRB_WLSSECRET GRB_LICENSEID; do
  eval "val=\${$v:-}"
  [ -n "$val" ] || continue
  printf '%s\n' "$val" > "$t"
  if [ "$v" = AT_API_KEY ]; then src="$d"; else src="$d_all"; fi
  n=$((n + $(printf '%s' "$src" | $G -cF -f "$t")))
done
echo "$n"
