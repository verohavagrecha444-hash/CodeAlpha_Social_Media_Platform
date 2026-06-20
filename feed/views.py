from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Post , Comment , Follow 

# 1. Your existing home view
def home(request):
    if request.method == 'POST':
        post_content = request.POST.get('content')
        if post_content and request.user.is_authenticated:
            Post.objects.create(user=request.user, content=post_content)
        return redirect('home')

    posts = Post.objects.all().order_by('-created_at')
    context = {'posts': posts}
    return render(request, 'feed/home.html', context)

# 2. New Registration View
def register_view(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Automatically log them in after signing up
            return redirect("home")
    else:
        form = UserCreationForm()
    return render(request, "feed/register.html", {"form": form})

# 3. New Login View
def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect("home")
    else:
        form = AuthenticationForm()
    return render(request, "feed/login.html", {"form": form})

# 4. New Logout View
def logout_view(request):
    logout(request)
    return redirect("home")
# Add this new function at the bottom of feed/views.py
def add_comment(request, post_id):
    if request.method == 'POST' and request.user.is_authenticated:
        # Find the specific post they are commenting on
        post = Post.objects.get(id=post_id)
        # Grab the text from the comment box
        comment_content = request.POST.get('content')
        
        if comment_content:
            # Save it to the database
            Comment.objects.create(post=post, user=request.user, content=comment_content)
            
    # Instantly send them back to the home page to see it
    return redirect('home')
# Add this at the bottom of feed/views.py
def like_post(request, post_id):
    # Only allow logged-in users to like things via a POST request
    if request.method == 'POST' and request.user.is_authenticated:
        post = Post.objects.get(id=post_id)
        
        # Check if the user is already in the 'likes' list for this post
        if request.user in post.likes.all():
            post.likes.remove(request.user)  # Click again to unlike
        else:
            post.likes.add(request.user)     # Click to like
            
    return redirect('home')
# 1. The Profile Page View
def profile_view(request, username):
    # Find the user they clicked on
    target_user = get_object_or_404(User, username=username)
    # Get only the posts made by this user
    user_posts = Post.objects.filter(user=target_user).order_by('-created_at')
    
    # Check if the currently logged-in user is following them
    is_following = False
    if request.user.is_authenticated:
        is_following = Follow.objects.filter(follower=request.user, following=target_user).exists()
        
    context = {
        'target_user': target_user,
        'user_posts': user_posts,
        'is_following': is_following,
    }
    return render(request, 'feed/profile.html', context)

# 2. The Follow Toggle Logic
def follow_user(request, username):
    if request.method == 'POST' and request.user.is_authenticated:
        target_user = get_object_or_404(User, username=username)
        
        # You can't follow yourself!
        if request.user != target_user:
            # Check if a follow connection already exists
            follow_record = Follow.objects.filter(follower=request.user, following=target_user)
            if follow_record.exists():
                follow_record.delete()  # Unfollow
            else:
                Follow.objects.create(follower=request.user, following=target_user)  # Follow
                
    # Refresh the profile page
    return redirect('profile', username=username)