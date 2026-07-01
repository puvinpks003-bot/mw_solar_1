from django.shortcuts import render, redirect
from django.views import View
from django.views.generic import TemplateView, ListView
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from .forms import SignupForm, LoginForm, CalculatorForm
from .models import SolarCalculation
from .services import calculate_solar_investment
from django.urls import reverse_lazy

class LandingView(TemplateView):
    template_name = 'solar/landing.html'

class SignupView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        form = SignupForm()
        return render(request, 'solar/signup.html', {'form': form})

    def post(self, request):
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            # Log the user in after signup
            login(request, user, backend='solar.authentication.MobileNumberBackend')
            return redirect('dashboard')
        return render(request, 'solar/signup.html', {'form': form})

class LoginView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        form = LoginForm()
        return render(request, 'solar/login.html', {'form': form})

    def post(self, request):
        form = LoginForm(request.POST)
        if form.is_valid():
            mobile_number = form.cleaned_data.get('mobile_number')
            password = form.cleaned_data.get('password')
            user = authenticate(request, mobile_number=mobile_number, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard')
            else:
                messages.error(request, "Invalid mobile number or password.")
        return render(request, 'solar/login.html', {'form': form})

class LogoutView(View):
    def get(self, request):
        logout(request)
        return redirect('landing')

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'solar/dashboard.html'
    login_url = reverse_lazy('login')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Get latest calculation for dashboard stats
        latest_calc = SolarCalculation.objects.filter(user=self.request.user).first()
        context['latest_calc'] = latest_calc
        return context

class CalculatorView(LoginRequiredMixin, View):
    login_url = reverse_lazy('login')

    def get(self, request):
        form = CalculatorForm()
        return render(request, 'solar/calculator.html', {'form': form})

    def post(self, request):
        form = CalculatorForm(request.POST)
        if form.is_valid():
            monthly_bill = form.cleaned_data['monthly_bill']
            
            # Use service layer for business logic
            calc_data = calculate_solar_investment(monthly_bill)
            
            # Save to DB
            calculation = SolarCalculation.objects.create(
                user=request.user,
                **calc_data
            )
            
            # Redirect to dashboard where the latest calculation is shown with charts
            return redirect('dashboard')
            
        return render(request, 'solar/calculator.html', {'form': form})

class HistoryView(LoginRequiredMixin, ListView):
    model = SolarCalculation
    template_name = 'solar/history.html'
    context_object_name = 'calculations'
    login_url = reverse_lazy('login')

    def get_queryset(self):
        return SolarCalculation.objects.filter(user=self.request.user).order_by('-created_at')

class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'solar/profile.html'
    login_url = reverse_lazy('login')
