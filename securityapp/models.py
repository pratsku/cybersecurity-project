from django.db import models


class DemoUser(models.Model):
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=100)
    email = models.EmailField()
    full_name = models.CharField(max_length=100)
    is_admin = models.BooleanField(default=False)
    secret = models.CharField(max_length=200)
    def __str__(self):
        return self.username

class Note(models.Model):
    title = models.CharField(max_length=100)
    body = models.TextField()
    created_by = models.ForeignKey(DemoUser, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.title
