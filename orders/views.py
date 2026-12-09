from django.shortcuts import render, redirect
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.http import HttpResponse
from django.template.response import TemplateResponse
from django.views.generic import View
from django.views.decorators.csrf import csrf_exempt
import json
import uuid
from yookassa import Configuration, Payment
from yookassa.domain.notification import WebhookNotificationFactory, WebhookNotificationEventType
from decimal import Decimal

from .forms import OrderForm
from .models import Order, OrderItem
from cart.views import CartMixin
from main.models import ProductSize


Configuration.account_id = settings.YOOKASSA_SHOP_ID
Configuration.secret_key = settings.YOOKASSA_SECRET_KEY


@method_decorator(login_required(login_url='users:login'), name='dispatch')
class CheckoutView(CartMixin, View):
    def get(self, request):
        cart = self.get_cart(request)

        if cart.total_items == 0:
            return redirect('cart:cart_modal')

        form = OrderForm(user=request.user)

        context = {
            'form': form,
            'cart': cart,
            'cart_items': cart.items.select_related('product', 'product_size__size').order_by('added_at'),
            'total_price': cart.subtotal,
        }


        if request.headers.get('HX-Request'):
            return TemplateResponse(request, 'orders/checkout_content.html', context)
        return render(request, 'orders/checkout.html', context)

    def post(self, request):
        cart = self.get_cart(request)
        payment_provider = request.POST.get('payment_provider')

        if cart.total_items == 0:
            return redirect('cart:cart_modal')

        total_price = cart.subtotal
        form_data = request.POST.copy()
        if not form_data.get('email'):
            form_data['email'] = request.user.email

        form = OrderForm(form_data, user=request.user)

        if form.is_valid():
            order = Order.objects.create(
                user=request.user,
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                email=form.cleaned_data['email'],
                company=form.cleaned_data['company'],
                address1=form.cleaned_data['address1'],
                address2=form.cleaned_data['address2'],
                city=form.cleaned_data['city'],
                country=form.cleaned_data['country'],
                province=form.cleaned_data['province'],
                postal_code=form.cleaned_data['postal_code'],
                phone=form.cleaned_data['phone'],
                special_instructions='',
                total_price=total_price,
                payment_provider=payment_provider,
                delivery_method=form.cleaned_data['delivery_method'],
            )

            for item in cart.items.select_related('product_size__size').order_by('added_at'):
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    size=item.product_size,
                    quantity=item.quantity,
                    price=item.product.price or Decimal('0.00')
                )


            cart.clear()


            if payment_provider == 'yookassa':
                idempotence_key = str(uuid.uuid4())
                payment = Payment.create({
                    "amount": {
                        "value": str(order.total_price),
                        "currency": "RUB"
                    },
                    "confirmation": {
                        "type": "redirect",
                        "return_url": request.build_absolute_uri('/orders/payment/success/')
                    },
                    "capture": True,
                    "description": f"Заказ #{order.id}",
                    "metadata": {
                        "order_id": order.id
                    }
                }, idempotence_key)

                order.yookassa_payment_id = payment.id
                order.save()
                return redirect(payment.confirmation.confirmation_url)


        context = {
            'form': form,
            'cart': cart,
            'cart_items': cart.items.select_related('product', 'product_size__size').order_by('added_at'),
            'total_price': cart.subtotal,
        }


        if request.headers.get('HX-Request'):
            return TemplateResponse(request, 'orders/checkout_content.html', context)
        return render(request, 'orders/checkout.html', context)


@csrf_exempt
def yookassa_webhook(request):
    if request.method == 'POST':
        event_json = json.loads(request.body)
        try:
            notification = WebhookNotificationFactory().create(event_json)
            if notification.event == WebhookNotificationEventType.PAYMENT_SUCCEEDED:
                payment = notification.object
                order_id = payment.metadata.get('order_id')
                if order_id:
                    try:
                        order = Order.objects.get(id=order_id)
                        order.status = 'processing'
                        order.save()
                    except Order.DoesNotExist:
                        pass
        except Exception:
            return HttpResponse(status=400)
    return HttpResponse(status=200)