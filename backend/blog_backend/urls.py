from django.contrib import admin
from django.urls import path,include
from django.http import HttpResponse
from django.conf import settings
from django.conf.urls.static import static
def home(request): return HttpResponse('Backend server is running successfully!')
urlpatterns=[path('admin/',admin.site.urls),path('',home),path('api/',include('blog.urls'))]+static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
