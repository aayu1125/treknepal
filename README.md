# TrekNepal

A trek guide and travel blog for Nepal, built with Django and Django REST Framework.
Visitors browse trekking routes and blog posts, logged-in users rate treks and comment on posts, and staff manage everything in the admin.

- **Treks:** region, difficulty, duration, altitude, best season, a map, search, filters and sorting
- **Reviews:** 1 to 5 stars and a comment, one review per user per trek
- **Blog:** categories, tags, photos, a rich text editor, draft/published status, and comments that staff approve

## Technologies

| Part | Tool |
| --- | --- |
| Backend | Django, Django REST Framework |
| Login for the API | JWT (djangorestframework-simplejwt) |
| Admin theme | Jazzmin |
| API documentation | Swagger and ReDoc (drf-yasg) |
| Rich text editor for posts | CKEditor 5 (django-ckeditor-5) |
| Frontend | Django templates, Bootstrap 5, Bootstrap Icons, vanilla JavaScript |
| Map | Leaflet with OpenStreetMap |
| Videos | YouTube embeds (privacy-friendly `youtube-nocookie` player) |
| Database | SQLite on the laptop, PostgreSQL in production |
| Production | WhiteNoise, Gunicorn, Cloudinary for uploaded images |

**Bootstrap 5** is used for the layout, navbar, cards, forms, badges, pagination and alerts. The mountain pictures in `static/img/` are illustrations drawn for this project.

## Run it locally

**With uv (as in class):**

```bash
uv venv
uv pip install -r requirements.txt
copy .env.example .env             # Mac/Linux: cp .env.example .env
# open .env and set SECRET_KEY to a long random string

uv run python manage.py migrate
uv run python manage.py seed
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

**With venv and pip:**

```bash
python -m venv venv
venv\Scripts\Activate.ps1          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed
python manage.py createsuperuser
python manage.py runserver
```

Make a secret key with: `python -c "import secrets; print(secrets.token_urlsafe(50))"`

| Address | What |
| --- | --- |
| http://127.0.0.1:8000/ | The website |
| http://127.0.0.1:8000/admin/ | Admin (Jazzmin theme) |
| http://127.0.0.1:8000/swagger/ | Swagger API docs |
| http://127.0.0.1:8000/redoc/ | ReDoc API docs |

**Demo logins (local only, created by `seed`):** `asha`, `bikash`, `carla`, password `trek12345`.
Comments appear on the site after staff approve them (Admin, Comments, tick *Is approved*).

If you changed the models and see database errors, delete `db.sqlite3` and run `migrate` and `seed` again.

## Photos

Cards and banners show the uploaded photo when there is one. Otherwise they show a mountain illustration.

- The photos are in `seed_images/`. Running `python manage.py seed` attaches them to the treks and posts.
- **Still missing:** `everest-base-camp-trek.jpg`. Save a photo with that name in `seed_images/` and run `seed` again, or upload it in the admin.
- You can upload or change a photo for any trek or post in the admin (Cover image field).
- The home page photo is `static/img/hero.jpg`.

Posts written in the editor can also contain pictures (use the image button in the toolbar).

## Videos

- **Trek and post pages:** open the trek or post in the admin and paste a YouTube link in **Video url**. The player appears on that page. Leave it empty for no video.
- **Home page "Watch Nepal":** the three links are at the top of `static/js/home.js`. Change a link there to change a video.
- Only videos that allow embedding will play on the site. If a video shows "unavailable", pick another one.

## Using the API in Swagger

1. Open `/swagger/`.
2. Call `POST /api/v1/auth/token/` with a username and password, and copy the `access` value.
3. Click **Authorize**, and in the Bearer box type `Bearer ` and then the token.
4. Now you can try the endpoints that need a login.

## API

Base URL: `/api/v1/`. Reading is public. Writing needs a JWT: `Authorization: Bearer <access token>`. Lists show 9 items per page.

| Method | URL | What it does | Who |
| --- | --- | --- | --- |
| POST | `/auth/token/` | Log in, returns access and refresh tokens | Anyone |
| POST | `/auth/token/refresh/` | Get a new access token | Anyone |
| GET | `/treks/` | List treks. Use `?region=`, `?difficulty=`, `?search=`, `?ordering=-average_rating` | Anyone |
| GET | `/treks/{slug}/` | Trek detail with average rating | Anyone |
| POST / PUT / PATCH / DELETE | `/treks/`, `/treks/{slug}/` | Create, edit, delete a trek | Staff |
| GET | `/treks/regions/` | Regions that have treks | Anyone |
| GET | `/treks/{slug}/reviews/` | Reviews for a trek | Anyone |
| POST | `/treks/{slug}/reviews/` | Add my review (one per trek) | Logged in |
| PATCH / DELETE | `/reviews/{id}/` | Edit or delete a review | Owner or staff |
| GET | `/posts/` | Published posts. Use `?category=`, `?trek=`, `?search=` | Anyone |
| GET | `/posts/{slug}/` | Post detail | Anyone |
| POST / PUT / PATCH / DELETE | `/posts/`, `/posts/{slug}/` | Create, edit, delete a post | Staff |
| GET | `/categories/` | All blog categories | Anyone |
| GET | `/posts/{slug}/comments/` | Approved comments | Anyone |
| POST | `/posts/{slug}/comments/` | Add a comment (waits for approval) | Logged in |
| PATCH / DELETE | `/comments/{id}/` | Edit or delete a comment | Owner or staff |

## Database

- **Locally:** SQLite (`db.sqlite3`), the same as in class. Nothing to set up.
- **Production:** set `DATABASE_URL` to a PostgreSQL address. The settings pick it up automatically.

Models: **Trek** and **Review** in the `treks` app; **Category**, **Post** and **Comment** in the `blog` app. Users are Django's built-in `User`, created by staff in the admin.

## Environment variables

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Django secret key (required) |
| `DEBUG` | `True` locally, `False` in production |
| `ALLOWED_HOSTS` | Comma-separated host names |
| `DATABASE_URL` | PostgreSQL URL in production. Empty means SQLite |
| `CLOUDINARY_URL` | Stores uploaded images on Cloudinary. Empty means the local `media/` folder |
| `ANON_THROTTLE_RATE` | Visitor API limit (default `100/hour`) |
| `USER_THROTTLE_RATE` | Logged-in user API limit (default `1000/hour`) |

## Tests

```bash
python manage.py test
```

The tests cover filters, search, ordering, staff-only writes, average ratings, one review per user, JWT login, draft hiding, comment approval, owner-only edits and the Swagger page.

## Project structure

```text
treknepal/
├── manage.py  requirements.txt  build.sh  .env.example
├── config/        settings, urls
├── treks/         Trek and Review: models, API, admin, seed command
├── blog/          Category, Post, Comment: models, API, admin
├── pages/         views for the website pages
├── templates/     base.html, home, treks/, blog/, login, 404
├── static/        css/, js/ (api.js + one file per page), img/ (hero photo, illustrations)
├── seed_images/   photos attached by the seed command
└── EXPLAIN.md     simple explanation of how everything works
```

## Production checklist

- `DEBUG=False`, a strong `SECRET_KEY`, correct `ALLOWED_HOSTS`
- `DATABASE_URL` points to PostgreSQL
- `python manage.py collectstatic --no-input`
- `CLOUDINARY_URL` set so uploaded images survive deploys
- `python manage.py check --deploy` shows no warnings

## Deploy on Render (optional)

1. Push the code to GitHub.
2. On Render, create a PostgreSQL database and copy its Internal Database URL.
3. Create a Web Service from the repo.
4. Build command: `./build.sh`
5. Start command: `gunicorn config.wsgi:application`
6. Add environment variables: `SECRET_KEY`, `DATABASE_URL`, `DEBUG=False`, `ALLOWED_HOSTS=<app>.onrender.com`, `CLOUDINARY_URL`
7. After the first deploy, open the Render shell and run `python manage.py createsuperuser`.
8. Add treks and posts in `/admin/`, or run `python manage.py seed`.

Render's free tier changes from time to time, so check its current limits first.

## Credits

Videos belong to their creators. They are shown with the YouTube player and each one links back to YouTube:

| Video | Channel |
| --- | --- |
| NEPAL - Why Do These Mountains Make Me Feel so Free? | JustKay |
| Nepal 4K - Scenic Views of a Himalayan Paradise | Explore The World 4K |
| NEPAL - Trekking to Annapurna Base Camp (home page) | Mark Harrison |
| I went Annapurna Base Camp 4130m (Annapurna Base Camp page) | Hiking Planet |

**Photos:** write the source and photographer of every photo here before you submit. Use only photos you may use (your own, or free-licence photos from Unsplash, Pexels or Wikimedia Commons).

| File | Source and photographer |
| --- | --- |
| `static/img/hero.jpg` | |
| `seed_images/poon-hill-trek.jpg` | |
| `seed_images/annapurna-base-camp-trek.jpg` | |
| `seed_images/annapurna-circuit.jpg` | |
| `seed_images/mardi-himal-trek.jpg` | |
| `seed_images/langtang-valley-trek.jpg` | |
| `seed_images/blog-best-time.jpg` | |
| `seed_images/blog-packing-list.jpg` | |
| `seed_images/blog-poon-hill-sunrise.jpg` | |
| `seed_images/blog-altitude.jpg` | |

The mountain illustrations in `static/img/` (except `hero.jpg`) were drawn for this project.

## Screenshots

Add these to `screenshots/`:

| Page | File |
| --- | --- |
| Home | `screenshots/home.png` |
| Treks list with a filter | `screenshots/treks-filtered.png` |
| Trek detail with map and reviews | `screenshots/trek-detail.png` |
| Blog list | `screenshots/blog.png` |
| Post detail with comments | `screenshots/post-detail.png` |
| Login | `screenshots/login.png` |
| Admin | `screenshots/admin.png` |
| Mobile view | `screenshots/mobile.png` |
| Swagger docs at `/swagger/` | `screenshots/swagger.png` |

## Notes

- Login tokens are stored in the browser's `localStorage`. This is simple and fine for a learning project. A larger site would use HTTP-only cookies.
- Blog post text written in the editor is shown as HTML, because only staff can write posts. Comments and reviews from visitors are always escaped.
- The custom 404 page shows when `DEBUG=False`. With `DEBUG=True` Django shows its own debug page.
- Map points are approximate positions of each trek's main destination.
