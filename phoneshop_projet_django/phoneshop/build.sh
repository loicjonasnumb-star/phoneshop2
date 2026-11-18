#!/usr/bin/env bash
# Commande de build Render
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
