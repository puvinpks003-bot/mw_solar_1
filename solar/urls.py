from django.urls import path
from .views import (
    LandingView, SignupView, LoginView, LogoutView, 
    DashboardView, CalculatorView, HistoryView, ProfileView
)

urlpatterns = [
    path('', LandingView.as_view(), name='landing'),
    path('signup/', SignupView.as_view(), name='signup'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('calculator/', CalculatorView.as_view(), name='calculator'),
    path('history/', HistoryView.as_view(), name='history'),
    path('profile/', ProfileView.as_view(), name='profile'),
]
