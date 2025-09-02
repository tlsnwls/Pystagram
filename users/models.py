from django.contrib.auth.models import AbstractUser
from django.db import models

"""
AbstractUser: Django가 CustomUser 모델을 만들기 위해 제공하는 기본 유저 형태를 가진 모델 클래스
- username(id), password, first_name, last_name, email, is_staff, is_active, date_joined 필드 제공
"""
class User(AbstractUser):
    profile_image = models.ImageField(
        "프로필 이미지", upload_to="users/profile", blank=True
    )
    short_description = models.TextField("소개글", blank=True) # blank는 null과 다름, 유효성 검사 시 사용
    like_posts = models.ManyToManyField(
        "posts.Post",
        verbose_name="좋아요 누른 Post 목록",
        related_name="like_users", # related_name: 역방향으로 Model을 참조할 때 사용하는 이름
        blank=True
    )
    following = models.ManyToManyField(
        "self", # self 문자열은 같은 테이블로의 관계를 만들 때 사용
        verbose_name="팔로우 중인 사용자들",
        related_name="followers",
        symmetrical=False, # 비대칭 관계임을 나타냄
        through="users.Relationship" # 테이블을 중개 테이블로 사용해 관계를 형성
    )
    def __str__(self):
        return self.username
    
class Relationship(models.Model):
    from_user = models.ForeignKey(
        "users.User",
        verbose_name="팔로우를 요청한 사용자",
        related_name="following_relationships",
        on_delete=models.CASCADE,
    )
    to_user = models.ForeignKey(
        "users.User",
        verbose_name="팔로우 요청 대상",
        related_name="follower_relationships",
        on_delete=models.CASCADE,
    )
    created = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"관계 ({self.from_user}->{self.to_user})"