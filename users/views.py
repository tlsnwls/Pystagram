from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.shortcuts import render, redirect, get_object_or_404
from users.forms import LoginForm, SignupForm
from users.models import User

def login_view(request):
    """
    request.POST는 dict와 유사한 역할을 하는 QueryDict 타입의 객체이며, Form 인스턴스를 만들 때 data 인수로 전달할 수 있음
    QueryDict: 동일한 key에 대한 여러 값을 처리할 수 있도록 커스터마이징 된 dict와 유사한 객체
    form.cleand_data: is_valid()를 실행하기 전에는 form의 cleaned_data에 접근할 수 없음.
    """
    if request.user.is_authenticated:
        return redirect("posts:feeds")
    if request.method == "POST":
        form = LoginForm(data=request.POST)
        form.data = request.POST
        if form.is_valid(): # 유효성 검사
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            
            user = authenticate(username=username, password=password)
            
            if user:
                login(request, user)
                return redirect("posts:feeds")
            else:
                form.add_error(None, "입력한 자격증명에 해당하는 사용자가 없습니다.")
                
        context = {"form" : form}    
        return render(request, "users/login.html", context)
    else:
        form = LoginForm()
        context = {"form" : form}
        return render(request, "users/login.html", context)

def logout_view(request):
    
    logout(request)
    
    return redirect("users:login")

def signup(request):
    if request.method == "POST":
        form = SignupForm(data=request.POST, files=request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("posts:feeds")
    else:
        form = SignupForm()
    context = {"form" : form}
    return render(request, "users/signup.html", context)

def profile(request, user_id):
    user = get_object_or_404(User, id=user_id) 
    # get_object_or_404(): 첫 번째 인수 Model 클래스, 나머지 인수들에 해당 Model 클래스를 찾을 조건 지정
    # 조건에 해당하는 객체가 있다면 리턴, 없다면 브라우저에 404 응답
    context = {
        "user" : user
    }
    return render(request, "users/profile.html", context)

def followers(request, user_id):
    user = get_object_or_404(User, id=user_id)
    context = {
        "user": user,
        "title": "Followers",
        "relationships": user.follower_relationships.all(),
    }
    return render(request, "users/followers.html", context)


def following(request, user_id):
    user = get_object_or_404(User, id=user_id)
    context = {
        "user": user,
        "title": "Following",
        "relationships": user.following_relationships.all(),
    }
    return render(request, "users/following.html", context)

def follow(request, user_id):
    user = request.user
    target_user = get_object_or_404(User, id=user_id)
    
    if target_user in user.following.all():
        user.following.remove(target_user)
    else:
        user.following.add(target_user)
    
    url_next = request.GET.get("next") or reverse("users:profile", args=[user.id])
    return HttpResponseRedirect(url_next)