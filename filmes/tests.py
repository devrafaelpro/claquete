from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase

from .models import Filme, Comentario


class ComunidadeTests(TestCase):
    def setUp(self):
        cache.clear()
        self.f = Filme.objects.create(titulo="Ponto de encontro", ano=2020, genero="Drama", sinopse="Teste")
        self.base = f"/movies/{self.f.pk}/"
        self.forum = self.base + "comments/"
        self.a = Client(enforce_csrf_checks=True)
        self.b = Client(enforce_csrf_checks=True)

    def post(self, cliente, url, dados):
        if "csrftoken" not in cliente.cookies:
            cliente.get("/")
        return cliente.post(url, dados, content_type="application/json",
                            HTTP_X_CSRFTOKEN=cliente.cookies["csrftoken"].value)

    def entrar(self, cliente, nome):
        dados = {"nome": nome, "email": nome + "@example.org",
                 "senha": "Teste-Ficticio!892", "genero_preferido": "Comédia"}
        self.assertEqual(self.post(cliente, "/auth/register/", dados).status_code, 201)
        self.assertEqual(self.post(cliente, "/auth/login/", dados).status_code, 200)
        return get_user_model().objects.get(first_name=nome)

    def test_conversa(self):
        ana = self.entrar(self.a, "Ana")
        bia = self.entrar(self.b, "Bia")
        msg = self.post(self.a, self.forum, {"texto": "Gostou do final?", "usuario": bia.pk}).json()
        self.assertEqual(msg["autor"], "Ana")
        resp = self.post(self.b, self.forum, {"texto": "Sim! <script>alert(1)</script>",
                                               "resposta_a": msg["id"]})
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.json()["autor"], "Bia")
        self.assertEqual(Comentario.objects.get(pk=msg["id"]).usuario, ana)
        pagina = self.client.get(f"/filme/{self.f.pk}/")
        for trecho in ["Ana", "Bia", "Gostou do final?", "Sim! &lt;script&gt;"]:
            self.assertContains(pagina, trecho)
        self.assertNotContains(pagina, "example.org")
        self.assertNotContains(pagina, "<script>alert")
        outro = Filme.objects.create(titulo="Outro", ano=2021, genero="Drama", sinopse="Outro")
        invalida = self.post(self.b, f"/movies/{outro.pk}/comments/",
                             {"texto":"Teste","resposta_a":msg["id"]})
        self.assertEqual(invalida.status_code, 400)
        self.assertEqual(outro.comentarios.count(), 0)
        self.assertEqual(self.post(self.a, self.forum, {"texto":" "}).status_code, 400)
        self.assertEqual(self.post(self.a, self.forum, {"texto":"a" * 2001}).status_code, 400)

    def test_nota_unica(self):
        self.entrar(self.a, "Ana")
        self.entrar(self.b, "Bia")
        url = self.base + "ratings/"
        for cliente, nota in [(self.a, 1), (self.b, 5), (self.a, 3)]:
            self.post(cliente, url, {"nota": nota})
        self.assertEqual(self.a.get(url).json(), {"media":4, "total":2, "minha_nota":3})
        self.assertEqual(self.b.get(url).json()["minha_nota"], 5)
        self.assertIsNone(self.client.get(url).json()["minha_nota"])
        self.assertEqual(self.post(self.a, url, {"nota":6}).status_code, 400)

    def test_permissoes(self):
        for url in [self.forum, self.base+"ratings/", "/movies/"]:
            self.assertEqual(self.post(self.a, url, {}).status_code, 401)
        self.assertEqual(self.a.get("/users/me/").status_code, 401)
        self.entrar(self.a, "Ana")
        self.assertEqual(self.a.post(self.forum, {"texto":"teste"}).status_code, 403)
        self.assertEqual(self.a.get("/users/me/").json()["genero_preferido"], "Comédia")
        self.assertContains(self.a.get("/"), "Minha conta")
        self.post(self.a, "/auth/logout/", {})
        self.assertEqual(self.a.get("/users/me/").status_code, 401)

    def test_senhas(self):
        dados = {"nome":"Ana", "email":"ana@example.org", "senha":"123"}
        self.assertEqual(self.post(self.a, "/auth/register/", dados).status_code, 400)
        usuario = self.entrar(self.a, "Ana")
        self.assertNotEqual(usuario.password, "Teste-Ficticio!892")
        self.assertTrue(usuario.check_password("Teste-Ficticio!892"))
        cache.clear()
        for _ in range(10):
            self.assertEqual(self.post(self.b,"/auth/login/",{}).status_code, 400)
        self.assertEqual(self.post(self.b,"/auth/login/",{}).status_code, 429)

    def test_cadastro_filme(self):
        self.entrar(self.a, "Ana")
        dados = {"titulo":"Lua", "genero":"Aventura", "sinopse":"Viagem", "ano":2026}
        r = self.post(self.a, "/movies/", dados)
        self.assertEqual(r.status_code, 201)
        self.assertContains(self.a.get("/filme/%s/" % r.json()["id"]), "Viagem")
        self.assertEqual(len(self.a.get("/movies/?q=Lua").json()), 1)
        dados["capa"] = SimpleUploadedFile("capa.jpg", b"<html>invalida</html>", "image/jpeg")
        r = self.a.post("/movies/", dados, HTTP_X_CSRFTOKEN=self.a.cookies["csrftoken"].value)
        self.assertEqual(r.status_code, 400)
