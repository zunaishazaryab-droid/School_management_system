#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate

if python -c "import os, django; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Schoolmanagment.settings'); django.setup(); from apps.accounts.models import User; raise SystemExit(0 if User.objects.count() == 0 else 1)"; then
  python manage.py seed_roles
  python manage.py seed_sprint1
  python manage.py seed_sprint2
  python manage.py seed_sprint3
  python manage.py seed_sprint4
  python manage.py seed_sprint7
fi
