from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.utils import timezone
from django.conf import settings
import uuid

class CustomUserManager(BaseUserManager):
    def create_user(self, email, name, password=None, bio=''):
        if not email or not name or not password: raise ValueError('Email, name and password are required')
        user=self.model(email=self.normalize_email(email.strip()),name=name.strip(),bio=bio)
        user.set_password(password); user.save(using=self._db); return user
    def create_superuser(self,email,name,password=None,bio=''):
        user=self.create_user(email,name,password,bio); user.is_staff=True; user.is_superuser=True; user.save(using=self._db); return user
    def findByEmail(self,email): return self.filter(email__iexact=email).first()

class User(AbstractBaseUser):
    name=models.CharField(max_length=100); email=models.EmailField(unique=True); password=models.CharField(max_length=128)
    bio=models.TextField(default='',blank=True); avatar=models.ImageField(upload_to='avatars/',blank=True,null=True)
    website=models.URLField(blank=True); is_active=models.BooleanField(default=True); is_staff=models.BooleanField(default=False); is_superuser=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True)
    USERNAME_FIELD='email'; REQUIRED_FIELDS=['name']; objects=CustomUserManager()
    def check_password(self, raw_password):
        from django.contrib.auth.hashers import identify_hasher, check_password as verify_password
        try: identify_hasher(self.password)
        except (ValueError,TypeError):
            if self.password == raw_password:
                self.set_password(raw_password); self.save(update_fields=['password']); return True
            return False
        return verify_password(raw_password,self.password)
    def __str__(self): return self.email
    def get_full_name(self): return self.name
    def get_short_name(self): return self.name
    def has_perm(self,perm,obj=None): return self.is_active and self.is_superuser
    def has_module_perms(self,app_label): return self.is_active and self.is_superuser
    def toPublicProfile(self):
        return {'_id':str(self.id),'name':self.name,'email':self.email,'bio':self.bio,'avatar':self.avatar.url if self.avatar else None,'website':self.website,'is_staff':self.is_staff,'createdAt':self.created_at.isoformat() if self.created_at else None}

class Post(models.Model):
    CATEGORY_CHOICES=[(x,x) for x in ['Technology','Lifestyle','Travel','Food','Business','Health','Education','Entertainment']]
    title=models.CharField(max_length=200); content=models.TextField(); excerpt=models.CharField(max_length=500,blank=True)
    author=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='posts')
    category=models.CharField(max_length=20,choices=CATEGORY_CHOICES); tags=models.JSONField(default=list,blank=True); readTime=models.IntegerField(default=5); published=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True)
    def __str__(self): return self.title
    @classmethod
    def findAll(cls): return cls.objects.filter(published=True).select_related('author').order_by('-created_at')
    @classmethod
    def findByAuthor(cls,author_id): return cls.objects.filter(author_id=author_id).select_related('author').order_by('-created_at')
    def to_dict(self, viewer=None):
        return {'_id':str(self.id),'title':self.title,'content':self.content,'excerpt':self.excerpt,'author':self.author.toPublicProfile(),'category':self.category,'tags':self.tags,'readTime':self.readTime,'published':self.published,'createdAt':self.created_at.isoformat() if self.created_at else None,'updatedAt':self.updated_at.isoformat() if self.updated_at else None,'likes_count':self.likes.count(),'liked':bool(viewer and self.likes.filter(user=viewer).exists()),'comments_count':self.comments.count(),'following_author':bool(viewer and viewer.following.filter(following_id=self.author_id).exists())}

class Like(models.Model):
    post=models.ForeignKey(Post,on_delete=models.CASCADE,related_name='likes'); user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='likes'); created_at=models.DateTimeField(auto_now_add=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['post','user'],name='unique_post_like')]
class Comment(models.Model):
    post=models.ForeignKey(Post,on_delete=models.CASCADE,related_name='comments'); author=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='comments'); content=models.TextField(max_length=3000); created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True)
    def to_dict(self): return {'id':self.id,'content':self.content,'author':self.author.toPublicProfile(),'created_at':self.created_at.isoformat()}
class Follow(models.Model):
    follower=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='following'); following=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='followers'); created_at=models.DateTimeField(auto_now_add=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['follower','following'],name='unique_follow')]
class Notification(models.Model):
    recipient=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='notifications'); actor=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='actions'); kind=models.CharField(max_length=20); post=models.ForeignKey(Post,on_delete=models.CASCADE,null=True,blank=True); message=models.CharField(max_length=255); read=models.BooleanField(default=False); created_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-created_at']
class PasswordReset(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE); token=models.UUIDField(default=uuid.uuid4,unique=True); expires_at=models.DateTimeField(); used=models.BooleanField(default=False)
