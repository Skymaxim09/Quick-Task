from django.contrib.auth import get_user_model

def get_deleted_user():
    User = get_user_model()
    user, _ = User.objects.get_or_create(
        username='deleted_user', email='deleteduser@example.com'
    )
    return user