from django.urls import path
from . import views
urlpatterns=[
 path('auth/register/',views.register),path('auth/login/',views.login),path('auth/me/',views.get_current_user),path('auth/refresh/',views.refresh_token),path('auth/logout/',views.logout),
 path('auth/password-reset/',views.password_reset_request),path('auth/password-reset/confirm/',views.password_reset_confirm),
 path('posts/my-posts/',views.get_my_posts),path('posts/<int:id>/like/',views.toggle_like),path('posts/<int:id>/comments/',views.comments),path('comments/<int:id>/',views.delete_comment),path('posts/<int:id>/',views.post_detail_view),path('posts/',views.posts_view),
 path('profile/',views.profile_view),path('users/<int:id>/',views.public_profile),path('users/<int:id>/follow/',views.follow_user),path('notifications/',views.notifications),
 path('admin/dashboard/',views.admin_dashboard),path('admin/users/',views.admin_create_user),
]
