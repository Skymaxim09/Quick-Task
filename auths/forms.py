from django.contrib.auth.forms import UserCreationForm
from .models import User

class SignUpForms(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('email', 'username')