
from django.db import models
from apps.provinces.models import Province
from apps.categories.models import Category


class Scheme(models.Model):

    title = models.CharField(max_length=200)
    description = models.TextField()
    
    province = models.ForeignKey(
        Province,
        on_delete=models.PROTECT,
        related_name='schemes'
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='schemes'
    )

    eligibility_summary = models.TextField(blank=True)
    application_url = models.URLField(blank=True)

    start_date = models.DateField(null=True, blank=True)
    deadline = models.DateField(null=True, blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
