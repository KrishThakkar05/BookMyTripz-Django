from .models import CustomUser


def user_context(request):
    """Context processor to make user session data available in all templates"""
    context = {
        'user_id': None,
        'username': None,
        'is_staff': False,
    }
    
    if 'user_id' in request.session:
        try:
            user = CustomUser.objects.get(id=request.session['user_id'])
            context.update({
                'user_id': user.id,
                'username': user.name,  # Use name for display
                'is_staff': user.is_staff,
            })
        except CustomUser.DoesNotExist:
            # Clear invalid session
            request.session.flush()
    
    return context 