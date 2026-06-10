from django.urls import path
from . import views

urlpatterns = [
    # 数据浏览
    path('countries/', views.country_list, name='country_list'),
    path('indicator-types/', views.indicator_types, name='indicator_types'),
    path('macro/', views.macro_data, name='macro_data'),
    path('market/', views.market_data, name='market_data'),
    path('timeseries/', views.timeseries_data, name='timeseries_data'),
]
