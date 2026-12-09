from django import forms
from django.utils.html import strip_tags

class OrderForm(forms.Form):
    DELIVERY_CHOICES = (
        ('pickup', 'Самовывоз'),
        ('delivery', 'Доставка'),
    )

    delivery_method = forms.ChoiceField(
        choices=DELIVERY_CHOICES,
        widget=forms.RadioSelect,
        initial='pickup',
        label='Способ получения'
    )

    first_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'class': 'w-full px-4 py-3 border border-[#333] bg-[#0f0f0f] text-white focus:outline-none focus:border-[#ffcc00]', 'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'class': 'w-full px-4 py-3 border border-[#333] bg-[#0f0f0f] text-white focus:outline-none focus:border-[#ffcc00]', 'placeholder': 'Last Name'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'w-full px-4 py-3 border border-[#333] bg-[#0f0f0f] text-gray-500 cursor-not-allowed', 'readonly': 'readonly'})
    )
    company = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={'class': 'w-full px-4 py-3 border border-[#333] bg-[#0f0f0f] text-white focus:outline-none focus:border-[#ffcc00]', 'placeholder': 'Company (optional)'})
    )
    address1 = forms.CharField(
        max_length=255, required=False,
        widget=forms.TextInput(attrs={'class': 'w-full px-4 py-3 border border-[#333] bg-[#0f0f0f] text-white focus:outline-none focus:border-[#ffcc00]', 'placeholder': 'Address Line 1'})
    )
    address2 = forms.CharField(
        max_length=255, required=False,
        widget=forms.TextInput(attrs={'class': 'w-full px-4 py-3 border border-[#333] bg-[#0f0f0f] text-white focus:outline-none focus:border-[#ffcc00]', 'placeholder': 'Address Line 2 (optional)'})
    )
    city = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={'class': 'w-full px-4 py-3 border border-[#333] bg-[#0f0f0f] text-white focus:outline-none focus:border-[#ffcc00]', 'placeholder': 'City'})
    )
    country = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={'class': 'w-full px-4 py-3 border border-[#333] bg-[#0f0f0f] text-white focus:outline-none focus:border-[#ffcc00]', 'placeholder': 'Country'})
    )
    province = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={'class': 'w-full px-4 py-3 border border-[#333] bg-[#0f0f0f] text-white focus:outline-none focus:border-[#ffcc00]', 'placeholder': 'State/Province'})
    )
    postal_code = forms.CharField(
        max_length=20, required=False,
        widget=forms.TextInput(attrs={'class': 'w-full px-4 py-3 border border-[#333] bg-[#0f0f0f] text-white focus:outline-none focus:border-[#ffcc00]', 'placeholder': 'Postal Code'})
    )
    phone = forms.CharField(
        max_length=15, required=False,
        widget=forms.TextInput(attrs={'class': 'w-full px-4 py-3 border border-[#333] bg-[#0f0f0f] text-white focus:outline-none focus:border-[#ffcc00]', 'placeholder': 'Phone (optional)'})
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['first_name'].initial = user.first_name
            self.fields['last_name'].initial = user.last_name
            self.fields['email'].initial = user.email
            self.fields['company'].initial = user.company
            self.fields['address1'].initial = user.address1
            self.fields['address2'].initial = user.address2
            self.fields['city'].initial = user.city
            self.fields['country'].initial = user.country
            self.fields['province'].initial = user.province
            self.fields['postal_code'].initial = user.postal_code
            self.fields['phone'].initial = user.phone

    def clean(self):
        cleaned_data = super().clean()
        delivery_method = cleaned_data.get('delivery_method')
        address1 = cleaned_data.get('address1')
        city = cleaned_data.get('city')

        if delivery_method == 'delivery':
            if not address1:
                self.add_error('address1', 'Укажите адрес доставки')
            if not city:
                self.add_error('city', 'Укажите город для доставки')

        for field in ['company', 'address1', 'address2', 'city', 'country', 'province', 'postal_code', 'phone']:
            if cleaned_data.get(field):
                cleaned_data[field] = strip_tags(cleaned_data[field])
        return cleaned_data