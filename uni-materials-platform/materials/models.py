from django.db import models
from django.contrib.auth.models import User


class Material(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    subject = models.CharField(max_length=100)
    instructor = models.CharField(max_length=100)
    file = models.FileField(upload_to='materials/')
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def average_rating(self):
        ratings = self.ratings.all()
        if not ratings.exists():
            return None
        total = sum(r.value for r in ratings)
        return total / ratings.count()

    def __str__(self):
        return self.title


class Comment(models.Model):
    material = models.ForeignKey(
        Material, related_name='comments', on_delete=models.CASCADE
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Comment by {self.user.username} on {self.material.title}'


class Rating(models.Model):
    material = models.ForeignKey(
        Material, related_name='ratings', on_delete=models.CASCADE
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    value = models.IntegerField()  # 1–5

    class Meta:
        unique_together = ('material', 'user')  # one rating per user

    def __str__(self):
        return f'{self.value} for {self.material.title} by {self.user.username}'
