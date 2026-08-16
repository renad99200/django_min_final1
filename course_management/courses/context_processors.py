from .models import Category


def site_stats(request):
    """Makes the category list available in every template (used by the navbar)."""
    return {"nav_categories": Category.objects.all()}
