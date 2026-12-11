from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from filmes.inicio import PASTA, ler_catalogo
from filmes.models import Filme


class Command(BaseCommand):
    help = "Importa capas e sinopses, mantendo os IDs, comentários e notas."

    @transaction.atomic
    def handle(self, *args, **options):
        novos = 0
        for item in ler_catalogo():
            # Reutiliza a obra se o título e o ano já estiverem no banco.
            filme = Filme.objects.filter(
                titulo__iexact=item["titulo"], ano=item["ano"]
            ).first()
            if filme is None:
                filme = Filme(titulo=item["titulo"], ano=item["ano"])
                novos += 1
            filme.genero = item["genero"]
            filme.sinopse = item["sinopse"]
            arquivo = item["capa"]
            nome = "capas/claquete/" + arquivo
            storage = filme.capa.storage
            if not storage.exists(nome):
                nome = storage.save(nome, ContentFile((PASTA / arquivo).read_bytes()))
            filme.capa = nome
            filme.full_clean()
            filme.save()
        self.stdout.write(self.style.SUCCESS(f"Catálogo importado. Novos títulos: {novos}"))
