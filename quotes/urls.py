from django.urls import path
from . import views

urlpatterns = [
    path('add_quote/', views.AddQuoteView.as_view(), name='add_quote'),
    path('quotes/', views.QuoteListView.as_view(), name ='quotes_list'),
    path('random_quote/', views.RandomQuoteView.as_view(), name='random_quote'),
    path('', views.RandomQuoteView.as_view(), name='home'),
    path('vote/<int:pk>/', views.vote_quote, name='vote_quote')
    
]