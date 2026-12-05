"""Load sample content: 6 treks, 2 categories, 4 posts, plus demo reviews and comments.

Run:  python manage.py seed
Safe to run more than once (it skips items that already exist).

Photos: put pictures in a folder called seed_images/ named after the slug,
for example seed_images/poon-hill-trek.jpg (blog posts: blog-best-time.jpg and so on), then run seed again.
"""
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from blog.models import Category, Comment, Post
from treks.models import Review, Trek

TREKS = [
    dict(name="Poon Hill Trek", latitude=28.4, longitude=83.6833, region="Annapurna", difficulty="easy", duration_days=4,
         max_altitude_m=3210, best_season="Mar–May, Oct–Nov",
         description="A short, friendly route through Rhododendron forests and Gurung and Magar villages. "
                     "The reward is a sunrise over Dhaulagiri and the Annapurna range from the Poon Hill viewpoint. "
                     "It is a good first trek if you have only a few days."),
    dict(name="Annapurna Base Camp Trek", latitude=28.5306, longitude=83.8783,
         video_url="https://www.youtube.com/watch?v=fgFov7Ykurg", region="Annapurna", difficulty="moderate", duration_days=10,
         max_altitude_m=4130, best_season="Mar–May, Oct–Nov",
         description="The trail climbs from subtropical farmland into the Annapurna Sanctuary, a high glacial basin "
                     "ringed by peaks. Expect long stone staircases, tea houses every few hours and a steady gain in altitude."),
    dict(name="Annapurna Circuit", latitude=28.7942, longitude=83.9416, region="Annapurna", difficulty="hard", duration_days=15,
         max_altitude_m=5416, best_season="Mar–May, Oct–Nov",
         description="A classic long-distance route that crosses the Thorong La pass. The landscape changes from green "
                     "valleys to the dry, windswept Manang and Mustang side. Plan extra days for acclimatisation."),
    dict(name="Mardi Himal Trek", latitude=28.4833, longitude=83.9333, region="Annapurna", difficulty="moderate", duration_days=5,
         max_altitude_m=4500, best_season="Mar–May, Oct–Nov",
         description="A quieter ridge-line trek close to Pokhara. It climbs through forest to open grassy ridges with "
                     "close views of Machhapuchhre. Tea houses are simpler than on the busier routes."),
    dict(name="Everest Base Camp Trek", latitude=28.0026, longitude=86.8528, region="Everest", difficulty="hard", duration_days=14,
         max_altitude_m=5545, best_season="Mar–May, Sep–Nov",
         description="The best-known trek in Nepal. It follows the Dudh Koshi valley through Sherpa villages and the "
                     "Namche Bazaar market town, then climbs to Everest Base Camp and the Kala Patthar viewpoint. "
                     "Acclimatisation days are built into the schedule."),
    dict(name="Langtang Valley Trek", latitude=28.2117, longitude=85.565, region="Langtang", difficulty="moderate", duration_days=7,
         max_altitude_m=3870, best_season="Mar–May, Oct–Nov",
         description="A valley route north of Kathmandu through forest, yak pastures and Tamang villages, ending at "
                     "Kyanjin Gompa. A side climb to Kyanjin Ri adds views of the Langtang Lirung glacier."),
]

CATEGORIES = ["Trek Planning", "Trail Stories"]
PHOTO_FOLDER = Path(settings.BASE_DIR) / "seed_images"


def to_html(text):
    """Turn paragraphs separated by blank lines into HTML (the editor stores HTML)."""
    return "".join(f"<p>{part}</p>" for part in text.split("\n\n"))


def add_photo(obj, slug):
    """Attach seed_images/<slug>.jpg (or .jpeg, .png, .webp) if the file exists."""
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        path = PHOTO_FOLDER / f"{slug}{ext}"
        if path.exists() and not obj.cover_image:
            with open(path, "rb") as f:
                obj.cover_image.save(path.name, File(f), save=True)
            return True
    return False

POSTS = [
    dict(title="The Best Time to Trek in Nepal", photo="blog-best-time", category="Trek Planning", tags="planning, seasons",
         trek=None,
         excerpt="Spring and autumn are the two main trekking seasons. Here is what each one feels like.",
         body="Most trekkers visit in two windows: March to May and October to November. Autumn usually brings "
              "clear skies and crisp mornings, which is why the trails are busiest then.\n\n"
              "Spring is warmer and the hillsides are covered in blooming rhododendron. Views can be a little hazier "
              "in the afternoons, but the flowers make up for it.\n\n"
              "Winter treks are possible at lower altitudes and are very quiet. Monsoon (June to August) means wet trails "
              "and leeches, although rain-shadow areas such as Upper Mustang stay drier."),
    dict(title="A Simple Packing List for a Tea House Trek", photo="blog-packing-list", category="Trek Planning", tags="packing, gear",
         trek=None,
         excerpt="Tea houses provide beds and meals, so you can pack lighter than you think.",
         body="On a tea house trek you do not carry a tent or cooking gear. A 30 to 40 litre pack is usually enough.\n\n"
              "Pack in layers: a base layer, a fleece, a warm jacket and a waterproof shell. Broken-in boots, two or "
              "three pairs of good socks, a sun hat and sunglasses matter more than any gadget.\n\n"
              "Bring a water bottle and a way to treat water, a headlamp, a small first-aid kit, and cash in rupees "
              "because there are no ATMs on the upper trail. You can rent a sleeping bag in Kathmandu or Pokhara."),
    dict(title="Sunrise on the Poon Hill Trail", photo="blog-poon-hill-sunrise", category="Trail Stories", tags="annapurna, story",
         trek="poon-hill-trek",
         excerpt="A 4 a.m. start, a steep staircase and a ridge of mountains turning pink.",
         body="We left the tea house at four in the morning, headlamps on, climbing the stone steps to the viewpoint "
              "with a few dozen other people. Nobody talked much.\n\n"
              "At the top the sky went from black to deep blue, then the tips of Dhaulagiri caught the first light. "
              "By the time the sun cleared the horizon the whole Annapurna range was glowing.\n\n"
              "We walked back down for a hot breakfast of Tibetan bread and tea. It was the best morning of the trip."),
    dict(title="Understanding Altitude Sickness on the Trail", photo="blog-altitude", category="Trek Planning", tags="safety, altitude",
         trek="everest-base-camp-trek",
         excerpt="Know the early signs and the simple habits that lower your risk on high treks.",
         body="Altitude sickness can affect anyone above about 2,500 metres, regardless of fitness. Early signs are "
              "headache, nausea, poor sleep and unusual tiredness.\n\n"
              "Climb gradually, include rest days, drink plenty of water and avoid alcohol. A common guideline is to "
              "keep the increase in sleeping altitude modest from day to day once you are above 3,000 metres.\n\n"
              "If symptoms get worse, do not go higher, and descend if they do not improve. Severe symptoms such as "
              "confusion, loss of balance or breathlessness at rest are an emergency and need immediate descent and "
              "medical help. Talk to a doctor or travel clinic before your trip."),
]


class Command(BaseCommand):
    help = "Load sample treks, blog posts, reviews and comments."

    def handle(self, *args, **options):
        User = get_user_model()

        editor, _ = User.objects.get_or_create(username="editor", defaults={"is_staff": True})
        if editor.password == "":
            editor.set_unusable_password()
            editor.save()

        for data in TREKS:
            trek, _ = Trek.objects.get_or_create(name=data["name"], defaults=data)
            add_photo(trek, trek.slug)
        self.stdout.write(f"Treks: {Trek.objects.count()}")

        for name in CATEGORIES:
            Category.objects.get_or_create(name=name)

        for data in POSTS:
            existing = Post.objects.filter(title=data["title"]).first()
            if existing:
                add_photo(existing, data["photo"])
                continue
            post = Post.objects.create(
                title=data["title"], excerpt=data["excerpt"], body=to_html(data["body"]), tags=data["tags"],
                category=Category.objects.get(name=data["category"]),
                related_trek=Trek.objects.filter(slug=data["trek"]).first() if data["trek"] else None,
                author=editor, status=Post.PUBLISHED,
            )
            add_photo(post, data["photo"])
        self.stdout.write(f"Posts: {Post.objects.count()}")

        if settings.DEBUG:
            self._demo_activity(User)

    def _demo_activity(self, User):
        """Demo hikers with sample reviews and comments (local development only)."""
        reviews = {
            "asha": [("poon-hill-trek", 5, "Perfect first trek. The sunrise was unforgettable."),
                     ("annapurna-base-camp-trek", 5, "Tough but worth every step.")],
            "bikash": [("poon-hill-trek", 4, "Easy to follow, lovely villages."),
                       ("everest-base-camp-trek", 4, "Crowded in places, but the views are huge.")],
            "carla": [("poon-hill-trek", 5, ""), ("langtang-valley-trek", 5, "Quiet and beautiful.")],
        }
        for username, items in reviews.items():
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password("trek12345")
                user.save()
            for slug, rating, comment in items:
                trek = Trek.objects.filter(slug=slug).first()
                if trek:
                    Review.objects.get_or_create(
                        trek=trek, user=user, defaults={"rating": rating, "comment": comment}
                    )

        post = Post.objects.filter(slug="sunrise-on-the-poon-hill-trail").first()
        asha = User.objects.filter(username="asha").first()
        if post and asha and not post.comments.exists():
            Comment.objects.create(post=post, user=asha, is_approved=True,
                                   body="Beautifully described. I am planning this trek for spring.")
        self.stdout.write("Demo users asha, bikash and carla created (password: trek12345).")
