from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # ✅ accounts urls
    path('', include('accounts.urls')),

    # ✅ ADD THIS (IMPORTANT)
    path('', include('core.urls')),
]