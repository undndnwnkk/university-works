#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

N=${1:-31}
PREFIX=${2:-}
CORE=4

mkdir -p data out results
chattr +C data 2> /dev/null || true

python3 util/graphgen.py -s 10M --seed 427 --topology chain -b 0.5 --min-step-pages 2 -o data/graph-rand.bin
python3 util/graphgen.py -s 10M --seed 427 --topology sequential -o data/graph-seq.bin

clang -o out/graph_traverse src/graph_traverse.c
clang -o out/graph_traverse_mmap src/graph_traverse_mmap.c

measure() {
    local prog=$1 iter=$2 out=results/$PREFIX$3.csv
    echo "run,graph,prog,flags,iter,core,wall_s,user_s,sys_s,vol_ctx,invol_ctx,minflt,majflt" > "$out"
    for i in $(seq 1 "$N"); do
        if (( i % 2 )); then order="seq rand"; else order="rand seq"; fi
        for g in $order; do
            /usr/bin/time -a -o "$out" \
                -f "$i,$g,$prog,--no-cache,$iter,$CORE,%e,%U,%S,%w,%c,%R,%F" \
                taskset -c "$CORE" "./out/$prog" --no-cache "$iter" "data/graph-$g.bin" 2> /dev/null
        done
    done
}

{ date; uptime; top -bn1 | head -15; } > "results/${PREFIX}before.txt"
measure graph_traverse 1 lseek
measure graph_traverse_mmap 1000 mmap
{ date; uptime; top -bn1 | head -15; } > "results/${PREFIX}after.txt"
