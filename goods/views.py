from django.shortcuts import get_object_or_404

from django.http import Http404
from django.views.generic import DetailView, ListView

from goods.models import Products
from goods.utils import q_search


# Catalog view with filtering, sorting and search.
class CatalogView(ListView):
    model = Products
    template_name = 'goods/catalog.html'
    context_object_name = 'goods'
    paginate_by = 3
    allow_empty = False
    
    
    # Returns products by category or search query, with filters applied.
    def get_queryset(self):
        category_slug = self.kwargs.get('category_slug')
        on_sale = self.request.GET.get("on_sale")
        order_by = self.request.GET.get("order_by")
        query = self.request.GET.get("q")
        
        if category_slug == "all":
            goods = super().get_queryset()
        elif query:
            goods = q_search(query)
        else:
            goods = super().get_queryset().filter(category__slug=category_slug)
            if not goods.exists():
                raise Http404()

        if on_sale:
            goods = goods.filter(discount__gt=0)

        if order_by and order_by != "default":
            goods = goods.order_by(order_by)
            
        return goods
   
    # Adds the title and the category slug to the context.
    def get_context_data(self, **kwargs):
        context= super().get_context_data(**kwargs)
        context['title'] = 'HOME - Catalog'
        context['slug_url'] = self.kwargs.get('category_slug')
        return context

# Single product page view.
class ProductView(DetailView):

    template_name = 'goods/product.html'
    slug_url_kwarg = "product_slug"
    context_object_name = 'product'
    
    # Returns the product by the slug from the URL.
    def get_object(self, queryset = None):
        return get_object_or_404(Products, slug=self.kwargs.get(self.slug_url_kwarg)) 
    
    # Adds the product name to the context as the title.
    def get_context_data(self, **kwargs):
        context =  super().get_context_data(**kwargs)
        context['title'] = self.object.name
        return context

