"""Catálogo temporário para demonstrações na Vercel."""
from threading import Lock

from django.core.management import call_command
from django.core.files.storage import default_storage
from django.http import FileResponse, Http404
from django.views.decorators.http import require_safe


def preparar_demo(get_response):
    lock = Lock()
    pronto = False

    def middleware(request):
        nonlocal pronto
        request.get_host()
        if not pronto:
            with lock:
                if not pronto:
                    call_command("migrate", interactive=False, verbosity=0)
                    call_command("importar_catalogo", verbosity=0)
                    pronto = True
        request.demo_temporaria = True
        return get_response(request)

    return middleware


@require_safe
def capa(request, nome):
    try:
        arquivo = default_storage.open("capas/" + nome, "rb")
    except FileNotFoundError:
        raise Http404 from None
    return FileResponse(arquivo)
