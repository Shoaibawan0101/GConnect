
from django.db import models


class Province(models.Model):

    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    is_federal = models.BooleanField(default=False)

    def __str__(self):
        return self.name
