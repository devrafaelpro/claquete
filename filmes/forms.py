from django import forms
from .models import Filme

class CadastroForm(forms.Form):
    nome = forms.CharField(max_length=150)
    email = forms.EmailField(max_length=150)
    senha = forms.CharField(strip=False, max_length=256)
    genero_preferido = forms.CharField(max_length=100, required=False)

class FilmeForm(forms.ModelForm):
    class Meta:
        # O Django usa os campos do modelo para validar os dados recebidos.
        model = Filme
        fields = ["titulo", "ano", "genero", "sinopse", "capa"]
    sinopse = forms.CharField(max_length=5000)
    ano = forms.IntegerField(min_value=1888, max_value=2100)

    def clean_capa(self):
        from uuid import uuid4
        capa = self.cleaned_data.get("capa")
        if not capa:
            return None
        extensoes = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}
        formato = capa.image.format
        if formato not in extensoes or capa.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Use JPG, PNG ou WebP de até 5 MB.")
        if capa.image.width * capa.image.height > 20000000:
            raise forms.ValidationError("Imagem muito grande. Use até 20 megapixels.")
        capa.name = f"{uuid4().hex}.{extensoes[formato]}"
        return capa
