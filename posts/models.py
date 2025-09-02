from django.db import models

class Post(models.Model):
    user = models.ForeignKey(
        'users.User',
        verbose_name="작성자",
        on_delete=models.CASCADE,
    )
    content = models.TextField("내용")
    created = models.DateTimeField("생성일시",auto_now_add=True) # auto_now_add: 최초 insert 시에만 현재 날짜 적용(애플리케이션 주체-애플리케이션 서버 시간 기준)
    tags = models.ManyToManyField("posts.HashTag", verbose_name="해시태그 목록", blank=True) # "{App Name}.{Model Class Name}": 아래쪽에 선언한 클래스 사용할 때 문자열 사용
    
    def __str__(self):
        return f"{self.user.username}의 Post(id:{self.id})"
    
class PostImage(models.Model):
    post = models.ForeignKey(
        Post,
        verbose_name="포스트",
        on_delete=models.CASCADE,
    )
    photo = models.ImageField("사진", upload_to="post")
    
class Comment(models.Model):
    user = models.ForeignKey(
        'users.User',
        verbose_name="작성자",
        on_delete=models.CASCADE
    )
    post = models.ForeignKey(Post, verbose_name="포스트", on_delete=models.CASCADE)
    content = models.TextField("내용")
    created = models.DateTimeField("생성일시", auto_now_add=True)

# HashTag Talbe=> ManyToMany Relationship
class HashTag(models.Model):
    name = models.CharField("태그명", max_length=50)
    
    def __str__(self):
        return self.name