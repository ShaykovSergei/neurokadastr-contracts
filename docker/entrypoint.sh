#!/bin/sh
set -eu

if [ "${WAIT_FOR_DB:-1}" = "1" ]; then
  python -m config.wait_for_db
fi

if [ "${RUN_MIGRATIONS:-0}" = "1" ]; then
  python manage.py migrate --noinput
fi

if [ "${COLLECT_STATIC:-0}" = "1" ]; then
  python manage.py collectstatic --noinput
fi

exec "$@"
