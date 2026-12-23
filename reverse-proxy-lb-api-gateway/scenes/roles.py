"""Scènes 2D (kit plan) du bit « Reverse proxy, load balancer, API gateway : qui fait quoi ? ».

Exemple propre au bit : une librairie en ligne, son site, son API (livres et prix), et des partenaires qui
appellent l'API. Lecture de gauche (ceux qui appellent) à droite (les programmes de la librairie).

Une couleur = un sens (légende) : appelant `n`, programme de la librairie `g`, reverse proxy `y`,
load balancer `b`, API gateway `v` ; une copie de l'API = un bloc `g` (trois blocs pour trois copies) ; rose `r` = refusé, débordé ou en panne.
Kit plan : x vers la droite, y vers le bas, unités de 28 px.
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


S = (6.8, 2.8)
NAV = "Le **navigateur** d'une lectrice, n'importe où sur Internet."

# ---------- 1. sans rien devant
a = [
    ent("a-nav", (-9, 0), S, "n", "navigateur", detail=NAV),
    ent("a-site", (8, -3.5), (8.4, 2.8), "g", "site", sub="www.librairie.example", detail="Le **site** envoie les pages."),
    ent("a-api", (8, 3.5), (8.4, 2.8), "g", "API", sub="api.librairie.example", detail="L'**API** donne les livres et leurs prix."),
]
step_a = {
    "id": "sans-rien", "label": "Sans rien devant", "title": "Une librairie en ligne, sans rien devant",
    "body": ["Le navigateur appelle directement le site, puis l'API."],
    "show": [e["id"] for e in a], "links": [L("a-nav", "a-site"), L("a-nav", "a-api")],
    "hud": [{"label": "certificats chez", "value": "site, API"}],
    "script": [
        wait(800),
        send(["a-nav", "a-site"], label="la page", reply="page"),
        send(["a-nav", "a-api"], label="les livres", reply="livres"),
        scene(say="Le site et l'API ont chacun leur adresse publique et leur **certificat HTTPS**.",
              set=[{"id": "a-site", "label": "certificat 1"}, {"id": "a-api", "label": "certificat 2"}]),
        wait(1500),
        scene(say="Le site et l'API sont **exposés** : chacun reçoit directement les attaques qui viennent d'Internet.",
              set=[{"id": "a-site", "tone": "r", "label": "exposé"}, {"id": "a-api", "tone": "r", "label": "exposée"}]),
        wait(3000),
    ],
}

# ---------- 2. reverse proxy
b = [
    ent("b-nav", (-13, 0), S, "n", "navigateur", detail=NAV),
    ent("b-rp", (-1, 0), (8.4, 4.2), "y", "reverse proxy", sub="librairie.example",
        detail="Le **reverse proxy** reçoit les requêtes à la place du site et de l'API."),
    ent("b-site", (11, -3.5), S, "g", "site"),
    ent("b-api", (11, 3.5), S, "g", "API"),
]
step_b = {
    "id": "reverse-proxy", "label": "Reverse proxy", "title": "Le reverse proxy : une seule adresse",
    "body": ["Un serveur reçoit les requêtes à la place du site et de l'API."],
    "show": ["b-nav", "b-site", "b-api"], "links": [L("b-nav", "b-site"), L("b-nav", "b-api")],
    "hud": [{"label": "certificats chez", "value": "site, API"}],
    "script": [
        wait(800),
        scene(say="Le **reverse proxy** se place devant : c'est la seule adresse visible depuis Internet.",
              show=["b-rp"], unlink=[{"from": "b-nav", "to": "b-site"}, {"from": "b-nav", "to": "b-api"}],
              link=[L("b-nav", "b-rp"), L("b-rp", "b-site"), L("b-rp", "b-api")]),
        wait(1200),
        scene(say="Il **déchiffre le HTTPS** : les certificats sont **tous chez lui**.", set=[{"id": "b-rp", "label": "certificats"}],
              hud=[hud("certificats chez", "reverse proxy")]),
        wait(900),
        scene(say="Un chemin qui commence par `/api` part vers **l'API**…", set=[{"id": "b-api", "label": "/api/…"}]),
        send(["b-nav", "b-rp", "b-api"], label="/api/livres"),
        scene(say="…et le reste part vers **le site**.", set=[{"id": "b-site", "label": "le reste"}]),
        send(["b-nav", "b-rp", "b-site"], label="/accueil"),
        wait(2500),
    ],
}

# ---------- 3. load balancer
c = [
    ent("c-rp", (-13, 0), S, "y", "reverse proxy", detail="Le **reverse proxy** lui envoie les requêtes destinées à l'API."),
    ent("c-lb", (-1, 0), (7.6, 4.2), "b", "load balancer", detail="Le **load balancer** choisit une copie pour chaque requête."),
    ent("c-1", (11, -5), S, "g", "API", sub="copie 1"),
    ent("c-2", (11, 0), S, "g", "API", detail="Trois **copies identiques** : n'importe laquelle peut répondre."),
    ent("c-3", (11, 5), S, "g", "API", sub="copie 3"),
]
ALL = ["c-1", "c-2", "c-3"]
step_c = {
    "id": "load-balancer", "label": "Load balancer", "title": "Le load balancer : répartir entre des copies",
    "body": ["Trop de requêtes pour un seul programme."],
    "show": ["c-rp", "c-2"], "links": [L("c-rp", "c-2")],
    "hud": [{"label": "copies actives", "value": 1}],
    "script": [
        wait(600),
        send(["c-rp", "c-2"]), send(["c-rp", "c-2"]),
        scene(say="Une seule API ne suffit plus : les requêtes attendent.", set=[{"id": "c-2", "tone": "r", "label": "débordée"}]),
        wait(1300),
        scene(say="On lance **trois copies** identiques, et un **load balancer** devant elles.",
              set=[{"id": "c-2", "tone": "g", "label": None, "sub": "copie 2"}], show=["c-lb", "c-1", "c-3"],
              unlink=[{"from": "c-rp", "to": "c-2"}], link=[L("c-rp", "c-lb")] + [L("c-lb", x) for x in ALL],
              hud=[hud("copies actives", 3)]),
        wait(900),
        scene(say="Il distribue les requêtes, ici **à tour de rôle**.", set=[{"id": "c-lb", "label": "à tour de rôle"}]),
        send(["c-rp", "c-lb", "c-1"]), send(["c-rp", "c-lb", "c-2"]), send(["c-rp", "c-lb", "c-3"]),
        scene(say="La copie 2 ne répond plus : le load balancer **la laisse de côté**.",
              set=[{"id": "c-2", "tone": "r", "label": "ne répond plus"}],
              unlink=[{"from": "c-lb", "to": "c-2"}], hud=[hud("copies actives", 2)]),
        send(["c-rp", "c-lb", "c-1"]), send(["c-rp", "c-lb", "c-3"]),
        wait(2500),
    ],
}

# ---------- 4. API gateway : elle décide si l'appel passe ; le load balancer choisit ensuite une copie
d = [
    ent("d-cmp", (-17.5, -3.5), (7.6, 2.8), "n", "comparateur de prix", detail="Un **partenaire** : son programme appelle l'API de la librairie."),
    ent("d-inc", (-17.5, 3.5), (7.6, 2.8), "n", "programme inconnu"),
    ent("d-gw", (-7.5, 0), (7, 4.2), "v", "API gateway", detail="L'**API gateway** vérifie la clé et le quota de chaque appel."),
    ent("d-lb", (2.5, 0), (7, 4.2), "b", "load balancer", detail="Le **load balancer** choisit une copie pour chaque appel accepté."),
    ent("d-1", (12.5, -5), S, "g", "API", detail="Trois **copies identiques** de l'API."),
    ent("d-2", (12.5, 0), S, "g", "API"),
    ent("d-3", (12.5, 5), S, "g", "API"),
]
step_d = {
    "id": "api-gateway", "label": "API gateway", "title": "L'API gateway : des règles sur les appels d'API",
    "body": ["Des programmes partenaires appellent l'API de la librairie."],
    "show": [e["id"] for e in d],
    "links": [L("d-cmp", "d-gw"), L("d-inc", "d-gw"), L("d-gw", "d-lb"), L("d-lb", "d-1"), L("d-lb", "d-2"), L("d-lb", "d-3")],
    "hud": [{"label": "copies API", "value": 3}, {"label": "quota", "value": "98 / 100"}, {"label": "dernier appel", "value": "—"}],
    "script": [
        wait(800),
        scene(say="Le comparateur de prix joint **sa clé** : la gateway le reconnaît et compte son appel.",
              set=[{"id": "d-cmp", "label": "avec sa clé"}]),
        send(["d-cmp", "d-gw"], label="prix d'un livre"),
        scene(hud=[hud("quota", "99 / 100")]),
        send(["d-gw", "d-lb", "d-1"], label="prix d'un livre"),
        scene(hud=[hud("dernier appel", "accepté", "n")]),
        wait(1300),
        scene(say="Un programme inconnu appelle **sans clé**.", set=[{"id": "d-inc", "label": "sans clé"}]),
        send(["d-inc", "d-gw"], label="sans clé"),
        scene(say="La gateway le refuse : **401**. L'API ne reçoit rien.",
              set=[{"id": "d-inc", "tone": "r", "label": "refusé : 401"}], hud=[hud("dernier appel", "refusé : 401", "r")]),
        wait(1300),
        scene(say="Le comparateur utilise son dernier appel autorisé, le **100e**.", set=[{"id": "d-cmp", "label": "100e appel"}]),
        send(["d-cmp", "d-gw"], label="prix d'un livre"),
        scene(hud=[hud("quota", "100 / 100", "r")]),
        send(["d-gw", "d-lb", "d-2"], label="prix d'un livre"),
        scene(hud=[hud("dernier appel", "accepté", "n")]),
        wait(1300),
        scene(say="Il appelle une **101e** fois.", set=[{"id": "d-cmp", "label": "101e appel"}]),
        send(["d-cmp", "d-gw"], label="prix d'un livre"),
        scene(say="Son **quota** est dépassé : la gateway répond **429**, et l'API ne reçoit rien.",
              set=[{"id": "d-cmp", "tone": "r", "label": "refusé : 429"}], hud=[hud("dernier appel", "refusé : 429", "r")]),
        wait(3000),
    ],
}

# ---------- 5. cumul : le même outil tient plusieurs rôles
R = (6.8, 2.8)
e = [
    ent("e-cli", (-14, 0), (6, 2.8), "n", "appelants", detail="Des navigateurs et des programmes partenaires."),
    ent("e-box", (0, 0), (10.4, 14.5), "n", "", kind="layer"),
    ent("e-rp", (0, -3.9), R, "y", "reverse proxy", detail="Reçoit, déchiffre le HTTPS, aiguille."),
    ent("e-gw", (0, 0.3), R, "v", "API gateway", detail="Vérifie les clés et les quotas."),
    ent("e-lb", (0, 4.5), R, "b", "load balancer", detail="Répartit entre les copies."),
    ent("e-api", (14, 0), (6, 2.8), "g", "API", sub="3 copies"),
]
for x in e:
    if x["id"] in ("e-rp", "e-gw", "e-lb"):
        x["in"] = "e-box"
e[1]["title"] = "Kong"
e[1]["detail"] = "**Un seul programme** à installer, qui tient plusieurs rôles."
step_e = {
    "id": "cumul", "label": "Un outil, des rôles", "title": "Trois rôles, pas forcément trois machines",
    "body": ["Un seul logiciel peut remplir plusieurs rôles."],
    "show": ["e-cli", "e-box", "e-rp", "e-gw", "e-lb", "e-api"],
    "links": [L("e-cli", "e-box"), L("e-box", "e-api")],
    "hud": [{"label": "programme", "value": "Kong"}, {"label": "rôles tenus", "value": "3"}],
    "script": [
        wait(800),
        scene(say="**Kong** tient les trois rôles, dans un seul programme.",
              set=[{"id": "e-rp", "label": "oui"}, {"id": "e-gw", "label": "oui"}, {"id": "e-lb", "label": "oui"}]),
        send(["e-cli", "e-box", "e-api"], label="requête"),
        wait(1200),
        scene(say="**nginx** en tient deux. Côté API gateway, il limite le débit ; les clés restent à configurer.",
              set=[{"id": "e-box", "title": "nginx"}, {"id": "e-gw", "label": "en partie"}],
              hud=[hud("programme", "nginx"), hud("rôles tenus", "2 et une partie")]),
        send(["e-cli", "e-box", "e-api"], label="requête"),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "reverse-proxy-lb-api-gateway", "title": "Reverse proxy, load balancer, API gateway",
    "lang": "fr", "kit": "plan",
    "legend": [{"tone": "n", "label": "appelant"}, {"tone": "g", "label": "site, API"}, {"tone": "r", "label": "problème, refus"}],
    "entities": a + b + c + d + e, "steps": [step_a, step_b, step_c, step_d, step_e],
}
# une phrase suivie aussitôt d'un envoi s'efface en pas à pas : une courte attente la garde affichée
for s_ in lesson["steps"]:
    s_["script"] = [x for i, a_ in enumerate(s_["script"]) for x in
                    ([a_, wait(500)] if a_.get("say") and s_["script"][i + 1]["do"] != "wait" else [a_])]
write(lesson, *outputs(HERE, "roles.scene.json", "roles"))
