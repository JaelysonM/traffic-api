#!/bin/bash
python3 -m alembic -c src/trafficapi/adapters/db/alembic.ini upgrade head

exec "$@" 