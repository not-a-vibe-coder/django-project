# Deploying to PythonAnywhere (SQLite)

PythonAnywhere stores your files on a persistent disk, so the SQLite database
survives restarts and redeploys. Free tier gives you `https://YOURNAME.pythonanywhere.com`.

> Replace `YOURNAME` everywhere with your PythonAnywhere username.

## 1. Get the code onto PythonAnywhere

First push this project to GitHub from your machine, then on PythonAnywhere:

- Open a **Bash console** (Consoles tab) and clone it:
  ```bash
  git clone https://github.com/YOU/django-url-shortener.git ~/django-url-shortener
  cd ~/django-url-shortener
  ```
  (Or use the **Files** tab to upload, but git is easier for updates.)

## 2. Create a virtualenv and install deps

In the same Bash console:
```bash
mkvirtualenv shortener --python=python3.11
pip install -r requirements.txt
```
Note the virtualenv path it prints — usually `/home/YOURNAME/.virtualenvs/shortener`.

## 3. Run migrations (creates the SQLite DB)

```bash
python manage.py migrate
```

## 4. Create the web app

- **Web** tab -> **Add a new web app** -> **Manual configuration** -> **Python 3.11**.
- In the **Virtualenv** section, enter: `/home/YOURNAME/.virtualenvs/shortener`
- In **Code** section, set **Source code** to: `/home/YOURNAME/django-url-shortener`

## 5. Configure the WSGI file

- On the Web tab, click the **WSGI configuration file** link
  (`/var/www/YOURNAME_pythonanywhere_com_wsgi.py`).
- Delete everything and paste the contents of [pythonanywhere_wsgi.py](pythonanywhere_wsgi.py),
  editing the `CHANGE ME` lines:
  - `project_home` -> `/home/YOURNAME/django-url-shortener`
  - `DJANGO_SECRET_KEY` -> a real random key (generate it in the Bash console):
    ```bash
    python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
    ```
  - `DJANGO_ALLOWED_HOSTS` / `DJANGO_CSRF_TRUSTED_ORIGINS` -> your domain.
- **Save**.

## 6. (Optional) Static files

This app has no static assets of its own (CSS is inline), so you can skip this.
If you add any later:
```bash
python manage.py collectstatic
```
then on the Web tab add a Static files mapping: URL `/static/` ->
Directory `/home/YOURNAME/django-url-shortener/staticfiles`.

## 7. Reload

Click the big green **Reload** button on the Web tab. Visit
`https://YOURNAME.pythonanywhere.com/`.

## Updating later

```bash
cd ~/django-url-shortener
git pull
workon shortener
pip install -r requirements.txt   # if deps changed
python manage.py migrate          # if models changed
```
Then hit **Reload** on the Web tab.

## Troubleshooting

- **DisallowedHost / 400** — `DJANGO_ALLOWED_HOSTS` doesn't match your domain.
- **403 on the Shorten button** — set `DJANGO_CSRF_TRUSTED_ORIGINS` to `https://YOURNAME.pythonanywhere.com`.
- **500 with no detail** — check the **Error log** link on the Web tab.
- Confirm settings loaded right:
  ```bash
  python manage.py check --deploy
  ```
