from django.contrib import admin
from django.contrib.auth.views import LogoutView
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from filmes.views import cadastrar_usuario, entrar_usuario, minha_conta
from filmes.inicio import inicio, obra

urlpatterns = [
    path("", inicio, name="inicio"),
    path("filme/<int:filme_id>/", obra, name="obra"),
    path("admin/", admin.site.urls),
    path("movies/", include("filmes.urls")),
    path("auth/register/", cadastrar_usuario, name="cadastrar_usuario"),
    path("auth/login/", entrar_usuario, name="entrar_usuario"),
    path("auth/logout/", LogoutView.as_view(next_page="/"), name="sair"),
    path("users/me/", minha_conta, name="minha_conta"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.VERCEL:
    from django.urls import re_path
    from .vercel import capa

    urlpatterns.append(re_path(
        r"^media/capas/(?P<nome>(?:claquete/)?[\w-]+\.(?:jpe?g|webp|png))$",
        capa,
    ))
