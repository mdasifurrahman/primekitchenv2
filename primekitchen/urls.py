from core.admin_site import prime_admin_site
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', prime_admin_site.urls),

    # 1. JWT Authentication Endpoints
    # Mobile/Web apps will POST email/password here to get tokens
    path('api/auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # 2. Your API Endpoints
    # This prefixes everything from step 1 with 'api/v1/'
    path('api/v1/', include('core.api_urls')),

    # 3. Existing HTML Views (Keep these until your frontend is ready)
    path('', include('core.urls')),

    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)