import re
from datetime import timedelta
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.core.validators import validate_email
from django.core.mail import send_mail
from django.utils import timezone
from django.conf import settings
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.authentication import JWTAuthentication
from .models import User, Post, Like, Comment, Follow, Notification, PasswordReset

def profile(u): return u.toPublicProfile()
def tokens_for(u):
    r=RefreshToken.for_user(u); return {'access':str(r.access_token),'refresh':str(r)}
def notify(recipient,actor,kind,message,post=None):
    if recipient and recipient.id!=actor.id: Notification.objects.create(recipient=recipient,actor=actor,kind=kind,message=message,post=post)
def auth_user(request):
    try: return JWTAuthentication().authenticate(request)[0]
    except Exception: return None

def page_data(qs,request,viewer=None):
    try: page=max(1,int(request.query_params.get('page',1))); size=min(30,max(1,int(request.query_params.get('page_size',9))))
    except ValueError: page,size=1,9
    p=Paginator(qs,size).get_page(page)
    return {'posts':[x.to_dict(viewer) for x in p.object_list],'pagination':{'page':p.number,'page_size':size,'total':p.paginator.count,'pages':p.paginator.num_pages,'has_next':p.has_next(),'has_previous':p.has_previous()}}

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    # Signup remains available; no public path can create staff/superusers.
    name=(request.data.get('name') or '').strip(); email=(request.data.get('email') or '').strip(); password=request.data.get('password') or ''; bio=request.data.get('bio','')
    if not name or not email or not password: return Response({'message':'Name, email and password are required'},status=400)
    try: validate_email(email); validate_password(password)
    except ValidationError as e: return Response({'message':'; '.join(e.messages)},status=400)
    if User.objects.filter(email__iexact=email).exists(): return Response({'message':'An account with this email already exists'},status=409)
    u=User.objects.create_user(name=name,email=email,password=password,bio=bio)
    return Response({'message':'Registration successful','user':profile(u),'tokens':tokens_for(u)},status=201)

@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    u=User.objects.findByEmail(request.data.get('email',''))
    if not u or not u.check_password(request.data.get('password','')): return Response({'message':'Invalid credentials'},status=401)
    if not u.is_active: return Response({'message':'Account disabled'},status=403)
    return Response({'message':'Login successful','user':profile(u),'tokens':tokens_for(u)})

@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_token(request):
    from rest_framework_simplejwt.serializers import TokenRefreshSerializer
    s=TokenRefreshSerializer(data=request.data); s.is_valid(raise_exception=True); return Response(s.validated_data)


@api_view(['POST'])
def logout(request):
    from rest_framework_simplejwt.tokens import RefreshToken,TokenError
    token=request.data.get('refresh')
    if token:
        try: RefreshToken(token).blacklist()
        except (TokenError,ValueError): pass
    return Response({'message':'Logged out'})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_current_user(request): return Response({'user':profile(request.user)})

@api_view(['GET','POST'])
def posts_view(request):
    if request.method=='GET':
        qs=Post.objects.filter(published=True).select_related('author').order_by('-created_at')
        category=request.query_params.get('category'); search=request.query_params.get('search')
        if category and category!='All': qs=qs.filter(category=category)
        if search: qs=qs.filter(title__icontains=search) | qs.filter(content__icontains=search)
        return Response(page_data(qs,request,request.user if request.user.is_authenticated else None))
    d=request.data; title=(d.get('title') or '').strip(); content=(d.get('content') or '').strip(); category=d.get('category')
    if not title or not content or not category: return Response({'message':'Title, content and category are required'},status=400)
    if len(title)>200 or category not in dict(Post.CATEGORY_CHOICES): return Response({'message':'Invalid title or category'},status=400)
    tags=d.get('tags') or []
    if not isinstance(tags,list): return Response({'message':'Tags must be a list'},status=400)
    try: read_time=max(1,int(d.get('readTime') or max(1,len(content.split())//200)))
    except (TypeError,ValueError): return Response({'message':'readTime must be a positive integer'},status=400)
    p=Post.objects.create(author=request.user,title=title,content=content,excerpt=d.get('excerpt') or content[:150],category=category,tags=tags,readTime=read_time)
    return Response({'message':'Post created successfully','post':p.to_dict(request.user)},status=201)

@api_view(['GET','PUT','DELETE'])
def post_detail_view(request,id):
    try: p=Post.objects.select_related('author').get(id=id)
    except Post.DoesNotExist: return Response({'message':'Post not found'},status=404)
    if request.method=='GET':
        if not p.published and (not request.user.is_authenticated or (request.user!=p.author and not request.user.is_staff)): return Response({'message':'Post not found'},status=404)
        return Response({'post':p.to_dict(request.user if request.user.is_authenticated else None)})
    if request.user!=p.author and not request.user.is_staff: return Response({'message':'Not authorized'},status=403)
    if request.method=='DELETE': p.delete(); return Response({'message':'Post deleted successfully'})
    for key in ['title','content','excerpt','category','tags','published']:
        if key in request.data: setattr(p,key,request.data[key])
    if 'content' in request.data: p.readTime=max(1,len(p.content.split())//200)
    p.save(); return Response({'message':'Post updated successfully','post':p.to_dict(request.user)})

@api_view(['GET'])
def get_my_posts(request): return Response({'posts':[p.to_dict(request.user) for p in Post.objects.filter(author=request.user).order_by('-created_at')]})

@api_view(['POST','DELETE'])
def toggle_like(request,id):
    try: p=Post.objects.get(id=id,published=True)
    except Post.DoesNotExist: return Response({'message':'Post not found'},status=404)
    if request.method=='DELETE':
        Like.objects.filter(post=p,user=request.user).delete(); liked=False
    else:
        _,created=Like.objects.get_or_create(post=p,user=request.user); liked=True
        if created: notify(p.author,request.user,'like',f'{request.user.name} liked your post “{p.title}”',p)
    return Response({'liked':liked,'likes_count':p.likes.count()})

@api_view(['GET','POST'])
def comments(request,id):
    try: p=Post.objects.get(id=id,published=True)
    except Post.DoesNotExist: return Response({'message':'Post not found'},status=404)
    if request.method=='GET': return Response({'comments':[c.to_dict() for c in p.comments.select_related('author').all()]})
    content=(request.data.get('content') or '').strip()
    if not content: return Response({'message':'Comment cannot be empty'},status=400)
    if len(content)>3000: return Response({'message':'Comments are limited to 3000 characters'},status=400)
    c=Comment.objects.create(post=p,author=request.user,content=content); notify(p.author,request.user,'comment',f'{request.user.name} commented on “{p.title}”',p)
    return Response({'comment':c.to_dict()},status=201)

@api_view(['DELETE'])
def delete_comment(request,id):
    try: c=Comment.objects.get(id=id)
    except Comment.DoesNotExist: return Response({'message':'Comment not found'},status=404)
    if c.author!=request.user and c.post.author!=request.user and not request.user.is_staff: return Response({'message':'Not authorized'},status=403)
    c.delete(); return Response({'message':'Comment deleted'})

@api_view(['GET','PUT','PATCH'])
@parser_classes([MultiPartParser,FormParser,JSONParser])
def profile_view(request):
    u=request.user
    if request.method=='GET': return Response({'user':profile(u),'followers':u.followers.count(),'following':u.following.count()})
    if 'name' in request.data and (not str(request.data['name']).strip() or len(str(request.data['name']))>100): return Response({'message':'Name must be between 1 and 100 characters'},status=400)
    if 'website' in request.data and request.data['website']:
        from django.core.validators import URLValidator
        try: URLValidator()(request.data['website'])
        except ValidationError: return Response({'message':'Enter a valid website URL'},status=400)
    for key in ['name','bio','website']:
        if key in request.data: setattr(u,key,request.data[key])
    if 'avatar' in request.FILES:
        f=request.FILES['avatar']
        if f.size > 5*1024*1024: return Response({'message':'Profile images must be 5 MB or smaller'},status=400)
        if f.content_type not in ['image/jpeg','image/png','image/webp']: return Response({'message':'Use a JPEG, PNG or WebP image'},status=400)
        try:
            from PIL import Image
            image=Image.open(f); image.verify(); f.seek(0)
        except Exception: return Response({'message':'The uploaded file is not a valid image'},status=400)
        u.avatar=f
    u.save(); return Response({'user':profile(u)})

@api_view(['GET'])
@permission_classes([AllowAny])
def public_profile(request,id):
    try: u=User.objects.get(id=id)
    except User.DoesNotExist: return Response({'message':'User not found'},status=404)
    return Response({'user':profile(u),'followers':u.followers.count(),'following':u.following.count(),'posts':[p.to_dict(request.user if request.user.is_authenticated else None) for p in u.posts.filter(published=True).order_by('-created_at')]})

@api_view(['POST','DELETE'])
def follow_user(request,id):
    try: target=User.objects.get(id=id,is_active=True)
    except User.DoesNotExist: return Response({'message':'User not found'},status=404)
    if target==request.user: return Response({'message':'You cannot follow yourself'},status=400)
    if request.method=='DELETE':
        Follow.objects.filter(follower=request.user,following=target).delete(); following=False
    else:
        _,created=Follow.objects.get_or_create(follower=request.user,following=target); following=True
        if created: notify(target,request.user,'follow',f'{request.user.name} started following you')
    return Response({'following':following,'followers':target.followers.count()})

@api_view(['GET','POST'])
def notifications(request):
    if request.method=='GET':
        qs=request.user.notifications.select_related('actor','post')[:100]
        return Response({'notifications':[{'id':n.id,'kind':n.kind,'message':n.message,'read':n.read,'created_at':n.created_at.isoformat(),'actor':profile(n.actor),'post_id':n.post_id} for n in qs],'unread':request.user.notifications.filter(read=False).count()})
    request.user.notifications.filter(read=False).update(read=True); return Response({'message':'Notifications marked as read'})

@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_request(request):
    email=request.data.get('email',''); u=User.objects.findByEmail(email)
    # Uniform response prevents account enumeration. In production send this token by email.
    result={'message':'If that email exists, reset instructions have been sent.'}
    if u:
        pr=PasswordReset.objects.create(user=u,expires_at=timezone.now()+timedelta(minutes=30))
        frontend=settings.CORS_ALLOWED_ORIGINS[0].rstrip('/')
        reset_url=f"{frontend}/password-reset?token={pr.token}"
        try: send_mail('Reset your BloggingWebsite password',f'Use this link within 30 minutes to reset your password: {reset_url}',settings.DEFAULT_FROM_EMAIL,[u.email],fail_silently=not settings.DEBUG)
        except Exception: pass
        if settings.DEBUG: result['development_token']=str(pr.token)
    return Response(result)

@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_confirm(request):
    token=request.data.get('token'); password=request.data.get('password') or ''
    try: pr=PasswordReset.objects.select_related('user').get(token=token,used=False,expires_at__gt=timezone.now())
    except (PasswordReset.DoesNotExist,ValueError,TypeError): return Response({'message':'Invalid or expired reset token'},status=400)
    try: validate_password(password,pr.user)
    except ValidationError as e: return Response({'message':'; '.join(e.messages)},status=400)
    pr.user.set_password(password); pr.user.save()
    # Revoke every outstanding refresh token for this account after a reset.
    try:
        from rest_framework_simplejwt.token_blacklist.models import OutstandingToken,BlacklistedToken
        for outstanding in OutstandingToken.objects.filter(user=pr.user): BlacklistedToken.objects.get_or_create(token=outstanding)
    except Exception: pass
    pr.used=True; pr.save(); return Response({'message':'Password reset successful'})

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_dashboard(request):
    return Response({'users':User.objects.count(),'posts':Post.objects.count(),'published_posts':Post.objects.filter(published=True).count(),'comments':Comment.objects.count(),'likes':Like.objects.count(),'recent_users':[profile(u) for u in User.objects.order_by('-created_at')[:8]],'recent_posts':[p.to_dict() for p in Post.objects.select_related('author').order_by('-created_at')[:8]]})

@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_create_user(request):
    d=request.data; email=d.get('email','').strip(); name=d.get('name','').strip(); password=d.get('password','')
    if not email or not name or not password: return Response({'message':'Name, email and password required'},status=400)
    if User.objects.filter(email__iexact=email).exists(): return Response({'message':'Email already exists'},status=409)
    try: validate_email(email); validate_password(password)
    except ValidationError as e: return Response({'message':'; '.join(e.messages)},status=400)
    u=User.objects.create_user(email=email,name=name,password=password); u.is_staff=bool(d.get('is_staff',False)); u.save(); return Response({'user':profile(u)},status=201)
