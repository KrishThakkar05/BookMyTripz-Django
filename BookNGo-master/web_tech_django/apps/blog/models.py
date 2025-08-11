from django.conf import settings
from django.db import models
from datetime import datetime


class CustomUser(models.Model):
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100)  # In real app, this should be hashed
    name = models.CharField(max_length=100)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email


class Tour(models.Model):
    name = models.CharField('Tour name', max_length=60)
    description = models.TextField('Tour description')
    started = models.DateTimeField('Started date')
    duration = models.IntegerField('Tour duration')
    price = models.IntegerField('Tour price')
    image = models.ImageField('Tour image', upload_to='tours/')

    def __str__(self):
        return self.name


class OrderTour(models.Model):
    customer = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE)
    tourTravellers = models.IntegerField(default=1)
    tourDate = models.DateField(default=datetime.now)
    ordered = models.BooleanField(default=False)
    order_date = models.DateTimeField(default=datetime.now)
    total_price = models.IntegerField(default=0)

    def save(self, *args, **kwargs):
        # Calculate total price based on travelers
        self.total_price = self.tour.price * self.tourTravellers
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.tour.name} - {self.customer.name}"


class Hotel(models.Model):
    name = models.CharField('Hotel name', max_length=60)
    description = models.TextField('Hotel description', blank=True)
    city = models.CharField('Hotel city', max_length=60)
    price = models.IntegerField('Price for one person')
    hotelClass = models.IntegerField('Class of the hotel')
    stars = models.IntegerField('Stars', default=1)
    image = models.ImageField('Hotel image', upload_to='hotels/')

    def __str__(self):
        return self.name


class OrderHotel(models.Model):
    customer = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE)
    hotelTravellers = models.IntegerField(default=1)
    hotelDate = models.DateField(default=datetime.now)
    ordered = models.BooleanField(default=False)
    order_date = models.DateTimeField(default=datetime.now)
    total_price = models.IntegerField(default=0)

    def save(self, *args, **kwargs):
        # Calculate total price based on travelers
        self.total_price = self.hotel.price * self.hotelTravellers
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.hotel.name} - {self.customer.name}"


class Booking(models.Model):
    customer = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    booking_id = models.CharField(max_length=20, unique=True)
    total_amount = models.IntegerField()
    booking_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='confirmed')
    
    def __str__(self):
        return f"Booking {self.booking_id} - {self.customer.name}"