#! /bin/bash

set -xe

docker compose -f docker-compose.local.yml run --rm --user $(id -u):$(id -g) \
    django python manage.py $@
