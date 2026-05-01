from django import forms
from django.utils.translation import gettext_lazy as _
from .models import (
    Exhibit, 
    Category, 
    Tag, 
    HeritageArea, 
    Inheritor, 
    ExhibitImage, 
    ProcessStep
)


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description', 'parent', 'icon', 'sort_order', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'parent': forms.Select(attrs={'class': 'form-control'}),
            'icon': forms.FileInput(attrs={'class': 'form-control-file'}),
            'sort_order': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'name': _('Category Name'),
            'description': _('Description'),
            'parent': _('Parent Category'),
            'icon': _('Icon'),
            'sort_order': _('Sort Order'),
            'is_active': _('Is Active'),
        }


class TagForm(forms.ModelForm):
    class Meta:
        model = Tag
        fields = ['name', 'color']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
        }
        labels = {
            'name': _('Tag Name'),
            'color': _('Tag Color'),
        }


class HeritageAreaForm(forms.ModelForm):
    class Meta:
        model = HeritageArea
        fields = ['name', 'province', 'city', 'description', 'latitude', 'longitude']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'province': forms.TextInput(attrs={'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001'}),
        }
        labels = {
            'name': _('Area Name'),
            'province': _('Province'),
            'city': _('City'),
            'description': _('Description'),
            'latitude': _('Latitude'),
            'longitude': _('Longitude'),
        }


class InheritorForm(forms.ModelForm):
    class Meta:
        model = Inheritor
        fields = [
            'name', 'gender', 'birth_date', 'avatar', 'title', 
            'biography', 'achievements', 'contact_info', 'area', 'is_active'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'birth_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'avatar': forms.FileInput(attrs={'class': 'form-control-file'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'biography': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'achievements': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'contact_info': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'area': forms.Select(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'name': _('Name'),
            'gender': _('Gender'),
            'birth_date': _('Birth Date'),
            'avatar': _('Avatar'),
            'title': _('Title'),
            'biography': _('Biography'),
            'achievements': _('Achievements'),
            'contact_info': _('Contact Info'),
            'area': _('Heritage Area'),
            'is_active': _('Is Active'),
        }


class ExhibitForm(forms.ModelForm):
    class Meta:
        model = Exhibit
        fields = [
            'title', 'description', 'content', 'cover_image', 'category', 
            'tags', 'inheritors', 'area', 'materials', 'techniques', 
            'dimensions', 'year_created', 'historical_context', 
            'cultural_significance', 'status', 'featured', 'is_360_view', 'sort_order'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 10}),
            'cover_image': forms.FileInput(attrs={'class': 'form-control-file'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'tags': forms.SelectMultiple(attrs={'class': 'form-control'}),
            'inheritors': forms.SelectMultiple(attrs={'class': 'form-control'}),
            'area': forms.Select(attrs={'class': 'form-control'}),
            'materials': forms.TextInput(attrs={'class': 'form-control'}),
            'techniques': forms.TextInput(attrs={'class': 'form-control'}),
            'dimensions': forms.TextInput(attrs={'class': 'form-control'}),
            'year_created': forms.NumberInput(attrs={'class': 'form-control'}),
            'historical_context': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'cultural_significance': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_360_view': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'sort_order': forms.NumberInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'title': _('Title'),
            'description': _('Short Description'),
            'content': _('Detailed Content'),
            'cover_image': _('Cover Image'),
            'category': _('Category'),
            'tags': _('Tags'),
            'inheritors': _('Inheritors'),
            'area': _('Heritage Area'),
            'materials': _('Materials'),
            'techniques': _('Techniques'),
            'dimensions': _('Dimensions'),
            'year_created': _('Year Created'),
            'historical_context': _('Historical Context'),
            'cultural_significance': _('Cultural Significance'),
            'status': _('Status'),
            'featured': _('Featured'),
            'is_360_view': _('360° View'),
            'sort_order': _('Sort Order'),
        }


class ExhibitImageForm(forms.ModelForm):
    class Meta:
        model = ExhibitImage
        fields = ['image', 'caption', 'is_cover', 'is_360', 'sort_order']
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control-file'}),
            'caption': forms.TextInput(attrs={'class': 'form-control'}),
            'is_cover': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_360': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'sort_order': forms.NumberInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'image': _('Image'),
            'caption': _('Caption'),
            'is_cover': _('Is Cover'),
            'is_360': _('360° Image'),
            'sort_order': _('Sort Order'),
        }


class ProcessStepForm(forms.ModelForm):
    class Meta:
        model = ProcessStep
        fields = ['title', 'description', 'image', 'video_url', 'step_number']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'image': forms.FileInput(attrs={'class': 'form-control-file'}),
            'video_url': forms.URLInput(attrs={'class': 'form-control'}),
            'step_number': forms.NumberInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'title': _('Step Title'),
            'description': _('Description'),
            'image': _('Image'),
            'video_url': _('Video URL'),
            'step_number': _('Step Number'),
        }
