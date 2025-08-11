from django.contrib import admin
from .models import CustomUser, Tour, Hotel, OrderHotel, OrderTour, Booking

admin.site.register(CustomUser)
admin.site.register(Tour)
admin.site.register(Hotel)
admin.site.register(OrderHotel)
admin.site.register(OrderTour)
admin.site.register(Booking)
