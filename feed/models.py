from django.db import models
from django.contrib.auth.models import User

# 1. User Profiles
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    # We will use a simple URL for the profile picture for now to keep it easy
    profile_pic_url = models.URLField(max_length=500, blank=True, default="https://via.placeholder.com/150")

    def __str__(self):
        return f"{self.user.username}'s Profile"

# 2. Posts
class Post(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    content = models.TextField(max_length=280)
    created_at = models.DateTimeField(auto_now_add=True)
    # Many users can like many posts
    likes = models.ManyToManyField(User, related_name='liked_posts', blank=True)

    def __str__(self):
        return f"Post by {self.user.username} at {self.created_at}"

# 3. Comments
class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField(max_length=150)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.user.username} on {self.post.id}"

# 4. Follow System
class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following')
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followers')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Prevents a user from following the same person twice
        unique_together = ('follower', 'following') 

    def __str__(self):
        return f"{self.follower.username} follows {self.following.username}"