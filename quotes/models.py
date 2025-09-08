from django.db import models
from django.core.exceptions import ValidationError

# Create your models here.
class Source(models.Model):
    BOOK = 'book'
    MOVIE = 'movie'
    SERIES = 'series'
    SOURCE_TYPES = [
        ('book', 'Книга'), 
        ('movie', 'Фильм'),
        ('series', 'Сериал')
    ]

    name = models.CharField(max_length=255, unique=True, verbose_name='Название')
    type = models.CharField(max_length=30, choices=SOURCE_TYPES, verbose_name='Тип')

    def __str__(self):
        match self.type:
            case self.BOOK:
                emoji = '📖'
            case self.MOVIE:
                emoji = '🎬'
            case self.SERIES:
                emoji = '📺'
            case _:
                emoji = '❓'

        return f'{emoji} {self.name}'

class Quote(models.Model):
    text = models.TextField(max_length=1000, unique=True, verbose_name='Текст цитаты', error_messages={
        'unique': 'Цитата с таким текстом уже существует'
    })
    source = models.ForeignKey(Source, on_delete=models.RESTRICT, verbose_name='Источник')
    weight = models.IntegerField(default=1, verbose_name='Вес')
    likes = models.IntegerField(default=0, verbose_name='Лайки')
    dislikes = models.IntegerField(default=0, verbose_name='Дизлайки')
    views = models.IntegerField(default=0, verbose_name='Просмотры')

    def clean(self):
        quote_count = Quote.objects.filter(source=self.source).exclude(pk=self.pk).count()
        
        if quote_count >= 3:
            raise ValidationError({'source': "Превышен лимит цитат для этого источника"})
    
    def __str__(self):
        return  f"«{self.text[:70]}...» {self.source}"
