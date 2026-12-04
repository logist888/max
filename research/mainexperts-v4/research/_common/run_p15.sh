#!/bin/bash
# Полный прогон P15 по собственным скриптам точки (правила и адъюдикация P15). Использование: run_p15.sh DB WORK
set -e
DB=$1; W=$2/P15; R=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p $W/data $W/rel $W/out
python3 $R/P15/study.py $DB $W/data
python3 $R/P15/review.py $W/data/queries_pending.csv $W/review_labels.csv
python3 $R/_common/landings.py $W
python3 $R/_common/landings.py $W --queue --per-domain 3
python3 $R/_common/capture.py $W --prefix P15 --concurrency 3
rm -rf $W/rel; mkdir -p $W/rel
python3 $R/P15/assemble.py $W $W/rel
python3 $R/_common/deliver.py $W/rel $W/out --point $R/P15/point.json
rm -rf $W/interactive; cp -r $R/P15/interactive $W/interactive
python3 $W/interactive/build.py $W/rel $W/out/mainexperts-p15-interactive.html
rm -rf $W/method; mkdir -p $W/method; mkdir -p $W/method/common; cp $R/P15/*.py $R/P15/rules.tsv $R/P15/point.json $W/method/; cp $R/_common/*.py $R/_common/report-style.css $W/method/common/; cp -r $W/interactive $W/method/interactive
python3 $R/_common/finish.py P15 $W/rel $W/out --method $W/method
