from django.urls import path
from .import views
from .views import item_list, item_detail, items_by_owner
from .views import (logout_view, login_view, register,
                    add_item, delete_item_by_id, propose_trade_, exchange_offers_list,
                    accept_exchange_offer, decline_exchange_offer)
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.item_list, name='item_list'),
    path('item/<int:id>/', views.item_detail, name='item_detail'),
    path('items-by-owner/', items_by_owner, name='items_by_owner'),
    path('logout/', logout_view, name='logout'),
    path('login/', login_view, name='login'),
    path('register/', register, name='register'),
    path('add_item/', add_item, name='add_item'),
    path('delete/', delete_item_by_id, name='delete_item_by_id'),
    path('propose-trade_/', propose_trade_, name='propose_trade_'),
    path('offer/<int:offer_id>/accept/', accept_exchange_offer, name='accept_exchange_offer'),
    path('offer/<int:offer_id>/decline/', decline_exchange_offer, name='decline_exchange_offer'),
    path('offers/', exchange_offers_list, name='exchange_offers_list'),
    path('offers/edit/', views.edit_offer, name='edit_offer'),
    ]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)