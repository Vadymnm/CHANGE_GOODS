from django.db import models
from django.contrib.auth.models import User

#  ***********************


class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

#  ***********************


class Item(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    image = models.ImageField(upload_to='products/%Y/%m/%d', blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='items')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='items')
    created_at = models.DateTimeField(auto_now_add=True)
    upgraded_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

#  ***********************



#  ***********************


class ExchangeOffer(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидание'),
        ('accepted', 'Принято'),
        ('declined', 'Отклонено'),
    ]
    from_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_offers')
    offered_item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='offered_item')
    target_item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='target_item')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def accept(self):
        self.status = 'accepted'
        self.save()
        # Здесь можно добавить дополнительную логику, например, менять владельцев товаров

    def decline(self):
        self.status = 'declined'
        self.save()

    def __str__(self):
        return f'Предложение от {self.from_user.username} на обмен {self.offered_item} на {self.target_item}'
