from django.db import models

# Create your models here.
from django.db import models


class Message(models.Model):
    session_key = models.CharField(max_length=40, db_index=True)
    role = models.CharField(max_length=5)
    text = models.TextField()
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]