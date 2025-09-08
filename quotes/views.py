import json
import random

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views import View
from django.views.generic import ListView, FormView

from .forms import QuoteForm
from .models import Quote, Source

# Create your views here.
class AddQuoteView(FormView):
    template_name = "quote_form.html"
    form_class = QuoteForm
    success_url = "/quotes/"

    def form_valid(self, form):
        form.save()
        messages.success(self.request, "Цитата успешно сохранена!")
        return super().form_valid(form)

class QuoteListView(ListView):
    model = Quote
    template_name = 'quotes_list.html'
    context_object_name = 'quotes'

    def get(self, request, *args, **kwargs):
        if not request.GET: 
            return redirect(f"{request.path}?sort=likes&order=desc&limit=10")
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        qs = Quote.objects.all()

        source_id = self.request.GET.get('source')
        if source_id and source_id.isdigit():
            qs = qs.filter(source_id=source_id)

        source_type = self.request.GET.get('source_type')
        if source_type:
            qs = qs.filter(source__type=source_type)

        min_likes = self.request.GET.get('min_likes')
        if min_likes and min_likes.isdigit():
            qs = qs.filter(likes__gte=int(min_likes))

        min_dislikes = self.request.GET.get('min_dislikes')
        if min_dislikes and min_dislikes.isdigit():
            qs = qs.filter(dislikes__gte=int(min_dislikes))

        min_views = self.request.GET.get('min_views')
        if min_views and min_views.isdigit():
            qs = qs.filter(views__gte=int(min_views))

        query = self.request.GET.get('query', '')
        if query:
            qs = qs.filter(text__icontains=query)

        sort = self.request.GET.get('sort')
        order = self.request.GET.get('order')
        if order == 'desc':
            sort = f'-{sort}'
        qs = qs.order_by(sort, 'text')

        limit = self.request.GET.get('limit')
        if limit.isdigit():
            qs = qs[:int(limit)]

        return qs
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['sources'] = Source.objects.all()
        return context
    

class RandomQuoteView(View):
    
    def get(self, request):
        quote_list = list(Quote.objects.all())

        random_quote = None
        user_vote = None

        if quote_list:
            weights = [quote.weight for quote in quote_list]
            random_quote = random.choices(quote_list, weights=weights, k=1)[0]

            random_quote.views += 1
            random_quote.save()

            user_vote = request.session.get("voted_quotes", {}).get(str(random_quote.id))

        return render(request, 'random_quote.html', {
            'quote': random_quote,
            'user_vote': user_vote
        })
    

def vote_quote(request, pk):
    if request.method == "POST":
    
        import json
        body = json.loads(request.body.decode())
        vote_type = body.get("vote")

        quote = Quote.objects.get(pk=pk)
        voted_quotes = request.session.get("voted_quotes", {})
        prev_vote = voted_quotes.get(str(quote.id))

        if prev_vote == vote_type:
            # пользователь повторно нажал на кнопку, снимаем отметку
            if vote_type == 'like':
                quote.likes -= 1
            elif vote_type == 'dislike':
                quote.dislikes -= 1
            voted_quotes.pop(str(quote.id), None)

        else:
            # убираем противоположный голос
            if prev_vote == 'like':
                quote.likes -= 1
            elif prev_vote == 'dislike':
                quote.dislikes -= 1

            # ставим новый голос
            if vote_type == 'like':
                quote.likes += 1
            elif vote_type == 'dislike':
                quote.dislikes += 1

            voted_quotes[str(quote.id)] = vote_type

        quote.save(update_fields=["likes", "dislikes"])
        request.session['voted_quotes'] = voted_quotes

        return JsonResponse({
            "likes": quote.likes,
            "dislikes": quote.dislikes,
            "user_vote": voted_quotes.get(str(quote.id))
        })

