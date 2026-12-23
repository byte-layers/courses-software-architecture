"""Scènes 2D (kit plan) du bit « REST, BFF, GraphQL : une page, combien de requêtes ? ».

Exemple propre au bit : la page « Mon compte » d'une boutique en ligne, où Bob voit son nom et ses commandes.

La page = un plateau pervenche `v`, à gauche, le même dans toutes les étapes ; ses lignes prennent la couleur du
service qui a donné la donnée : utilisateurs `g`, commandes `y`. Serveur intermédiaire (BFF, GraphQL) = bleu `b`.
Rose `r` = ce qui a été modifié, en version 2 (étape « change »). Kit plan : x vers la droite, y vers le bas, unités de 28 px.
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

# ---------- 1. la page : vue fixe, sans script : une flèche par donnée, du service vers la page (les requêtes commencent en REST ; Boris, 18/12)
a = page("a", -6) + services("a", 7)
FILL = {"a-nom": {"tone": "g", "title": "Bonjour Bob"}, "a-c1": {"tone": "y", "title": "Clavier · 100 €"},
        "a-c2": {"tone": "y", "title": "Souris · 25 €"}, "a-usr": {"sub": "le nom de Bob"}, "a-ord": {"sub": "ses commandes"}}
for e_ in a: e_.update(FILL.get(e_["id"], {}))
step_a = {
    "id": "page", "label": "La page", "title": "La page « Mon compte » de Bob",
    "body": ["Une page, deux services : les flèches disent d'où vient chaque donnée."],
    "show": ids(a), "links": [L("a-usr", "a-nom"), L("a-ord", "a-c1"), L("a-ord", "a-c2")],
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
        scene(say="La page a le nom, mais **pas encore les commandes**.",
              set=[NOM("b"), {"id": "b-c1", "title": "commande ?"}, {"id": "b-c2", "title": "commande ?"}]),
        wait(1600),
        scene(say="Deuxième requête : **ses commandes**, au service commandes.", hud=[hud("requêtes", 2)]),
        send(["b-page", "b-ord"], label="GET /users/123/orders"),
        send(["b-ord", "b-page"], label="2 commandes"),
        scene(set=CMD("b")),
        wait(700),
        scene(say="Une page, **deux requêtes**. Et si elle avait besoin de cinq services ?", set=[{"id": "b-page", "label": "2 requêtes"}]),
        wait(3000),
    ],
}

# ---------- 3. BFF
c = page("c", -10.8) + [ent("c-bff", (1, 0), (7, 4.2), "b", "BFF du site", detail="Un **BFF** : un serveur écrit pour le site de la boutique.")] + services("c", 12)
step_c = {
    "id": "bff", "label": "BFF", "title": "Avec un BFF : une seule requête",
    "body": ["Un serveur écrit pour le site se place entre la page et les services."],
    "show": ids(c), "links": [L("c-page", "c-bff"), L("c-bff", "c-usr"), L("c-bff", "c-ord")],
    "hud": [{"label": "requêtes", "value": 0}, {"label": "champs récupérés", "value": 0}, {"label": "champs gardés", "value": 0}],
    "script": [
        wait(800),
        scene(say="La page fait **une seule requête**, au BFF.", hud=[hud("requêtes", 1)]),
        send(["c-page", "c-bff"], label="GET /account/123"),
        scene(say="C'est le **BFF** qui appelle le service utilisateurs et le service commandes.", set=[{"id": "c-bff", "label": "appel 1 sur 2"}]),
        send(["c-bff", "c-usr"], label="Bob ?", reply="4 champs"),
        scene(say="Le service utilisateurs envoie **4 champs**, dont l'e-mail et l'adresse.",
              set=[{"id": "c-usr", "sub": "id, name, email, address"}], hud=[hud("champs récupérés", 4)]),
        wait(1300),
        scene(say="Le BFF demande ensuite **les commandes**.", set=[{"id": "c-bff", "label": "appel 2 sur 2"}]),
        send(["c-bff", "c-ord"], label="commandes ?", reply="4 champs"),
        scene(say="Le service commandes envoie **4 champs** par commande, dont le statut.",
              set=[{"id": "c-ord", "sub": "id, product, price, status"}], hud=[hud("champs récupérés", 8)]),
        wait(1300),
        scene(say="Le BFF **trie** : il garde les 3 champs que la page affiche, et **assemble** une réponse.",
              set=[{"id": "c-bff", "sub": "name, product, price", "label": "trie, assemble"}], hud=[hud("champs gardés", 3)]),
        wait(1300),
        send(["c-bff", "c-page"], label="3 champs"),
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
    "hud": [{"label": "requêtes", "value": 0}, {"label": "champs récupérés", "value": 0}, {"label": "champs gardés", "value": 0}],
    "script": [
        wait(800),
        scene(say="La page écrit **les champs qu'elle veut** : le nom, le produit, le prix.",
              set=[{"id": "d-nom", "title": "name ?"}, {"id": "d-c1", "title": "product, price ?"}, {"id": "d-c2", "title": "product, price ?"}]),
        wait(900),
        scene(say="Elle les envoie en **une seule requête**.", hud=[hud("requêtes", 1)]),
        send(["d-page", "d-gql"], label="POST /graphql"),
        scene(say="Le serveur GraphQL interroge le service utilisateurs et le service commandes.", set=[{"id": "d-gql", "label": "appel 1 sur 2"}]),
        send(["d-gql", "d-usr"], label="Bob ?", reply="4 champs"),
        scene(say="Le service utilisateurs envoie ses **4 champs**, comme avec le BFF.",
              set=[{"id": "d-usr", "sub": "id, name, email, address"}], hud=[hud("champs récupérés", 4)]),
        wait(1300),
        scene(say="Le serveur demande ensuite **les commandes**.", set=[{"id": "d-gql", "label": "appel 2 sur 2"}]),
        send(["d-gql", "d-ord"], label="commandes ?", reply="4 champs"),
        scene(say="Le service commandes aussi : **4 champs** par commande.",
              set=[{"id": "d-ord", "sub": "id, product, price, status"}], hud=[hud("champs récupérés", 8)]),
        wait(1300),
        scene(say="Le serveur garde les 3 champs écrits **dans la requête de la page**.",
              set=[{"id": "d-gql", "sub": "name, product, price", "label": "suit la requête"}], hud=[hud("champs gardés", 3)]),
        wait(1300),
        send(["d-gql", "d-page"], label="3 champs"),
        scene(say="La page reçoit **ces champs**, et rien d'autre.", set=[NOM("d")] + CMD("d")),
        wait(3000),
    ],
}

# ---------- 5. schéma et resolvers : « exécution » appelle chaque resolver ; ni le schéma ni un resolver n'en appelle un autre
e = [
    ent("e-page", (-13.6, 0), (6.6, 2.8), "v", "page", detail="La page « Mon compte » envoie sa requête GraphQL."),
    {"id": "e-zone", "kind": "zone", "at": [0, 0], "size": [16.4, 13], "tone": "b", "label": "serveur GraphQL"},
    ent("e-sch", (-4.4, -4), (6.4, 2.6), "b", "schéma", sub="ce qu'on peut demander", detail="Le **schéma** : les champs et leurs types."),
    ent("e-exe", (-4.4, 0.4), (6.4, 3), "b", "exécution", sub="appelle les resolvers", detail="La partie du serveur qui exécute la requête : elle appelle les resolvers des champs demandés et garde leurs résultats."),
    ent("e-ru", (4, -3.8), (6.8, 2.8), "b", "resolver user", detail="Un **resolver** : une fonction qui va chercher une donnée."),
    ent("e-ro", (4, 3.8), (6.8, 2.8), "b", "resolver orders"),
] + services("e", 14.6)
step_e = {
    "id": "resolvers", "label": "Schéma, resolvers", "title": "Derrière la requête : un schéma et des resolvers",
    "body": ["Dans le serveur GraphQL : un schéma, et des fonctions qui vont chercher les données."],
    "show": ids(e),
    "links": [L("e-page", "e-exe"), L("e-exe", "e-sch"), L("e-exe", "e-ru"), L("e-exe", "e-ro"), L("e-ru", "e-usr"), L("e-ro", "e-ord")],
    "hud": [{"label": "page demande", "value": "name, orders"}, {"label": "services appelés", "value": 0}],
    "script": [
        wait(800),
        send(["e-page", "e-exe"], label="name, orders"),
        scene(say="Le serveur vérifie d'abord dans le **schéma** que les champs demandés existent.", set=[{"id": "e-exe", "label": "vérifie"}]),
        send(["e-exe", "e-sch"], label="name, orders ?", reply="ils existent"),
        scene(say="Le serveur appelle le **resolver** `user`, qui va chercher Bob et **le rend au serveur**.",
              set=[{"id": "e-exe", "label": "appelle user"}, {"id": "e-ru", "label": "/users/123"}]),
        send(["e-exe", "e-ru", "e-usr"], label="user 123"),
        scene(hud=[hud("services appelés", 1)]),
        send(["e-usr", "e-ru", "e-exe"], label="Bob"),
        scene(say="Il appelle ensuite le **resolver** `orders`, **en lui donnant Bob**.",
              set=[{"id": "e-exe", "label": "appelle orders"}, {"id": "e-ro", "label": "/users/123/orders"}]),
        send(["e-exe", "e-ro"], label="Bob"),
        send(["e-ro", "e-ord"], label="/users/123/orders"),
        scene(hud=[hud("services appelés", 2)]),
        send(["e-ord", "e-ro", "e-exe"], label="2 commandes"),
        wait(1300),
        scene(say="Une autre page ne demande que **le nom**.",
              set=[{"id": "e-exe", "label": None}, {"id": "e-ru", "label": None}, {"id": "e-ro", "label": None}],
              hud=[hud("page demande", "name"), hud("services appelés", 0)]),
        send(["e-page", "e-exe"], label="name"),
        scene(say="Le serveur n'appelle que `user` : le service commandes n'est **pas** appelé.",
              set=[{"id": "e-exe", "label": "appelle user"}, {"id": "e-ru", "label": "/users/123"}, {"id": "e-ro", "dim": True}, {"id": "e-ord", "dim": True}]),
        send(["e-exe", "e-ru", "e-usr"], label="user 123"),
        scene(hud=[hud("services appelés", 1)]),
        send(["e-usr", "e-ru", "e-exe"], label="Bob"),
        wait(3000),
    ],
}

# ---------- 6. la page change : un champ de plus, deux rangées (BFF en haut, GraphQL en bas)
def rangee(p, y, server, sub, page_sub, detail):
    return [
        ent(f"{p}-page", (-11, y), (10, 6), "v", "page « Mon compte » v1", kind="layer", sub=page_sub),
        ent(f"{p}-c1", (0, 1.1), (8.6, 2.4), "y", "Clavier · 100 €", **{"in": f"{p}-page"}),
        ent(f"{p}-srv", (1, y), (9, 3.6), "b", server, sub=sub, detail=detail),
        ent(f"{p}-ord", (12, y), (8, 2.8), "y", "service commandes", sub="product, price, status"),
    ]


f = rangee("f", -3.8, "BFF du site v1", "envoie product, price", None, "Son code choisit les champs qu'il envoie.") \
    + rangee("g", 3.8, "serveur GraphQL v1", "schéma avec status", "demande product, price", "Son **schéma** contient déjà le champ `status`.")
V2 = lambda id, title, **kw: {"id": id, "tone": "r", "title": title, **kw}
LIVREE = lambda p: {"id": f"{p}-c1", "title": "Clavier · 100 € · livrée"}
step_f = {
    "id": "change", "label": "La page change", "title": "La page change : qui doit modifier quoi ?",
    "body": ["En haut avec un BFF, en bas avec GraphQL."],
    "show": ids(f), "links": [L("f-page", "f-srv"), L("f-srv", "f-ord"), L("g-page", "g-srv"), L("g-srv", "g-ord")],
    "hud": [{"label": "page voulue", "value": "v1"}, {"label": "BFF", "value": "0 modifié"}, {"label": "serveur GraphQL", "value": "0 modifié"}],
    "script": [
        wait(900),
        scene(say="La boutique veut afficher le **statut** de chaque commande : le service commandes l'a **déjà**.",
              set=[{"id": "f-c1", "title": "Clavier · 100 € · statut ?"}, {"id": "g-c1", "title": "Clavier · 100 € · statut ?"}],
              hud=[hud("page voulue", "v2 : + statut", "r")]),
        wait(1500),
        scene(say="Avec le BFF, on modifie la page : **version 2**…", set=[V2("f-page", "page « Mon compte » v2")]),
        wait(1300),
        scene(say="…et **côté serveur**, le BFF, qui n'envoyait pas le statut : version 2.",
              set=[V2("f-srv", "BFF du site v2", sub="envoie product, price, status")], hud=[hud("BFF", "1 modifié", "r")]),
        wait(1300),
        send(["f-page", "f-srv", "f-ord"], label="commandes ?", reply="avec status"),
        scene(say="Le statut s'affiche, après **une modification du serveur**.", set=[LIVREE("f")]),
        wait(1800),
        scene(say="Avec GraphQL, on modifie la page : elle demande `status` **en plus**.",
              set=[V2("g-page", "page « Mon compte » v2", sub="demande product, price, status")]),
        wait(1300),
        send(["g-page", "g-srv"], label="+ status"),
        send(["g-srv", "g-ord"], label="commandes ?", reply="avec status"),
        send(["g-srv", "g-page"], label="avec status"),
        scene(say="Le statut s'affiche, et **côté serveur, rien ne change** : `status` était déjà dans le schéma.", set=[LIVREE("g")],
              hud=[hud("serveur GraphQL", "0 modifié", "b")]),
        wait(3500),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "rest-bff-graphql", "title": "REST, BFF, GraphQL", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "v", "label": "page"}, {"tone": "g", "label": "utilisateurs"}, {"tone": "y", "label": "commandes"},
               {"tone": "b", "label": "BFF, GraphQL"}, {"tone": "r", "label": "v2"}],
    "entities": a + b + c + d + e + f, "steps": [step_a, step_b, step_c, step_d, step_e, step_f],
}
# une phrase suivie aussitôt d'un envoi s'efface en pas à pas : une courte attente la garde affichée
for s_ in [s for s in lesson["steps"] if "script" in s]:
    s_["script"] = [x for i, a_ in enumerate(s_["script"]) for x in
                    ([a_, wait(500)] if a_.get("say") and s_["script"][i + 1]["do"] != "wait" else [a_])]
write(lesson, *outputs(HERE, "account.scene.json", "account"))
