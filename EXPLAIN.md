# How TrekNepal works (simple explanation)

Use this to explain the project to your lecturer.

## 1. What it is

TrekNepal is a trek guide and travel blog. Visitors read about treks and blog posts. Logged-in users can rate treks and comment on posts. Staff add everything in the admin.

It has two parts:

- **Backend:** Django and Django REST Framework (DRF). It stores data and gives it out as JSON through an API.
- **Frontend:** Django templates with Bootstrap 5 and a little JavaScript. The JavaScript asks the API for data and builds the page.

## 2. What happens when someone opens a trek page

```text
Browser asks for /treks/poon-hill-trek/
   -> Django (pages/views.py) sends the HTML page
   -> The page's JavaScript (trek_detail.js) asks the API: GET /api/v1/treks/poon-hill-trek/
   -> DRF (treks/views.py) finds the trek in the database
   -> The serializer (treks/serializers.py) turns it into JSON
   -> JavaScript builds the page from the JSON
```

## 3. The files

| File | What it does |
| --- | --- |
| `config/settings.py` | All settings: apps, database, Jazzmin, Swagger, CKEditor, JWT |
| `config/urls.py` | The list of web addresses and the API router |
| `treks/models.py` | Database tables **Trek** and **Review** |
| `blog/models.py` | Database tables **Category**, **Post** and **Comment** |
| `*/serializers.py` | Turn models into JSON and check the data people send |
| `*/views.py` | ViewSets: the API logic (list, detail, create, filter) |
| `treks/permissions.py` | Who is allowed to write: staff, or the owner of a review or comment |
| `*/admin.py` | How the admin pages look (columns, search, filters) |
| `treks/management/commands/seed.py` | `python manage.py seed` adds the sample data |
| `pages/` | The website pages (templates) |
| `templates/` | HTML pages using Bootstrap |
| `static/js/api.js` | Shared JavaScript: calls the API, login state, helper functions |
| `static/js/*.js` | One JavaScript file for each page |
| `static/css/style.css` | Colours, photos and small design touches |
| `treks/tests.py`, `blog/tests.py` | Automatic tests (`python manage.py test`) |

## 4. The database (models)

- **Trek:** name, slug, region, difficulty, days, altitude, best season, description, cover image, map point, video link.
- **Review:** belongs to a Trek and a User, rating 1 to 5, comment. A user can review a trek only once (`unique_together`).
- **Category** and **Post:** a post has a category, an author, a status (draft or published), a cover image and a video link. The post text is written in the CKEditor 5 editor.
- **Comment:** belongs to a Post and a User. It shows on the site only after staff tick `is_approved`.

Users are Django's built-in `User`. Staff create accounts in the admin, so there is no public sign-up.

## 5. The API

- A **ModelViewSet** gives list, detail, create, update and delete in a few lines.
- A **router** (`DefaultRouter`) makes the URLs from the viewsets.
- **Filtering:** treks use **django-filter** (`filterset_fields`), for example `/api/v1/treks/?region=Everest&difficulty=hard`. Posts read `?category=` and `?trek=` from `request.query_params` inside `get_queryset`.
- **Search and ordering** use DRF's `SearchFilter` and `OrderingFilter`.
- **Average rating:** the queryset uses `annotate(Avg("reviews__rating"))`, so ordering by rating happens in the database.
- **Pagination:** 9 items per page.
- **Throttling:** limits how many requests a visitor can make per hour.

### Login and permissions

- Login uses **JWT**. `POST /api/v1/auth/token/` with a username and password returns an `access` token. The browser sends it as `Authorization: Bearer <token>`.
- Everyone can **read**. Only logged-in users can post reviews and comments. Only staff can create or edit treks and posts.
- `IsOwnerOrReadOnly` makes sure a user can edit or delete only their own review or comment.

## 6. Admin, Swagger and the editor

- **Jazzmin** gives the admin a modern look. It is set in `JAZZMIN_SETTINGS`.
- **CKEditor 5** is the rich text editor for blog post content.
- **Swagger** (drf-yasg) documents the API at `/swagger/`. You can test endpoints there. Use the Authorize button with `Bearer <token>`.

## 7. The frontend

- **Bootstrap 5** gives the layout, navbar, cards, forms, badges, pagination and alerts.
- `api.js` has one `api()` function that calls the API and adds the JWT token. Each page file uses it.
- Text that visitors type is escaped (`esc()`), so nobody can inject HTML. Blog posts are shown as HTML because only staff can write them.
- Photos: if a trek has an uploaded photo it is shown. If not, a drawn mountain picture is shown.
- Videos: the YouTube link is turned into an embedded player (`videoPlayer()` in `api.js`).
- The map uses Leaflet with OpenStreetMap.

## 8. Making it production ready

- Secrets come from environment variables (`.env`), not from the code.
- `DEBUG=False`, `ALLOWED_HOSTS` and secure cookie settings are used in production.
- **WhiteNoise** serves static files. **Cloudinary** stores uploaded images. **PostgreSQL** is used through `DATABASE_URL`.
- `python manage.py check --deploy` shows no warnings.

## 9. Questions your lecturer may ask

**Why do you use a ViewSet?**
It gives all the standard actions (list, retrieve, create, update, delete) in one small class, and the router makes the URLs.

**How do you stop one user from editing another user's review?**
`IsOwnerOrReadOnly` checks `obj.user == request.user` before any change.

**How does the average rating work?**
The view adds `Avg("reviews__rating")` to the queryset with `annotate`. The serializer rounds it to one decimal.

**Why must comments be approved?**
New comments have `is_approved=False`. The API only returns approved ones, so staff can block spam.

**How does login work without sessions?**
With JWT. The server gives a signed token, the browser stores it, and sends it with every request.

**Where is the data stored?**
SQLite on the laptop and PostgreSQL in production. The code is the same because Django models hide the difference.

**What did you use Bootstrap for?**
The grid layout, navbar, cards, buttons, forms, badges, alerts and pagination.

**What does `seed` do?**
It adds sample treks, posts and reviews so the site is not empty.

**How do you test it?**
`python manage.py test` runs automatic tests for filters, permissions, ratings, comments and login.
