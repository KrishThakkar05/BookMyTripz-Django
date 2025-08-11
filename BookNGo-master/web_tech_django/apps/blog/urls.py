from django.urls import path
from . import views

app_name = 'blog'

urlpatterns = [
    # Site pages
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('services/', views.services, name='services'),
    path('tours/', views.tours, name='tours'),
    
    # Cart operations
    path('cart/', views.cart_view, name='cart'),
    path('tour/add_to_cart/<int:id>/', views.add_to_cart, name='add_to_cart'),
    path('remove_from_cart/<str:item_type>/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('update_cart_item/<str:item_type>/<int:item_id>/', views.update_cart_item, name='update_cart_item'),
    path('checkout/', views.checkout_process, name='checkout'),
    path('thank_you/<str:booking_id>/<int:total_amount>/', views.thank_you, name='thank_you'),
    
    # Tour operations
    path('tour/<int:id>/', views.detail_view, name='detail_view'),
    path('tour_edit/<int:id>/', views.tour_edit, name='tour_edit'),
    path('tour_delete/<int:id>/', views.tour_delete, name='tour_delete'),
    path('tours_list/', views.tours_list, name='tours_list'),
    
    # Hotel operations
    path('hotel/<int:id>/orderHotel/', views.orderHotel, name='orderHotel'),
    path('hotel_edit/<int:id>/', views.hotel_edit, name='hotel_edit'),
    path('hotel_delete/<int:id>/', views.hotel_delete, name='hotel_delete'),
    path('hotels_list/', views.hotels_list, name='hotels_list'),
    path('hotel_detail/<int:id>/', views.hotel_detail, name='hotel_detail'),
    path('myHotelOrders/', views.myHotelOrders, name='myHotelOrders'),
    path('orderHotelDelete/<int:id>/', views.orderHotelDelete, name='orderHotelDelete'),
    
    # Authentication
    path('login/', views.login_view, name='login'),
    path('signup/', views.signUp_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    
    # Admin operations
    path('admin/', views.base_admin_view, name='base_admin'),
    path('order/', views.order, name='order'),
    path('users_list/', views.users_list, name='users_list'),
    path('user_detail/<int:id>/', views.user_detail, name='user_detail'),
    path('order_delete/<int:id>/', views.order_delete, name='order_delete'),
    
    # Search
    path('search_tours/', views.search_tours, name='search_tours'),
]
