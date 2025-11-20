from django import forms
from .models import Conta

class ContaForm(forms.ModelForm):
    class Meta:
        model = Conta
        # ADICIONADO O CAMPO 'categoria'
        fields = ['tipo', 'descricao', 'valor', 'data_vencimento', 'status', 'categoria']
        widgets = {
            'data_vencimento': forms.DateInput(attrs={'type': 'date'}),
        }