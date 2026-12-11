import json
from pathlib import Path

from django.db.models import Avg, Count, Prefetch
from .models import Comentario
from django.shortcuts import render, get_object_or_404
from django.views.decorators.cache import never_cache
from .models import Filme

PASTA = Path(__file__).parent / "catalogo"


def ler_catalogo():
    return json.loads((PASTA / "titulos.json").read_text(encoding="utf-8"))


@never_cache
def inicio(request):
    # A ordem das listas do Drive define a ordem da vitrine.
    dados = {(x["titulo"].casefold(), x["ano"]): x for x in ler_catalogo()}
    ordem = list(dados)
    filmes = list(Filme.objects.order_by("-id"))
    for filme in filmes:
        chave = (filme.titulo.casefold(), filme.ano)
        item = dados.get(chave, {})
        filme.tipo = item.get("tipo", "Filme")
        filme.imdb = item.get("imdb", "")
        filme.posicao = ordem.index(chave) if item else len(ordem)
    filmes.sort(key=lambda f: f.posicao)
    return render(request, "filmes/inicio.html", {"filmes": filmes})


@never_cache
def obra(request, filme_id):
    filme = get_object_or_404(Filme, pk=filme_id)
    item = next((x for x in ler_catalogo()
                 if x["titulo"].casefold() == filme.titulo.casefold() and x["ano"] == filme.ano), {})
    resumo = filme.avaliacoes.aggregate(media=Avg("nota"), total=Count("id"))
    minha_nota = None
    if request.user.is_authenticated:
        minha_nota = filme.avaliacoes.filter(usuario=request.user).values_list("nota", flat=True).first()
    respostas = Comentario.objects.select_related("usuario").order_by("id")
    conversas = filme.comentarios.filter(resposta_a=None).select_related("usuario").prefetch_related(
        Prefetch("respostas", queryset=respostas)
    ).order_by("-id")
    return render(request, "filmes/obra.html", {
        "filme": filme, "item": item, "resumo": resumo, "minha_nota": minha_nota,
        "conversas": conversas, "quantidade": filme.comentarios.count(),
    })
