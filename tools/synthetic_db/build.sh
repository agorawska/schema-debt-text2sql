#!/usr/bin/env bash
# Start a disposable Percona 5.7 container, generate the synthetic database,
# validate it against the study logs and write a compressed dump.
# Never point this script at the production snapshot container.
set -euo pipefail
cd "$(dirname "$0")/../.."  # repository root
NAME=${SYNTH_CONTAINER:-synth-percona}
PORT=${SYNTH_PORT:-8212}
export SYNTH_DB_PASSWORD=${SYNTH_DB_PASSWORD:-synth}
MODE="ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION"

if ! docker ps --format '{{.Names}}' | grep -qx "$NAME"; then
  docker run -d --name "$NAME" -p 127.0.0.1:$PORT:3306 -e MYSQL_ROOT_PASSWORD="$SYNTH_DB_PASSWORD" \
    percona/percona-server:5.7.44 --sql-mode="$MODE" --character-set-server=latin1 \
    --collation-server=latin1_swedish_ci --lower-case-table-names=0
  until docker exec "$NAME" mysqladmin -uroot -p"$SYNTH_DB_PASSWORD" ping --silent 2>/dev/null; do sleep 2; done
fi
python tools/synthetic_db/generate.py --port "$PORT" "$@"
python tools/synthetic_db/validate.py --port "$PORT"
docker exec "$NAME" mysqldump -uroot -p"$SYNTH_DB_PASSWORD" --single-transaction --skip-dump-date zwzt_synth \
  | gzip -n > tools/synthetic_db/zwzt_synth.sql.gz
echo "dump: tools/synthetic_db/zwzt_synth.sql.gz"
