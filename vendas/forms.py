# vendas/forms.py
from django import forms
from django.forms import inlineformset_factory
from .models import Venda, ItemVenda, Produto

class VendaForm(forms.ModelForm):
    """Formulário principal para a Venda (apenas cliente e vendedor)."""
    class Meta:
        model = Venda
        fields = ['cliente', 'vendedor'] # Adicionamos o vendedor

# Criamos um "Inline Formset"
# Isso permite editar múltiplos 'ItemVenda' dentro de uma 'Venda'
ItemVendaFormSet = inlineformset_factory(
    Venda,                  # Modelo Pai (Venda)
    ItemVenda,              # Modelo Filho (ItemVenda)
    fields=('produto', 'quantidade'), # Campos que queremos no formulário
    extra=1,                # Começa com 1 linha de formulário vazia
    can_delete=True         # Permite deletar itens
)