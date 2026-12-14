
from django import forms
from .models import UserProfile


class UserProfileForm(forms.ModelForm):

    class Meta:
        model = UserProfile

        fields = [
            'full_name',
            'phone_number',
            'age',
            'gender',
            'date_of_birth',
            'address',
            'city',
            'district',
            'state',
            'pincode',
            'emergency_contact',
            'blood_group',
        ]

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)

            for field in self.fields.values():
                 field.widget.attrs.update({
                'class': 'form-control'
            })

        widgets = {
            'date_of_birth': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'address': forms.Textarea(
                attrs={'rows': 3}
            ),
        }
