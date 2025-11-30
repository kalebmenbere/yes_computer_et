from django import forms
from .models import Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        exclude = ['created_at']

class ProductUpdateForm(forms.ModelForm):
    class Meta:
        model = Product
        exclude = ['created_at', 'category']  

class LaptopUpdateForm(ProductUpdateForm):
    class Meta(ProductUpdateForm.Meta):
        fields = ProductUpdateForm.Meta.exclude + [
            'brand', 'condition', 'featured', 'image', 'description', 'laptop_processor', 'laptop_storage', 'laptop_ram', 'screen_size'
        ]

class DesktopUpdateForm(ProductUpdateForm):
    class Meta(ProductUpdateForm.Meta):
        fields = ProductUpdateForm.Meta.exclude + [
            'brand', 'condition', 'featured', 'image', 'description', 'desktop_model', 'desktop_processor', 'desktop_storage', 'desktop_ram', 'monitor'
        ]

class ProjectorUpdateForm(ProductUpdateForm):
    class Meta(ProductUpdateForm.Meta):
        fields = ProductUpdateForm.Meta.exclude + ['brand', 'condition', 'featured', 'image', 'description', 'projector_model']

class PrinterUpdateForm(ProductUpdateForm):
    class Meta(ProductUpdateForm.Meta):
        fields = ProductUpdateForm.Meta.exclude + ['brand', 'condition', 'featured', 'image', 'description', 'printer_model', 'printer_function']

class ScannerUpdateForm(ProductUpdateForm):
    class Meta(ProductUpdateForm.Meta):
        fields = ProductUpdateForm.Meta.exclude + ['brand', 'condition', 'featured', 'image', 'description', 'scanner_model', 'scanner_function']

class AccessoryUpdateForm(ProductUpdateForm):
    class Meta(ProductUpdateForm.Meta):
        fields = ProductUpdateForm.Meta.exclude + ['brand', 'condition', 'featured', 'image', 'description', 'accessary_model', 'accessory_function']
