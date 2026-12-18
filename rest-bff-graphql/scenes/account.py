"""Scènes 2D (kit plan) du bit « REST, BFF, GraphQL : une page, combien de requêtes ? ».

Exemple propre au bit : la page « Mon compte » d'une boutique en ligne, où Bob voit son nom et ses commandes.

La page = un plateau pervenche `v`, à gauche, le même dans toutes les étapes ; ses lignes prennent la couleur du
service qui a donné la donnée : utilisateurs `g`, commandes `y`. Serveur intermédiaire (BFF, GraphQL) = bleu `b`.
Rose `r` = des champs reçus pour rien. Kit plan : x vers la droite, y vers le bas, unités de 28 px.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import L, scene, send, wait, write, hud


def ent(id, at, size, tone, title, kind="node", **kw):
    d = {"id": id, "kind": kind, "at": list(at), "size": list(size) + [1], "tone": tone, "title": title}
    d.update({k: v for k, v in kw.items() if v is not None})
    return d


def page(p, x):
    return [
        ent(f"{p}-page", (x, 0), (9.6, 12.5), "v", "page « Mon compte »", kind="layer",
            detail="La page que Bob a ouverte dans son **navigateur**."),
        ent(f"{p}-nom", (0, -2.6), (7.6, 2.2), "n", "Bonjour …", **{"in": f"{p}-page"}),
        ent(f"{p}-c1", (0, 0.9), (7.6, 2.2), "n", "commande …", **{"in": f"{p}-page"}),
        ent(f"{p}-c2", (0, 4.0), (7.6, 2.2), "n", "commande …", **{"in": f"{p}-page"}),
    ]


def services(p, x):
    return [
        ent(f"{p}-usr", (x, -3.8), (8, 2.8), "g", "service utilisateurs", detail="Il connaît le nom, l'e-mail et l'adresse des utilisateurs de la boutique."),
        ent(f"{p}-ord", (x, 3.8), (8, 2.8), "y", "service commandes", detail="Il connaît les commandes : produit, prix, statut."),
    ]


NOM = lambda p: {"id": f"{p}-nom", "tone": "g", "title": "Bonjour Bob"}
CMD = lambda p: [{"id": f"{p}-c1", "tone": "y", "title": "Clavier · 100 €"}, {"id": f"{p}-c2", "tone": "y", "title": "Souris · 25 €"}]
ids = lambda es: [e["id"] for e in es]

# ---------- 1. la page
a = page("a", -6) + services("a", 7)
for e_ in a:
    if e_["id"] == "a-nom": e_["title"] = "Bonjour Bob"
    if e_["id"] == "a-c1": e_["title"] = "Clavier · 100 €"
    if e_["id"] == "a-c2": e_["title"] = "Souris · 25 €"
step_a = {
    "id": "page", "label": "La page", "title": "La page « Mon compte » de Bob",
    "body": ["Bob voit son nom et ses deux commandes."],
    "show": ids(a)[:4] + [{"id": "a-usr", "dim": True}, {"id": "a-ord", "dim": True}], "links": [],
    "script": [
        wait(1500),
        scene(say="**Son nom** vient du service utilisateurs.", link=[L("a-usr", "a-page")], set=[{"id": "a-usr", "dim": None}, {"id": "a-nom", "tone": "g"}]),
        send(["a-usr", "a-page"], label="nom"),
        wait(900),
        scene(say="**Ses commandes** viennent du service commandes.", link=[L("a-ord", "a-page")],
              set=[{"id": "a-ord", "dim": None}, {"id": "a-c1", "tone": "y"}, {"id": "a-c2", "tone": "y"}]),
        send(["a-ord", "a-page"], label="commandes"),
        wait(900),
        scene(say="Une page, **deux services** : comment la page obtient-elle ses données ?", set=[{"id": "a-page", "label": "2 sources"}]),
        wait(3000),
    ],
}

# ---------- 2. REST
b = page("b", -9) + services("b", 10)
step_b = {
    "id": "rest", "label": "REST", "title": "En REST : une requête par ressource",
    "body": ["Le navigateur appelle lui-même le service utilisateurs et le service commandes."],
    "show": ids(b), "links": [L("b-page", "b-usr"), L("b-page", "b-ord")],
    "hud": [{"label": "requêtes", "value": 0}],
    "script": [
        wait(800),
        scene(say="Première requête : **Bob**, au service utilisateurs.", hud=[hud("requêtes", 1)]),
        send(["b-page", "b-usr"], label="GET /users/123"),
        send(["b-usr", "b-page"], label="Bob"),
        scene(set=[NOM("b")]),
        wait(700),
        scene(say="Deuxième requête : **ses commandes**, au service commandes.", hud=[hud("requêtes", 2)]),
        send(["b-page", "b-ord"], label="GET /users/123/orders"),
        send(["b-ord", "b-page"], label="2 commandes"),
        scene(set=CMD("b")),
        wait(700),
        scene(say="Les réponses contiennent aussi des champs que la page **n'affiche pas**.",
              set=[{"id": "b-usr", "label": "+ e-mail, adresse"}, {"id": "b-ord", "label": "+ statut"}],
              hud=[hud("reçu pour rien", "e-mail, adresse, statut", "r")]),
        wait(3000),
    ],
}

# ---------- 3. BFF
c = page("c", -10.8) + [ent("c-bff", (1, 0), (7, 4.2), "b", "BFF du site", detail="Un **BFF** : un serveur écrit pour le site de la boutique.")] + services("c", 12)
step_c = {
    "id": "bff", "label": "BFF", "title": "Avec un BFF : une seule requête",
    "body": ["Un serveur écrit pour le site se place entre la page et les services."],
    "show": ids(c), "links": [L("c-page", "c-bff"), L("c-bff", "c-usr"), L("c-bff", "c-ord")],
    "hud": [{"label": "requêtes", "value": 0}],
    "script": [
        wait(800),
        scene(say="La page fait **une seule requête**, au BFF.", hud=[hud("requêtes", 1)]),
        send(["c-page", "c-bff"], label="GET /account/123"),
        scene(say="C'est le **BFF** qui appelle le service utilisateurs et le service commandes.", set=[{"id": "c-bff", "label": "2 appels"}]),
        send(["c-bff", "c-usr"], label="Bob ?", reply="Bob"),
        send(["c-bff", "c-ord"], label="commandes ?", reply="2 commandes"),
        scene(say="Il garde les champs que la page affiche et **assemble** une réponse.", set=[{"id": "c-bff", "label": "assemble"}]),
        send(["c-bff", "c-page"], label="une réponse"),
        scene(say="La page a tout ce qu'elle affiche, en **une réponse**.", set=[NOM("c")] + CMD("c")),
        wait(3000),
    ],
}

# ---------- 4. GraphQL
d = page("d", -10.8) + [ent("d-gql", (1, 0), (7, 4.2), "b", "serveur GraphQL", detail="Un **serveur GraphQL** : une seule adresse, en général `/graphql`.")] + services("d", 12)
step_d = {
    "id": "graphql", "label": "GraphQL", "title": "En GraphQL : la page écrit les champs qu'elle veut",
    "body": ["La page envoie une liste de champs au serveur GraphQL."],
    "show": ids(d), "links": [L("d-page", "d-gql"), L("d-gql", "d-usr"), L("d-gql", "d-ord")],
    "hud": [{"label": "requêtes", "value": 0}],
    "script": [
        wait(800),
        scene(say="La page écrit **les champs qu'elle veut** : le nom, le produit, le prix.",
              set=[{"id": "d-nom", "title": "name ?"}, {"id": "d-c1", "title": "product, price ?"}, {"id": "d-c2", "title": "product, price ?"}]),
        wait(900),
        scene(say="Elle les envoie en **une seule requête**.", hud=[hud("requêtes", 1)]),
        send(["d-page", "d-gql"], label="POST /graphql"),
        scene(say="Le serveur GraphQL interroge le service utilisateurs et le service commandes.", set=[{"id": "d-gql", "label": "2 appels"}]),
        send(["d-gql", "d-usr"], label="Bob ?", reply="Bob"),
        send(["d-gql", "d-ord"], label="commandes ?", reply="2 commandes"),
        send(["d-gql", "d-page"], label="name, product, price"),
        scene(say="La page reçoit **ces champs**, et rien d'autre.", set=[NOM("d")] + CMD("d")),
        wait(3000),
    ],
}

# ---------- 5. schéma et resolvers
e = [
    ent("e-page", (-13.6, 0), (6.6, 2.8), "v", "page", detail="La page « Mon compte » envoie sa requête GraphQL."),
    {"id": "e-zone", "kind": "zone", "at": [0, 0], "size": [16.4, 13], "tone": "b", "label": "serveur GraphQL"},
    ent("e-sch", (-4.4, 0), (6.4, 3.4), "b", "schéma", sub="ce qu'on peut demander", detail="Le **schéma** : les champs et leurs types."),
    ent("e-ru", (4, -3.8), (6.8, 2.8), "b", "resolver user", detail="Un **resolver** : une fonction qui va chercher une donnée."),
    ent("e-ro", (4, 3.8), (6.8, 2.8), "b", "resolver orders"),
] + services("e", 14.6)
step_e = {
    "id": "resolvers", "label": "Schéma, resolvers", "title": "Derrière la requête : un schéma et des resolvers",
    "body": ["Dans le serveur GraphQL : un schéma, et des fonctions qui vont chercher les données."],
    "show": ids(e),
    "links": [L("e-page", "e-sch"), L("e-sch", "e-ru"), L("e-ru", "e-ro"), L("e-ru", "e-usr"), L("e-ro", "e-ord")],
    "hud": [{"label": "services appelés", "value": 0}],
    "script": [
        wait(800),
        scene(say="Le serveur vérifie d'abord dans le **schéma** que les champs demandés existent.", set=[{"id": "e-page", "label": "name, orders"}]),
        send(["e-page", "e-sch"], label="requête"),
        scene(say="Le **resolver** `user` va chercher Bob…", set=[{"id": "e-ru", "label": "/users/123"}], hud=[hud("services appelés", 1)]),
        send(["e-sch", "e-ru", "e-usr"], label="user"),
        scene(say="…et le **resolver** `orders` reçoit Bob, puis va chercher ses commandes.", set=[{"id": "e-ro", "label": "/users/123/orders"}], hud=[hud("services appelés", 2)]),
        send(["e-ru", "e-ro", "e-ord"], label="Bob, puis orders"),
        wait(1300),
        scene(say="Une page qui ne demande que le nom n'appelle **pas** le service commandes.",
              set=[{"id": "e-page", "label": "name"}, {"id": "e-ro", "dim": True}, {"id": "e-ord", "dim": True}],
              hud=[hud("services appelés", 1)]),
        send(["e-page", "e-sch", "e-ru", "e-usr"], label="name"),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "rest-bff-graphql", "title": "REST, BFF, GraphQL", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "v", "label": "page de Bob"}, {"tone": "g", "label": "utilisateurs"}, {"tone": "y", "label": "commandes"},
               {"tone": "b", "label": "BFF, GraphQL"}],
    "entities": a + b + c + d + e, "steps": [step_a, step_b, step_c, step_d, step_e],
}
# une phrase suivie aussitôt d'un envoi s'efface en pas à pas : une courte attente la garde affichée
for s_ in lesson["steps"]:
    s_["script"] = [x for i, a_ in enumerate(s_["script"]) for x in
                    ([a_, wait(500)] if a_.get("say") and s_["script"][i + 1]["do"] != "wait" else [a_])]
write(lesson, *outputs(HERE, "account.scene.json", "account"))
