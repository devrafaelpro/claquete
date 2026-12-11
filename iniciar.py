"""Inicia o Claquete apenas neste computador, com o servidor local do Django."""
import os
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
from django.core.management import call_command
from django.core.servers.basehttp import WSGIServer


def preparar():
    django.setup()
    from filmes.models import Filme

    call_command("check")
    call_command("migrate", interactive=False, verbosity=0)
    # A importação inicial não altera os cadastros nas próximas aberturas.
    marcador = Path(".catalogo-instalado")
    if not marcador.exists() or not Filme.objects.exists():
        call_command("importar_catalogo")
        marcador.touch()


def executar():
    import webbrowser
    from django.contrib.staticfiles.management.commands.runserver import Command as StaticCommand

    class Servidor(WSGIServer):
        def serve_forever(self, *args, **kwargs):
            endereco = f"http://127.0.0.1:{self.server_port}/"
            print("Abra", endereco, "e mantenha esta janela aberta. Ctrl+C encerra o servidor.")
            webbrowser.open_new_tab(endereco)
            super().serve_forever(*args, **kwargs)

    class Local(StaticCommand):
        server_cls = Servidor

    call_command(Local(), "127.0.0.1:8766", use_reloader=False)


if __name__ == "__main__":
    preparar()
    if "--preparar" not in sys.argv:
        executar()
