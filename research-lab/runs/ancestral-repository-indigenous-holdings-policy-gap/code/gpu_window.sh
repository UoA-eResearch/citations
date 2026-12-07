#!/bin/bash
# One GPU window (plan section 7): stop the owner's vllm container, serve Qwen3-32B-AWQ (weights from the PLOS
# inclusivity run, mounted read-only), run CMD, then restore. Never run while another study's window is open.
#   nohup code/gpu_window.sh "<command>" MAX_MINUTES > logs/gpu_window_<tag>.log 2>&1 &
RUN="$(cd "$(dirname "$0")/.." && pwd)"
MODELS="$RUN/../ancestral-plos-inclusivity-indigenous-reporting/data/models"
CMD="$1"; MAXMIN="${2:-240}"
cd "$RUN" || exit 1
if docker ps --format '{{.Names}}' | grep -qx plos-cls; then echo "PLOS window still open; not starting"; exit 1; fi
was_running=$(docker inspect -f '{{.State.Running}}' vllm 2>/dev/null)
restore() {
  docker stop repo-cls >/dev/null 2>&1
  if [ "$was_running" = "true" ]; then docker start vllm >/dev/null && echo "owner's vllm restarted $(date '+%F %T')"; fi
}
trap restore EXIT INT TERM
echo "window start $(date '+%F %T'); owner's vllm running: $was_running"
if [ "$was_running" = "true" ]; then docker stop vllm >/dev/null && echo "owner's vllm stopped $(date '+%F %T')"; fi
docker run --rm -d --gpus all --name repo-cls -v "$MODELS:/models:ro" -p 127.0.0.1:8004:8000 \
  vllm/vllm-openai:v0.33.0 --model /models/Qwen3-32B-AWQ --served-model-name qwen3-32b-awq \
  --max-model-len 32768 --max-num-batched-tokens 8192 --gpu-memory-utilization 0.90 --max-num-seqs 64 --seed 0 || exit 1
for i in $(seq 1 120); do
  if curl -sf http://127.0.0.1:8004/v1/models >/dev/null; then echo "server up $(date '+%F %T')"; break; fi
  if ! docker ps --format '{{.Names}}' | grep -qx repo-cls; then echo "server container exited"; exit 1; fi
  sleep 10
done
curl -sf http://127.0.0.1:8004/v1/models >/dev/null || { echo "server not up after 20 min"; docker logs --tail 30 repo-cls; exit 1; }
timeout "${MAXMIN}m" bash -c "$CMD"; rc=$?
echo "command exit $rc $(date '+%F %T')"
docker logs --tail 5 repo-cls 2>&1 | tail -5
exit $rc
