from django.urls import path
from . import views

urlpatterns = [
    path('', views.material_list, name='material_list'),
    path('upload/', views.upload_material, name='upload_material'),
    path('register/', views.register, name='register'),
    path('<int:pk>/', views.material_detail, name='material_detail'),
    path('<int:pk>/comment/', views.add_comment, name='add_comment'),
    path('<int:pk>/rate/', views.add_rating, name='add_rating'),
]

