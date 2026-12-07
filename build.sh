#!/usr/bin/env bash
set -o errexit
python manage.py collectstatic --noinput
python manage.py migrate
gunicorn volunteerconnect.wsgi:application
