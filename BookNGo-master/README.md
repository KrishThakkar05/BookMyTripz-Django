# BookNGo - Django Travel Booking System

A modern, clean, and beginner-friendly Django web application for booking tours and hotels.

## 🚀 Features

- **Tour Booking**: Browse and book travel tours
- **Hotel Booking**: Find and reserve hotels
- **User Authentication**: Sign up, login, and profile management
- **Shopping Cart**: Add tours and hotels to cart before checkout
- **Admin Panel**: Manage tours, hotels, and users
- **Responsive Design**: Works on desktop and mobile devices

## 🛠️ Technology Stack

- **Backend**: Django 3.2.8
- **Database**: SQLite (can be easily changed to PostgreSQL/MySQL)
- **Frontend**: Bootstrap 5, Font Awesome
- **Python**: 3.8+

## 📁 Project Structure

```
BookNGo/
├── web_tech_django/
│   ├── apps/
│   │   └── blog/                 # Main application
│   │       ├── models.py         # Database models
│   │       ├── views.py          # View functions
│   │       ├── urls.py           # URL patterns
│   │       ├── forms.py          # Django forms
│   │       └── admin.py          # Admin configuration
│   ├── templates/                # HTML templates
│   │   ├── base.html            # Base template
│   │   ├── blog/                # Blog app templates
│   │   └── accounts/            # Authentication templates
│   ├── media/                   # User uploaded files
│   │   └── uploads/
│   │       ├── tours/           # Tour images
│   │       └── hotels/          # Hotel images
│   ├── settings.py              # Django settings
│   └── urls.py                  # Main URL configuration
├── manage.py                    # Django management script
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd BookNGo-master
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create a superuser (admin)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Open your browser**
   - Main site: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## 📋 Models

### CustomUser
- `email`: User's email address (unique)
- `password`: User's password
- `name`: User's full name
- `is_staff`: Admin privileges
- `is_active`: Account status
- `date_joined`: Registration date

### Tour
- `name`: Tour name
- `description`: Tour description
- `started`: Start date
- `duration`: Duration in days
- `price`: Price in rupees
- `image`: Tour image

### Hotel
- `name`: Hotel name
- `city`: Hotel location
- `price`: Price per person
- `hotelClass`: Star rating
- `image`: Hotel image

### OrderTour & OrderHotel
- Customer relationship
- Item relationship (tour/hotel)
- Number of travelers
- Travel date
- Total price
- Order status

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-email-password
```

### Database

The project uses SQLite by default. To use PostgreSQL or MySQL:

1. Install the database adapter:
   ```bash
   pip install psycopg2-binary  # For PostgreSQL
   # or
   pip install mysqlclient      # For MySQL
   ```

2. Update `settings.py`:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.postgresql',
           'NAME': 'your_db_name',
           'USER': 'your_db_user',
           'PASSWORD': 'your_db_password',
           'HOST': 'localhost',
           'PORT': '5432',
       }
   }
   ```

## 🎯 Usage

### For Users

1. **Browse Tours**: Visit `/tours/` to see available tours
2. **Browse Hotels**: Visit `/services/` to see available hotels
3. **Sign Up**: Create an account at `/signup/`
4. **Add to Cart**: Add tours/hotels to your cart
5. **Checkout**: Complete your booking
6. **View Orders**: Check your booking history

### For Admins

1. **Access Admin Panel**: Visit `/admin/` or use the custom dashboard
2. **Manage Tours**: Add, edit, or delete tours
3. **Manage Hotels**: Add, edit, or delete hotels
4. **View Users**: Monitor user registrations
5. **View Orders**: Track booking statistics

## 🎨 Customization

### Styling

The project uses Bootstrap 5 for styling. To customize:

1. Modify `templates/base.html` for global styles
2. Update individual template files for specific pages
3. Add custom CSS in the `<style>` section of templates

### Adding New Features

1. **New Models**: Add to `models.py` and run migrations
2. **New Views**: Add to `views.py` and update `urls.py`
3. **New Templates**: Create in the appropriate template directory
4. **New Forms**: Add to `forms.py`

## 🐛 Troubleshooting

### Common Issues

1. **Migration Errors**
   ```bash
   python manage.py makemigrations --empty blog
   python manage.py migrate
   ```

2. **Static Files Not Loading**
   ```bash
   python manage.py collectstatic
   ```

3. **Media Files Not Uploading**
   - Ensure `MEDIA_ROOT` is properly configured
   - Check file permissions

4. **Email Not Working**
   - Verify email settings in `settings.py`
   - Check email credentials

### Debug Mode

For development, ensure `DEBUG = True` in `settings.py`. For production:

1. Set `DEBUG = False`
2. Configure `ALLOWED_HOSTS`
3. Use a production database
4. Set up proper static file serving

## 📝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🤝 Support

For support and questions:
- Create an issue on GitHub
- Contact the development team

## 🎉 Acknowledgments

- Django team for the amazing framework
- Bootstrap team for the responsive design framework
- Font Awesome for the beautiful icons

---

**Happy Coding! 🚀** 