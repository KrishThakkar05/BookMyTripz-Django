from datetime import datetime
import random
import string

from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.http import HttpResponseRedirect
from django.shortcuts import render, redirect, get_object_or_404

from .models import Tour, OrderTour, Hotel, OrderHotel, CustomUser, Booking
from .forms import TourForm, HotelForm, CustomSignUpForm, CustomLoginForm

# Team information for contact page
team_members = {
    "fname": "Krish",
    "lname": "thakkar", 
    "bdate": 2005,
    "email": "krishthakkar04@gmail.com",
    "phone": "+91 6354402285",
    "group": "Main",
    "position": "Owner/Developer"
}

# --------- Site Pages ----------------

def index(request):
    return render(request, 'blog/index.html')


def search_tours(request):
    tours = Tour.objects.all()
    searched_tours = {}

    if request.method == 'POST':
        tourName = request.POST.get("tourName", "")
        tourTravellers = request.POST.get("tourTravellers", "")
        tourDate = request.POST.get("tourDate", "")
        
        if tourName == "none":
            searched_tours = tours.filter(started__gt=tourDate)
        else:
            searched_tours = tours.filter(name__contains=tourName) | tours.filter(started__gt=tourDate)

    return render(request, 'blog/tours.html', {'tours': tours, 'searched_tours': searched_tours})


def contact(request):
    return render(request, 'blog/contact.html', {'team': team_members})


def about(request):
    if request.method == 'POST':
        name = request.POST.get("name", "")
        email = request.POST.get("email", "")
        phone = request.POST.get("phone", "")
        text = request.POST.get("text", "")

        subject = 'Welcome to BookNGo!'
        message = f'Hi {name}, thank you for contacting us! Your number - {phone}, Your email - {email}, Your message - {text}'
        email_from = settings.EMAIL_HOST_USER
        recipient_list = [email, ]
        send_mail(subject, message, email_from, recipient_list)
        messages.success(request, "Thank you for your message! We'll get back to you soon.")
        
    return render(request, 'blog/about.html', {'team': team_members})


def services(request):
    hotels = Hotel.objects.all()
    searched_hotels = {}
    
    if request.method == 'POST':
        cityOrName = request.POST.get("cityOrName", "")
        hotelClass = request.POST.get("hotelClass", "")

        if cityOrName and hotelClass:
            searched_hotels = Hotel.objects.filter(name__contains=cityOrName) | Hotel.objects.filter(city__contains=cityOrName) | Hotel.objects.filter(hotelClass=hotelClass)
        elif cityOrName:
            searched_hotels = Hotel.objects.filter(name__contains=cityOrName) | Hotel.objects.filter(city__contains=cityOrName)
        elif hotelClass:
            searched_hotels = Hotel.objects.filter(hotelClass=hotelClass)
            
    context = {
        'hotels': hotels, 
        'searched_hotels': searched_hotels,
        'today': datetime.now().date(),
    }
    return render(request, 'blog/services.html', context)




# ------------- Cart Operations -----------------
def cart_view(request):
    # Check if user is logged in
    if 'user_id' not in request.session:
        messages.error(request, "Please login to view your cart.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        
        # Get cart items (not ordered yet)
        tour_items = OrderTour.objects.filter(customer=user, ordered=False)
        hotel_items = OrderHotel.objects.filter(customer=user, ordered=False)
        
        # Calculate totals
        tour_total = sum(item.total_price for item in tour_items)
        hotel_total = sum(item.total_price for item in hotel_items)
        total_amount = tour_total + hotel_total
        
        context = {
            'tour_items': tour_items,
            'hotel_items': hotel_items,
            'tour_total': tour_total,
            'hotel_total': hotel_total,
            'total_amount': total_amount,
            'today': datetime.now().date(),
        }
        
        return render(request, 'blog/cart.html', context)
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('blog:login')


def add_to_cart(request, id):
    # Check if user is logged in
    if 'user_id' not in request.session:
        messages.error(request, "Please login to add items to cart.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        tour = Tour.objects.get(id=id)
        
        # Check if already in cart
        if OrderTour.objects.filter(customer=user, tour=tour, ordered=False).exists():
            messages.warning(request, "This tour is already in your cart!")
        else:
            # Get form data
            tourTravellers = int(request.POST.get('tourTravellers', 1))
            tourDate = request.POST.get('tourDate', None)
            if not tourDate:
                messages.error(request, "Please select a date for your tour booking.")
                return redirect('blog:detail_view', id=tour.id)
            from datetime import datetime
            try:
                tourDate = datetime.strptime(tourDate, '%Y-%m-%d').date()
            except ValueError:
                messages.error(request, "Invalid date format. Please select a valid date.")
                return redirect('blog:detail_view', id=tour.id)
            OrderTour.objects.create(
                customer=user, 
                tour=tour, 
                tourTravellers=tourTravellers,
                tourDate=tourDate,
                ordered=False
            )
            messages.success(request, f"{tour.name} added to your cart successfully!")
        
        return redirect('blog:cart')
    except (CustomUser.DoesNotExist, Tour.DoesNotExist):
        messages.error(request, "Error processing your request.")
        return redirect('blog:tours')


def remove_from_cart(request, item_type, item_id):
    # Check if user is logged in
    if 'user_id' not in request.session:
        messages.error(request, "Please login to manage your cart.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        
        if item_type == 'tour':
            item = OrderTour.objects.get(id=item_id, customer=user, ordered=False)
            item_name = item.tour.name
        elif item_type == 'hotel':
            item = OrderHotel.objects.get(id=item_id, customer=user, ordered=False)
            item_name = item.hotel.name
        else:
            messages.error(request, "Invalid item type.")
            return redirect('blog:cart')
        
        item.delete()
        messages.success(request, f"{item_name} removed from your cart.")
        
    except (CustomUser.DoesNotExist, OrderTour.DoesNotExist, OrderHotel.DoesNotExist):
        messages.error(request, "Item not found.")
    
    return redirect('blog:cart')


def update_cart_item(request, item_type, item_id):
    # Check if user is logged in
    if 'user_id' not in request.session:
        messages.error(request, "Please login to update your cart.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        
        if item_type == 'tour':
            item = OrderTour.objects.get(id=item_id, customer=user, ordered=False)
            item.tourTravellers = int(request.POST.get('tourTravellers', 1))
            tourDate = request.POST.get('tourDate', None)
            if not tourDate:
                messages.error(request, "Please select a date for your tour booking.")
                return redirect('blog:cart')
            from datetime import datetime
            try:
                item.tourDate = datetime.strptime(tourDate, '%Y-%m-%d').date()
            except ValueError:
                messages.error(request, "Invalid date format. Please select a valid date.")
                return redirect('blog:cart')
            item_name = item.tour.name
        elif item_type == 'hotel':
            item = OrderHotel.objects.get(id=item_id, customer=user, ordered=False)
            item.hotelTravellers = int(request.POST.get('hotelTravellers', 1))
            hotelDate = request.POST.get('hotelDate', None)
            if not hotelDate:
                messages.error(request, "Please select a date for your hotel booking.")
                return redirect('blog:cart')
            from datetime import datetime
            try:
                item.hotelDate = datetime.strptime(hotelDate, '%Y-%m-%d').date()
            except ValueError:
                messages.error(request, "Invalid date format. Please select a valid date.")
                return redirect('blog:cart')
            item_name = item.hotel.name
        else:
            messages.error(request, "Invalid item type.")
            return redirect('blog:cart')
        
        item.save()
        messages.success(request, f"{item_name} updated successfully!")
        
    except (CustomUser.DoesNotExist, OrderTour.DoesNotExist, OrderHotel.DoesNotExist):
        messages.error(request, "Item not found.")
    
    return redirect('blog:cart')


def checkout_process(request):
    # Check if user is logged in
    if 'user_id' not in request.session:
        messages.error(request, "Please login to checkout.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        
        # Get cart items
        tour_items = OrderTour.objects.filter(customer=user, ordered=False)
        hotel_items = OrderHotel.objects.filter(customer=user, ordered=False)
        
        if not tour_items and not hotel_items:
            messages.warning(request, "Your cart is empty!")
            return redirect('blog:cart')
        
        # Calculate total
        tour_total = sum(item.total_price for item in tour_items)
        hotel_total = sum(item.total_price for item in hotel_items)
        total_amount = tour_total + hotel_total
        
        # Mark items as ordered
        tour_items.update(ordered=True)
        hotel_items.update(ordered=True)
        
        # Generate booking ID
        booking_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        
        # Create booking record
        booking = Booking.objects.create(
            customer=user,
            booking_id=booking_id,
            total_amount=total_amount
        )
        
        messages.success(request, f"Booking successful! Your booking ID is: {booking_id}")
        return redirect('blog:thank_you', booking_id=booking_id, total_amount=total_amount)
        
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('blog:login')


def thank_you(request, booking_id, total_amount):
    # Verify cart is empty
    if 'user_id' in request.session:
        try:
            user = CustomUser.objects.get(id=request.session['user_id'])
            cart_tours = OrderTour.objects.filter(customer=user, ordered=False)
            cart_hotels = OrderHotel.objects.filter(customer=user, ordered=False)
            
            if cart_tours or cart_hotels:
                messages.warning(request, "You still have items in your cart!")
        except CustomUser.DoesNotExist:
            pass
    
    context = {
        'booking_id': booking_id,
        'total_amount': total_amount,
    }
    return render(request, 'blog/thank_you.html', context)


def orderHotel(request, id):
    # Check if user is logged in
    if 'user_id' not in request.session:
        messages.error(request, "Please login to book hotels.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        hotel = Hotel.objects.get(id=id)
        
        # Check if already in cart
        if OrderHotel.objects.filter(customer=user, hotel=hotel, ordered=False).exists():
            messages.warning(request, "This hotel is already in your cart!")
        else:
            # Get form data
            hotelTravellers = int(request.POST.get('hotelTravellers', 1))
            hotelDate = request.POST.get('hotelDate', None)
            if not hotelDate:
                messages.error(request, "Please select a date for your hotel booking.")
                return redirect('blog:hotel_detail', id=hotel.id)
            from datetime import datetime
            try:
                hotelDate = datetime.strptime(hotelDate, '%Y-%m-%d').date()
            except ValueError:
                messages.error(request, "Invalid date format. Please select a valid date.")
                return redirect('blog:hotel_detail', id=hotel.id)
            
            OrderHotel.objects.create(
                customer=user, 
                hotel=hotel, 
                hotelTravellers=hotelTravellers,
                hotelDate=hotelDate,
                ordered=False
            )
            messages.success(request, f"{hotel.name} added to your cart successfully!")
        
        return redirect('blog:cart')
    except (CustomUser.DoesNotExist, Hotel.DoesNotExist):
        messages.error(request, "Error processing your request.")
        return redirect('blog:services')


def tour_edit(request, id):
    # Check if user is logged in and is staff
    if 'user_id' not in request.session:
        messages.error(request, "Please login to edit tours.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        if not user.is_staff:
            messages.error(request, "You don't have permission to edit tours.")
            return redirect('blog:index')
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('blog:login')

    tour = Tour.objects.get(id=id)
    form = TourForm(instance=tour)

    if request.method == 'POST':
        form = TourForm(request.POST, request.FILES, instance=tour)
        if form.is_valid():
            form.save()
            messages.success(request, "Tour updated successfully!")
            return redirect('blog:tours_list')

    return render(request, 'blog/edit_tour.html', {'form': form})


def detail_view(request, id):
    from django.shortcuts import get_object_or_404
    tour = get_object_or_404(Tour, id=id)
    return render(request, "blog/detail_view.html", {'tour': tour})


def tour_delete(request, id):
    # Check if user is logged in and is staff
    if 'user_id' not in request.session:
        messages.error(request, "Please login to delete tours.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        if not user.is_staff:
            messages.error(request, "You don't have permission to delete tours.")
            return redirect('blog:index')
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('blog:login')

    tour = get_object_or_404(Tour, id=id)

    if request.method == "POST":
        if request.POST.get('submit') == 'Yes':
            tour.delete()
            messages.success(request, "Tour deleted successfully!")
            return redirect('blog:tours_list')
        else:
            return redirect('blog:tours_list')

    return render(request, "blog/delete_tour.html", {'tour': tour})


def tours(request):
    tours = Tour.objects.all()
    context = {
        'tours': tours,
        'today': datetime.now().date(),
    }
    return render(request, 'blog/tours.html', context)


def tours_list(request):
    # Check if user is logged in and is staff
    if 'user_id' not in request.session:
        messages.error(request, "Please login to view tours list.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        if not user.is_staff:
            messages.error(request, "You don't have permission to view tours list.")
            return redirect('blog:index')
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('blog:login')

    context = {'tours': Tour.objects.all()}
    return render(request, 'blog/tours_list.html', context)

# ------------ Authentication Operations -----------------
def signUp_view(request):
    if request.method == 'POST':
        form = CustomSignUpForm(request.POST)
        if form.is_valid():
            # Check if email already exists
            if CustomUser.objects.filter(email=form.cleaned_data['email']).exists():
                messages.error(request, "This email address is already registered. Please use a different email or try logging in.")
                return render(request, 'accounts/sign_up.html', {'form': form})
            
            # Create new user
            user = CustomUser.objects.create(
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],  # In real app, hash this
                name=form.cleaned_data['name']
            )
            
            messages.success(request, f"Account created successfully! Please login with your email and password.")
            return redirect('blog:login')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomSignUpForm()

    return render(request, 'accounts/sign_up.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = CustomLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            
            try:
                user = CustomUser.objects.get(email=email, password=password)
                if user.is_active:
                    # Set session
                    request.session['user_id'] = user.id
                    request.session['username'] = user.name
                    
                    messages.success(request, f"Welcome back, {user.name}! You have been successfully logged in.")
                    return redirect('blog:index')
                else:
                    messages.error(request, "Your account is disabled.")
            except CustomUser.DoesNotExist:
                messages.error(request, "Invalid email or password. Please try again.")
    else:
        form = CustomLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    # Clear session
    request.session.flush()
    messages.success(request, "You have been successfully logged out.")
    return redirect('blog:index')


def profile_view(request):
    # Check if user is logged in
    if 'user_id' not in request.session:
        messages.error(request, "Please login to view your profile.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        
        # Get user's orders
        tour_orders = OrderTour.objects.filter(customer=user, ordered=True)[:3]
        hotel_orders = OrderHotel.objects.filter(customer=user, ordered=True)[:3]
        
        context = {
            'user': user,
            'tour_orders': tour_orders,
            'hotel_orders': hotel_orders,
            'total_tours': OrderTour.objects.filter(customer=user, ordered=True).count(),
            'total_hotels': OrderHotel.objects.filter(customer=user, ordered=True).count(),
        }
        
        return render(request, 'accounts/profile.html', context)
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('blog:login')


def base_admin_view(request):
    # Check if user is logged in and is staff
    if 'user_id' not in request.session:
        messages.error(request, "Please login to access admin panel.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        if not user.is_staff:
            messages.error(request, "You don't have permission to access admin panel.")
            return redirect('blog:index')
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('blog:login')

    # Get statistics
    total_users = CustomUser.objects.count()
    total_tours = Tour.objects.count()
    total_hotels = Hotel.objects.count()
    total_bookings = OrderTour.objects.filter(ordered=True).count() + OrderHotel.objects.filter(ordered=True).count()
    
    # Get recent orders
    recent_orders = list(OrderTour.objects.filter(ordered=True)[:5]) + list(OrderHotel.objects.filter(ordered=True)[:5])
    recent_orders.sort(key=lambda x: x.order_date, reverse=True)
    recent_orders = recent_orders[:5]

    context = {
        'total_users': total_users,
        'total_tours': total_tours,
        'total_hotels': total_hotels,
        'total_bookings': total_bookings,
        'recent_orders': recent_orders,
    }
    
    return render(request, 'blog/admin_dashboard.html', context)


def order(request):
    # Check if user is logged in
    if 'user_id' not in request.session:
        messages.error(request, "Please login to view your orders.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        orders = OrderTour.objects.filter(customer=user, ordered=True)
        return render(request, 'blog/orders.html', {'orders': orders})
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('blog:login')


def users_list(request):
    # Check if user is logged in and is staff
    if 'user_id' not in request.session:
        messages.error(request, "Please login to view users list.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        if not user.is_staff:
            messages.error(request, "You don't have permission to view users list.")
            return redirect('blog:index')
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('blog:login')

    users = CustomUser.objects.all()
    return render(request, 'blog/users_list.html', {'users': users})


def user_detail(request, id):
    # Check if user is logged in and is staff
    if 'user_id' not in request.session:
        messages.error(request, "Please login to view user details.")
        return redirect('blog:login')
    
    try:
        admin_user = CustomUser.objects.get(id=request.session['user_id'])
        if not admin_user.is_staff:
            messages.error(request, "You don't have permission to view user details.")
            return redirect('blog:index')
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('blog:login')

    user = get_object_or_404(CustomUser, id=id)
    return render(request, 'blog/user_detail.html', {'user': user})


def order_delete(request, id):
    # Check if user is logged in
    if 'user_id' not in request.session:
        messages.error(request, "Please login to delete orders.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        order = OrderTour.objects.get(id=id, customer=user)
        
        if request.method == "POST":
            if request.POST.get('submit') == 'Yes':
                order.delete()
                messages.success(request, "Order deleted successfully!")
                return redirect('blog:order')
            else:
                return redirect('blog:order')
        
        return render(request, 'blog/delete_order.html', {'order': order})
    except (CustomUser.DoesNotExist, OrderTour.DoesNotExist):
        messages.error(request, "Order not found.")
        return redirect('blog:order')


def hotel_edit(request, id):
    # Check if user is logged in and is staff
    if 'user_id' not in request.session:
        messages.error(request, "Please login to edit hotels.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        if not user.is_staff:
            messages.error(request, "You don't have permission to edit hotels.")
            return redirect('blog:index')
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('blog:login')

    hotel = Hotel.objects.get(id=id)
    form = HotelForm(instance=hotel)

    if request.method == 'POST':
        form = HotelForm(request.POST, request.FILES, instance=hotel)
        if form.is_valid():
            form.save()
            messages.success(request, "Hotel updated successfully!")
            return redirect('blog:hotels_list')

    return render(request, 'blog/edit_hotel.html', {'form': form})


def hotel_delete(request, id):
    # Check if user is logged in and is staff
    if 'user_id' not in request.session:
        messages.error(request, "Please login to delete hotels.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        if not user.is_staff:
            messages.error(request, "You don't have permission to delete hotels.")
            return redirect('blog:index')
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('blog:login')

    hotel = get_object_or_404(Hotel, id=id)

    if request.method == "POST":
        if request.POST.get('submit') == 'Yes':
            hotel.delete()
            messages.success(request, "Hotel deleted successfully!")
            return redirect('blog:hotels_list')
        else:
            return redirect('blog:hotels_list')

    return render(request, "blog/delete_hotel.html", {'hotel': hotel})


def hotels_list(request):
    # Check if user is logged in and is staff
    if 'user_id' not in request.session:
        messages.error(request, "Please login to view hotels list.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        if not user.is_staff:
            messages.error(request, "You don't have permission to view hotels list.")
            return redirect('blog:index')
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('blog:login')

    hotels = Hotel.objects.all()
    return render(request, 'blog/hotels_list.html', {'hotels': hotels})


def hotel_detail_admin(request, id):
    # Check if user is logged in and is staff
    if 'user_id' not in request.session:
        messages.error(request, "Please login to view hotel details.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        if not user.is_staff:
            messages.error(request, "You don't have permission to view hotel details.")
            return redirect('blog:index')
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('blog:login')

    hotel = get_object_or_404(Hotel, id=id)
    return render(request, 'blog/hotel_detail_admin.html', {'hotel': hotel})


def hotel_detail(request, id):
    hotel = get_object_or_404(Hotel, id=id)
    return render(request, 'blog/hotel_detail.html', {'hotel': hotel})


def myHotelOrders(request):
    # Check if user is logged in
    if 'user_id' not in request.session:
        messages.error(request, "Please login to view your hotel orders.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        orders = OrderHotel.objects.filter(customer=user, ordered=True)
        return render(request, 'blog/hotel_orders.html', {'orders': orders})
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('blog:login')


def orderHotelDelete(request, id):
    # Check if user is logged in
    if 'user_id' not in request.session:
        messages.error(request, "Please login to delete hotel orders.")
        return redirect('blog:login')
    
    try:
        user = CustomUser.objects.get(id=request.session['user_id'])
        order = OrderHotel.objects.get(id=id, customer=user)
        
        if request.method == "POST":
            if request.POST.get('submit') == 'Yes':
                order.delete()
                messages.success(request, "Hotel order deleted successfully!")
                return redirect('blog:myHotelOrders')
            else:
                return redirect('blog:myHotelOrders')
        
        return render(request, 'blog/delete_hotel_order.html', {'order': order})
    except (CustomUser.DoesNotExist, OrderHotel.DoesNotExist):
        messages.error(request, "Order not found.")
        return redirect('blog:myHotelOrders')