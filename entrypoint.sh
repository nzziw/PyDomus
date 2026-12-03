#!/bin/sh
set -e   # stop on the first error

python manage.py migrate --noinput
python manage.py collectstatic --noinput

exec daphne -b 0.0.0.0 -p 8000 pydomus.asgi:application
