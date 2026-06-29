# =====================================================================
# PythonAnywhere WSGI config for the URL Shortener.
#
# Do NOT keep this file as-is in the repo path that PythonAnywhere serves.
# Instead, open the WSGI file PythonAnywhere generates for your web app
# (Web tab -> "WSGI configuration file", path like
#   /var/www/<yourname>_pythonanywhere_com_wsgi.py)
# DELETE everything in it, and paste the contents below, editing the
# three CHANGE-ME values.
# =====================================================================
import os
import sys

# --- CHANGE ME: absolute path to the project folder (where manage.py lives).
project_home = "/home/YOURNAME/django-url-shortener"
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# --- Production environment variables (read by config/settings.py) ---
# CHANGE ME: generate a real key with
#   python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
os.environ["DJANGO_SECRET_KEY"] = "PASTE-A-LONG-RANDOM-SECRET-HERE"
os.environ["DJANGO_DEBUG"] = "False"
# CHANGE ME: your PythonAnywhere domain.
os.environ["DJANGO_ALLOWED_HOSTS"] = "YOURNAME.pythonanywhere.com"
os.environ["DJANGO_CSRF_TRUSTED_ORIGINS"] = "https://YOURNAME.pythonanywhere.com"

os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
