from django.shortcuts import render, redirect
from django.http import HttpResponseRedirect, HttpResponseForbidden
from django.views.decorators.http import require_POST
from django.urls import reverse
from posts.models import Post, Comment, PostImage, HashTag
from posts.forms import CommentForm, PostForm
import re

def feeds(request):
    """
    request로부터 사용자 정보 가져오기
    로그인이 된 경우: 사용자 id, True <- AUTH_USER_MODEL로 설정한 경우
    안 된 경우: AnonymousUser(Object) 출력: id: None, username: empty string, is_authenticated: False, is_staff, is_superuser, is_active: False
    user = request.user
    is_authenticated = user.is_authenticated
    print(f"User:{user}")
    print(f"is_authenticated:{is_authenticated}")
    """
    if not request.user.is_authenticated:
        return redirect("/users/login/")
    
    posts = Post.objects.all()
    comment_form = CommentForm()
    context = {
        "posts" : posts,
        "comment_form" : comment_form
        }
    
    return render(request, "posts/feeds.html", context)

@require_POST
def comment_add(request):
    form = CommentForm(data=request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.user = request.user
        comment.save()
        
        if request.GET.get("next"):
            url_next = request.GET.get("next")
        else:
            url_next = reverse("posts:feeds") + f"#post-{comment.post.id}"
        return HttpResponseRedirect(url_next)
    
@require_POST
def comment_delete(request, comment_id):
    comment = Comment.objects.get(id=comment_id)
    if comment.user == request.user:
        comment.delete()
        return HttpResponseRedirect(f"/posts/feeds/#post-{comment.post.id}")
    else:
        return HttpResponseForbidden("이 댓글을 삭제할 권한이 없습니다.")
    
def post_add(request):
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()
            
            for image_file in request.FILES.getlist('images'):
                PostImage.objects.create(
                    post=post,
                    photo=image_file,
                )
            tag_string = request.POST.get("tags")
            if tag_string:
                tag_names = [tag_name.strip() for tag_name in tag_string.split(",")]
                for tag_name in tag_names:
                    tag, _ = HashTag.objects.get_or_create(name=tag_name) # get_or_create(): 인수로 전달하는 값에 해당하는 객체가 이미 존재한다면, DB의 내용을 가져오고, 없다면 새로 DB 생성
                    if re.match(r'^[a-zA-Z0-9ㄱ-힣]+$', tag_name):
                        tag, _ = HashTag.objects.get_or_create(name=tag_name)
                        post.tags.add(tag)
            url = reverse("posts:feeds") + f"#post-{post.id}"
            return HttpResponseRedirect(url)
    else:
        form = PostForm()
    context = {"form" : form}
    return render(request, "posts/post_add.html", context)

def tags(request, tag_name):
    try:
        tag = HashTag.objects.get(name=tag_name)
    except HashTag.DoesNotExist:
        posts = Post.objects.none()
    else:
        posts = Post.objects.filter(tags=tag)
        
    context = {
        "tag_name" : tag_name,
        "posts" : posts,
    }
    return render(request, "posts/tags.html", context)

def post_detail(request, post_id):
    post = Post.objects.get(id=post_id)
    comment_form = CommentForm()
    context = {
        "post" : post,
        "comment_form" : comment_form,
    }
    return render(request, "posts/post_detail.html", context)

def post_like(request, post_id):
    post = Post.objects.get(id=post_id)
    user = request.user
    
    if user.like_posts.filter(id=post_id).exists():
        user.like_posts.remove(post)
    else:
        user.like_posts.add(post)
        
    url_next = request.GET.get("next") or reverse("posts:feeds") + f"#post-{post.id}"
    return HttpResponseRedirect(url_next)
