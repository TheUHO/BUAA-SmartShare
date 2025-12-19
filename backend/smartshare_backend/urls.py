from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/users/", include("users.urls")),
    path("api/items/", include("items.urls")),
    path("api/categories/", include("categories.urls")),
    path("api/orders/", include("orders.urls")),
    # 支持通过 /api/transactions/ 获取用户的交易/信用记录（映射到 credits 应用）
    path("api/transactions/", include("credits.urls")),
    path("api/upload/", include("upload.urls")),
    path("api/messages/", include("messages.urls")),
    path("api/reviews/", include("reviews.urls")),
    path("api/arbitrations/", include("arbitrations.urls")),
    path("api/test/", include("api.urls")),
    # 收藏功能通过items app的URL处理
    # path("api/favorites/", include("items.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
