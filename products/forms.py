from django import forms
from .models import Review

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        labels = {
            'rating': 'Chấm điểm',
            'comment': 'Nhận xét của bạn',
        }
        widgets = {
            'rating': forms.Select(choices=[(i, f"{i} Sao") for i in range(5, 0, -1)], attrs={'class': 'form-select'}),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Sản phẩm này thế nào? Hãy chia sẻ cảm nhận của bạn nhé...'}),
        }