from django.urls import path
from django.views.generic import TemplateView
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('admin_login/', views.admin_login, name='admin_login'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin_logout/', views.admin_logout, name='admin_logout'),
    path('register/', views.register_user, name='register_user'),
    path('users/', views.list_users, name='list_users'),
    path('users/edit/<int:user_id>/', views.edit_user, name='edit_user'),
    path('add_product/', views.add_product, name='add_product'),
    path('products/', views.products, name='products'),
    path('product/delete/<int:pk>/', views.delete_product, name='delete_product'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('product_list/', views.product_list, name='product_list'),
    path('product_detail_user/<int:pk>/', views.product_detail_user, name='product_detail_user'),
    path('maintenance/', views.maintenance, name='maintenance'),
    path('contact/', views.contact , name='contact'),
] 