from django.utils.text import slugify


def unique_slug(instance, source):
    """Build a slug from `source` that is unique for the instance's model."""
    base = slugify(source)[:40] or "item"
    slug, n = base, 2
    queryset = type(instance).objects.exclude(pk=instance.pk)
    while queryset.filter(slug=slug).exists():
        slug = f"{base}-{n}"
        n += 1
    return slug
