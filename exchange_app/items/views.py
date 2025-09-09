from django.shortcuts import render, redirect, get_object_or_404
from .models import Item, Category, User, ExchangeOffer
from django.db.models import Count
from django.contrib import messages
from .forms import UserRegistrationForm, CustomLoginForm, ItemForm, DeleteItemForm, ExchangeOfferForm, OfferIdForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden


# ***************************************************************
def item_list(request):
    categories = Category.objects.all()
    items_by_category = {category: category.items.all() for category in categories}
    return render(request, 'items/item_list.html', {'items_by_category': items_by_category})

# ***************************************************************
def item_detail(request, id):
    item = get_object_or_404(Item, id=id)
    return render(request, 'items/item_detail.html', {'item': item})

# ***************************************************************
def items_by_owner(request):
#     Получаем всех пользователей с их товарами и количеством
    users_with_items = User.objects.annotate(items_count=Count('items')).prefetch_related('items')
    # for usr in users_with_items:
    #     print(usr)
    return render(request, 'items/items_by_owner.html', {'users_with_items': users_with_items})


# ***************************************************************

def login_view(request):
    form = CustomLoginForm()
    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('/')  # перенаправление на главную страницу
    else:
        form = CustomLoginForm()
    return render(request, 'items/login.html', {'form': form})

# ***************************************************************
def logout_view(request):
    logout(request)
    return redirect('/')  # перенаправление на главную страницу

# ***************************************************************
def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])  # Хэшируем пароль
            user.save()
            messages.success(request, 'Регистрация прошла успешно! Вы можете войти.')
            return redirect('login')  # Перенаправление на страницу входа
    else:
        form = UserRegistrationForm()

    return render(request, 'items/register.html', {'form': form})


# ***************************************************************
@login_required
def add_item(request):
    if request.method == 'POST':
        form = ItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.owner = request.user  # Привязываем товар к текущему пользователю
            item.save()
            return redirect('item_list')  # Перенаправляем на страницу со списком товаров
    else:
        form = ItemForm()
    return render(request, 'items/add_item.html', {'form': form})

# ***************************************************************
@login_required
def delete_item_by_id(request):
    if request.method == 'POST':
        form = DeleteItemForm(request.POST)
        if form.is_valid():
            item_id = form.cleaned_data['item_id']
            item = get_object_or_404(Item, id=item_id)
            if item.owner != request.user:
                return HttpResponseForbidden("Вы не можете удалять чужие товары.")
            item.delete()
            return redirect('item_list')
    else:
        form = DeleteItemForm()

    return render(request, 'items/delete_item_by_id.html', {'form': form})

# ***************************************************************


@login_required
def propose_trade_(request):
    if request.method == 'POST':
        form = ExchangeOfferForm(request.POST, user=request.user)
        if form.is_valid():
            offered_item_id = form.cleaned_data['offered_item_id']
            target_item = form.cleaned_data['target_item']
            offered_item = get_object_or_404(Item, id=offered_item_id)
#            print("!! - ", offered_item_id, offered_item)
            # Проверка: нельзя предложить чужой товар
            if offered_item.owner != request.user:
                return HttpResponseForbidden("Вы можете предлагать только свои товары !!!.")

            # Создание предложения обмена
            ExchangeOffer.objects.create(
                from_user=request.user,
                target_item=target_item,
                offered_item=offered_item,
                status='pending')
            return redirect('exchange_offers_list')
    else:
        form = ExchangeOfferForm(user=request.user)

    return render(request, 'items/propose_trade_.html', {'form': form})


# ***************************************************************
@login_required
def accept_exchange_offer(request, offer_id):
    offer = get_object_or_404(ExchangeOffer, id=offer_id)

    # Проверяем, что текущий пользователь — владелец target_item (тот, кто должен принять предложение)
    if offer.target_item.owner != request.user:
        return HttpResponseForbidden("Вы не можете принять это предложение.")

    offer.accept()

    # При необходимости — поменять владельцев товаров
    offered_item = offer.offered_item
    target_item = offer.target_item
    from_user = offer.from_user
    to_user = request.user

    # Меняем владельцев товаров
    offered_item.owner = to_user
    target_item.owner = from_user
    offered_item.save()
    target_item.save()

    return redirect('exchange_offers_list')  # или нужный URL

# ***************************************************************
@login_required
def decline_exchange_offer(request, offer_id):
    offer = get_object_or_404(ExchangeOffer, id=offer_id)

    # Проверяем, что текущий пользователь — владелец target_item (тот, кто должен отклонить предложение)
    if offer.target_item.owner != request.user:
        return HttpResponseForbidden("Вы не можете отклонить это предложение.")

    # Меняем статус или удаляем предложение обмена
    # Вариант 1 — удалить
    offer.delete()

    # Вариант 2 — изменить статус
    # offer.decline()

    return redirect('exchange_offers_list')

# ***************************************************************
def exchange_offers_list(request):
    offers = ExchangeOffer.objects.all().order_by('-created_at')  # все предложения, сортировка по дате
#    print(offers)
    return render(request, 'items/exchange_offers_list.html', {'offers': offers})

# ***************************************************************


@login_required
def edit_offer(request):
    if request.method == 'POST':
        if 'offer_id_submit' in request.POST:
            # Пользователь отправил ID предложения
            id_form = OfferIdForm(request.POST)
            if id_form.is_valid():
                item_id = id_form.cleaned_data['offer_id']
                print('item_id1:', item_id)
                try:
#                    offer = Item.objects.get(id=item_id, user=request.user)
                    offer = Item.objects.get(id=item_id, owner=request.user)
                    print('offer1:', offer)
                    # Создаем форму редактирования с данными предложения
                    offer_form = ItemForm(instance=offer)
                    return render(request, 'items/edit_item_form.html', {
                        'offer_form': offer_form,
                        'offer': offer,
                    })
                except Item.DoesNotExist:
                    id_form.add_error('offer_id', 'Предложение с таким ID не найдено или не принадлежит вам.')
            # Если ошибка, покажем форму ввода ID с ошибкой
            return render(request, 'items/edit_item_id.html', {'id_form': id_form})

        elif 'offer_edit_submit' in request.POST:
            # Пользователь отправил форму редактирования
            item_id = request.POST.get('offer_id')
            print('item_id2:', item_id)
            offer = get_object_or_404(Item, id=item_id, owner=request.user)
            print('offer2:', offer)
            offer_form = ItemForm(request.POST, instance=offer)
            if offer_form.is_valid():
                offer_form.save()
#                return redirect('item_detail', item_id=item_id)
                return redirect('item_list')
#                return redirect('item_detail/item_id')
            else:
                return render(request, 'items/edit_item_form.html', {
                    'offer_form': offer_form,
                    'offer': offer,
                })

    else:
        # GET запрос — показываем форму для ввода ID
        id_form = OfferIdForm()
        return render(request, 'items/edit_item_id.html', {'id_form': id_form})

