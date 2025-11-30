from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth.hashers import make_password
from django.db import IntegrityError

from main.forms import ProductForm
from .models import CustomUser, Product  # If you're using a custom user model
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.utils import timezone


# Create your views here.

def home(request):
    logout(request)
    featured_products = Product.objects.filter(featured=True).order_by('-created_at')[:6]

    return render(request, 'user/index.html', {
        'featured_products': featured_products,
        'active_page': 'home'
    })



User = get_user_model()


def admin_login(request):
    if request.user.is_authenticated:
        if request.user.role in ['admin', 'cashier'] and request.user.is_activated:
            return redirect('admin_dashboard')
        else:
            logout(request)
            return redirect('/')

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if hasattr(user, 'role') and user.role in ['admin', 'cashier']:
                if user.is_activated:
                    login(request, user)
                    return redirect('admin_dashboard')
                else:
                    messages.error(request, "Your account is not activated.")
            else:
                messages.error(request, "You do not have permission to access this area.")
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, "admin_login/login/login.html")


@login_required(login_url='admin_login') 
def admin_dashboard(request):
    # Fetch data needed for the dashboard
    total_products = Product.objects.count()  # Count total products
    total_users = User.objects.count()  # Count total users
    total_products_sold = ...  # Logic to calculate total products sold
    recent_actions = ...  # Logic to fetch recent actions

    context = {
        'total_products': total_products,
        'total_users': total_users,
        'total_products_sold': total_products_sold,
        'recent_actions': recent_actions,
    }

    return render(request, 'admin_login/index.html', context)

def admin_logout(request):
    user = request.user
    logout(request)
    messages.info(request, "Logged out successfully!")
    if user.is_authenticated: 
        if user.is_superuser:  
            return redirect("admin_login")
    return redirect("admin_login")



@login_required(login_url='admin_login')
def register_user(request):
    if not request.user.is_authenticated or request.user.role != 'admin':
        messages.error(request, "You do not have permission to register users.")
        return redirect("admin_dashboard")  

    if request.method == "POST":
        username = request.POST.get("username").strip()
        first_name = request.POST.get("first_name").strip()
        last_name = request.POST.get("last_name").strip()
        email = request.POST.get("email").strip()
        phone = request.POST.get("phone").strip()
        phone2 = request.POST.get("phone2", "").strip()  # Optional field
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        role = request.POST.get("role")
        is_activated = request.POST.get("is_activated") == "true"  # Convert checkbox value

        # Field presence check
        if not all([username, first_name, last_name, email, phone, password, confirm_password, role]):
            messages.error(request, "All fields are required.")
            return redirect("register_user")

        # Email validation
        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Invalid email address.")
            return redirect("register_user")

        # Phone validation
        valid_prefixes = ["09", "07", "2519", "2517"]
        if not any(phone.startswith(prefix) for prefix in valid_prefixes) or not phone.isdigit():
            messages.error(request, "Phone 1 must start with 09, 07, 2519, or 2517 and be numeric.")
            return redirect("register_user")
        
        if phone2:  # Validate phone2 only if provided
            if not any(phone2.startswith(prefix) for prefix in valid_prefixes) or not phone2.isdigit():
                messages.error(request, "Phone 2 is invalid.")
                return redirect("register_user")

        # Password match check
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("register_user")

        # Create user
        try:
            user = CustomUser.objects.create(
                username=username,
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone=phone,
                phone2=phone2 or None,  # Set to None if phone2 is empty
                role=role,
                password=make_password(password), 
                is_active=True,
                is_activated=is_activated, 
            )
            messages.success(request, "User registered successfully.")
            return redirect("admin_dashboard")
        except IntegrityError:
            messages.error(request, "Username or email already exists.")
            return redirect("register_user")

    return render(request, 'admin_login/register/register.html')

@login_required(login_url='admin_login')
def list_users(request):
    if not request.user.is_authenticated:
        return redirect('admin_login')

    user = request.user
    if user.role not in ['admin']:
        messages.error(request, "You do not have permission to view this page.")
        return redirect('admin_dashboard')

    users = CustomUser.objects.all()  # Fetch all users
    return render(request, 'admin_login/user/list_users.html', {'users': users})


from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
from .models import Product  # Adjust import as necessary
@login_required(login_url='admin_login')
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('product_list')  # Change this to your desired redirect
    else:
        form = ProductForm()
    return render(request, 'admin_login/product/add_product.html', {'form': form})

from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.contrib import messages
from .models import Product

@login_required(login_url='admin_login')
def products(request):
    products = Product.objects.all()

    # Filtering
    category_filter = request.GET.get('category')
    if category_filter:
        products = products.filter(category=category_filter)

    condition_filter = request.GET.get('condition')
    if condition_filter:
        products = products.filter(condition=condition_filter)

    featured_filter = request.GET.get('featured')
    if featured_filter == 'true':
        products = products.filter(featured=True)
    elif featured_filter == 'false':
        products = products.filter(featured=False)

    # Sorting
    sort = request.GET.get('sort', 'date')  # Default to sorting by date
    if sort == 'brand':
        products = products.order_by('brand')
    elif sort == 'date':
        products = products.order_by('created_at')
    else:
        products = products.order_by('created_at')  # Fallback to date

    # Pagination
    paginator = Paginator(products, 20)  # 10 products per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'admin_login/product/product_list.html', {'page_obj': page_obj, 'request': request})





from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .forms import ProductUpdateForm  # Adjust the import as necessary


# views.py
from django.shortcuts import render, get_object_or_404
from .models import Product


@login_required(login_url='admin_login')
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        # Update common fields
        product.brand = request.POST.get('brand', product.brand)
        product.condition = request.POST.get('condition', product.condition)
        product.featured = 'featured' in request.POST  
        product.description = request.POST.get('description', product.description)

        # Handle image upload
        if request.FILES.get('image'):
            product.image = request.FILES['image']

        # Update category-specific fields
        if product.category == 'printers':
            product.printer_model = request.POST.get('printer_model', product.printer_model)
            product.printer_function = request.POST.get('printer_function', product.printer_function)

        elif product.category == 'laptops':
            product.laptop_processor = request.POST.get('laptop_processor', product.laptop_processor)
            product.laptop_storage = request.POST.get('laptop_storage', product.laptop_storage)
            product.laptop_ram = request.POST.get('laptop_ram', product.laptop_ram)
            product.screen_size = request.POST.get('screen_size', product.screen_size)

        elif product.category == 'desktops':
            product.desktop_model = request.POST.get('desktop_model', product.desktop_model)
            product.desktop_processor = request.POST.get('desktop_processor', product.desktop_processor)
            product.desktop_storage = request.POST.get('desktop_storage', product.desktop_storage)
            product.desktop_ram = request.POST.get('desktop_ram', product.desktop_ram)
            product.monitor = request.POST.get('monitor', product.monitor)

        elif product.category == 'projectors':
            product.projector_model = request.POST.get('projector_model', product.projector_model)

        elif product.category == 'scanners':
            product.scanner_model = request.POST.get('scanner_model', product.scanner_model)
            product.scanner_function = request.POST.get('scanner_function', product.scanner_function)

        elif product.category == 'accessories':
            product.accessary_model = request.POST.get('accessary_model', product.accessary_model)
            product.accessory_function = request.POST.get('accessory_function', product.accessory_function)

        # Save all changes
        product.save()
        return redirect('products')

    # GET request: render template with product data
    return render(request, 'admin_login/product/product_detail.html', {'product': product, 'active_page': 'products'})



   
def edit_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        phone2 = request.POST.get('phone2', '').strip()
        role = request.POST.get('role', '').strip()
        is_activated = request.POST.get('is_activated') == 'on'

        errors = []

        # Required field checks
        if not username:
            errors.append("Username is required.")
        if not email:
            errors.append("Email is required.")
        else:
            try:
                validate_email(email)
            except ValidationError:
                errors.append("Invalid email format.")

        phone_prefixes = ('09', '07', '2519', '2517')

        def valid_phone(p):
            return p.startswith(phone_prefixes) and p.isdigit()

        if not phone:
            errors.append("Phone 1 is required.")
        elif not valid_phone(phone):
            errors.append("Phone 1 must start with 09, 07, 2519, or 2517 and contain only digits.")

        if phone2:
            if not valid_phone(phone2):
                errors.append("Phone 2 must start with 09, 07, 2519, or 2517 and contain only digits.")

        if phone and phone2 and phone == phone2:
            errors.append("Phone 1 and Phone 2 cannot be the same.")

        if role not in dict(CustomUser.ROLE_CHOICES):
            errors.append("Invalid role selected.")

        # Check uniqueness for username and email excluding current user
        if CustomUser.objects.exclude(id=user.id).filter(username=username).exists():
            errors.append("Username already exists.")
        if CustomUser.objects.exclude(id=user.id).filter(email=email).exists():
            errors.append("Email already registered.")

        if errors:
            for err in errors:
                messages.error(request, err)
            # Pass current form data back to template
            # We can override the user object fields temporarily for rendering
            user.username = username
            user.email = email
            user.phone = phone if phone else None
            user.phone2 = phone2 if phone2 else None
            user.role = role
            user.is_activated = is_activated
            return render(request, 'admin_login/user/edit_user.html', {'user': user})

        # All good, save updates
        user.username = username
        user.email = email
        user.phone = int(phone) if phone else None
        user.phone2 = int(phone2) if phone2 else None
        user.role = role
        user.is_activated = is_activated
        user.save()

        messages.success(request, "User updated successfully!")
        return redirect('list_users')

    return render(request, 'admin_login/user/edit_user.html', {'user': user})


def product_list(request):
    products = Product.objects.all()
    
    categories = "laptops,desktops,printers,scanners,projectors,accessories".split(',')
    
    context = {
        'products': products,
        'categories': categories,
        'active_page': 'products'
    }
    return render(request, 'user/product_list.html', context)

def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    messages.success(request, "Product deleted successfully.")
    return redirect('products') 

def product_detail_user(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'user/product_detail_user.html', {'product': product, 'active_page': 'products'})


def maintenance(request):
    return render(request, 'user/maintenance.html', {'active_page': 'maintenance'})

def contact(request):
    return render(request, 'user/contact.html', {'active_page': 'contact'})