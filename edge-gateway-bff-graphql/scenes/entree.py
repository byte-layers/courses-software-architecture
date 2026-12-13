"""Scènes 2D (kit plan) du bit « À l'entrée des micro-services : passerelle, BFF ou GraphQL ? ».

Exemple propre au bit : une application de VTC, trois clients (appli passager, appli chauffeur, API des
partenaires) et quatre services (courses, tarifs, chauffeurs, paiement).

Dessin, une sorte = un dessin, une couleur = un sens (légende) :
- un client (appli, partenaire) = une boîte pervenche `v` ;
- un service du back = une boîte verte `g` ;
- la passerelle d'entrée (commune, sans code métier) = une boîte jaune `y` ;
- un BFF ou un serveur GraphQL (couche d'agrégation, écrite par une équipe) = une boîte bleue `b` ;
- ce qui est répété ou qui manque passe en rose `r`.
Kit plan : x vers la droite, y vers le bas, unités de 28 px.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import L, scene, send, wait, write, hud


def ent(id, kind, at, size=None, tone=None, parent=None, **kw):
    d = {"id": id, "kind": kind, "at": list(at)}
    if tone: d["tone"] = tone
    if size: d["size"] = list(size) + [1]
    if parent: d["in"] = parent
    d.update({k: v for k, v in kw.items() if v is not None})
    return d


CLI = [("pas", "appli passager"), ("chf", "appli chauffeur"), ("par", "partenaires")]
CY = [-5.0, 0.0, 5.0]
SVC = [("crs", "courses"), ("tar", "tarifs"), ("chs", "chauffeurs"), ("pay", "paiement")]
SY = [-6.0, -2.0, 2.0, 6.0]
CW, CH = 7.6, 2.6
SW, SH = 7.0, 2.4


def clients(p, x, first_detail=None):
    out = []
    for (cid, name), y in zip(CLI, CY):
        out.append(ent(f"{p}-{cid}", "node", (x, y), (CW, CH), "v", title=name,
                       detail=first_detail if cid == "pas" else None))
    return out


def services(p, x, ys=SY, which=SVC, first_detail=None):
    out = []
    for (sid, name), y in zip(which, ys):
        out.append(ent(f"{p}-{sid}", "node", (x, y), (SW, SH), "g", title=name,
                       detail=first_detail if sid == which[0][0] else None))
    return out


# ---------- 1. ce que l'entrée doit faire
a_ents = clients("a", -13, "Trois **applications clientes** : l'appli des passagers, celle des chauffeurs, et les programmes des partenaires.") \
    + services("a", 12, first_detail="Quatre **services**, chacun déployé seul.")
step_a = {
    "id": "besoins", "label": "Les besoins", "title": "Ce que l'entrée doit faire",
    "body": ["Trois applications clientes, quatre services : que faut-il placer à l'entrée ?"],
    "show": [e["id"] for e in a_ents],
    "links": [L(f"a-{c}", f"a-{s}") for c, _ in CLI for s, _ in SVC],
    "hud": [{"label": "règles communes", "value": 0}, {"label": "par application", "value": 0}],
    "script": [
        wait(900),
        scene(say="Toutes les applications ont besoin de la même chose : **TLS**, savoir **qui appelle**, journaliser.",
              set=[{"id": f"a-{c}", "label": "TLS, identité"} for c, _ in CLI], hud=[hud("règles communes", 3)]),
        wait(1200),
        scene(say="Les partenaires ont en plus une **clé** et un **quota** : c'est aussi une règle commune.",
              set=[{"id": "a-par", "label": "clé, 100 appels/min"}], hud=[hud("règles communes", 5)]),
        wait(1200),
        scene(say="L'écran d'une course, lui, veut la course, son prix et son chauffeur **assemblés**.",
              set=[{"id": "a-pas", "label": "course + prix + chauffeur"}], hud=[hud("par application", 1)]),
        send(["a-pas", "a-crs"], label="course"),
        send(["a-pas", "a-tar"], label="prix"),
        send(["a-pas", "a-chs"], label="chauffeur"),
        scene(say="Deux natures de besoins : **communs à toutes**, et **propres à une application**.",
              set=[{"id": "a-chf", "label": "ses courses du jour"}], hud=[hud("par application", 2)]),
        wait(3000),
    ],
}

# ---------- 2. les solutions possibles
b_ents = clients("b", -14) + services("b", 12) + [
    ent("b-gw", "node", (-2, 0), (6.4, 13.0), "y", title="passerelle",
        detail="Une **passerelle** : une seule entrée, qui applique les règles communes."),
    ent("b-bff", "node", (-2, -5), (6.4, 2.6), "b", title="BFF passager",
        detail="Un **BFF** : un back écrit pour une application cliente, qui assemble ce qu'elle affiche."),
    ent("b-bff2", "node", (-2, 0), (6.4, 2.6), "b", title="BFF chauffeur"),
    ent("b-bff3", "node", (-2, 5), (6.4, 2.6), "b", title="API partenaires"),
]
step_b = {
    "id": "solutions", "label": "Les solutions", "title": "Les solutions possibles",
    "body": ["Trois solutions pour gérer les requêtes qui entrent, et ce que chacune laisse de côté."],
    "show": [e["id"] for e in b_ents if e["id"] not in ("b-gw", "b-bff", "b-bff2", "b-bff3")],
    "links": [L(f"b-{c}", f"b-{s}") for c, _ in CLI for s, _ in SVC],
    "hud": [{"label": "solution", "value": "aucune"}],
    "script": [
        wait(900),
        scene(say="Tout dans chaque service : chacun vérifie les clés et compte les quotas. **Quatre fois** le même code.",
              set=[{"id": f"b-{s}", "tone": "r", "label": "clés, quotas"} for s, _ in SVC], hud=[hud("solution", "services")]),
        wait(1500),
        scene(say="Une **passerelle** seule : les règles communes sont écrites une fois…",
              set=[{"id": f"b-{s}", "tone": "g", "label": None} for s, _ in SVC], show=["b-gw"],
              unlink=[{"from": f"b-{c}", "to": f"b-{s}"} for c, _ in CLI for s, _ in SVC],
              link=[L(f"b-{c}", "b-gw") for c, _ in CLI] + [L("b-gw", f"b-{s}") for s, _ in SVC],
              hud=[hud("solution", "passerelle")]),
        send(["b-pas", "b-gw", "b-crs"], label="course"),
        send(["b-pas", "b-gw", "b-tar"], label="prix"),
        send(["b-pas", "b-gw", "b-chs"], label="chauffeur"),
        scene(say="…mais l'appli passager fait toujours **trois appels** et assemble elle-même.",
              set=[{"id": "b-pas", "tone": "r", "label": "3 appels"}]),
        wait(1500),
        scene(say="Des **BFF** seuls : chacun assemble pour son application, l'appli passager ne fait plus qu'**un appel**…",
              set=[{"id": "b-pas", "tone": "v", "label": "1 appel"}],
              hide=["b-gw"], show=["b-bff", "b-bff2", "b-bff3"],
              link=[L("b-pas", "b-bff"), L("b-chf", "b-bff2"), L("b-par", "b-bff3")]
              + [L("b-bff", f"b-{s}") for s in ("crs", "tar", "chs")]
              + [L("b-bff2", f"b-{s}") for s in ("crs", "chs")]
              + [L("b-bff3", f"b-{s}") for s in ("crs", "tar", "pay")],
              hud=[hud("solution", "BFF")]),
        send(["b-pas", "b-bff", "b-crs"], label="course"),
        scene(say="…mais TLS, l'identité, les clés et les quotas se refont **dans chaque BFF**.",
              set=[{"id": b, "tone": "r", "label": "TLS, clés, quotas"} for b in ("b-bff", "b-bff2", "b-bff3")]),
        wait(3000),
    ],
}

# ---------- 3. deux couches, deux métiers
c_ents = clients("c", -16) + services("c", 14) + [
    ent("c-gw", "node", (-5.5, 0), (6.0, 13.0), "y", title="passerelle d'entrée", sub="règles communes",
        detail="La **passerelle d'entrée** (*edge gateway*) : la seule porte ouverte sur l'extérieur, commune à toutes les applications."),
    ent("c-bp", "node", (4, -5), (6.4, 2.6), "b", title="BFF passager",
        detail="Derrière la passerelle, un **BFF** par application, écrit par l'équipe de cette application : il assemble."),
    ent("c-bc", "node", (4, 0), (6.4, 2.6), "b", title="BFF chauffeur"),
    ent("c-api", "node", (4, 5), (6.4, 2.6), "b", title="API partenaires", sub="leur BFF"),
]
step_c = {
    "id": "deux-couches", "label": "Deux rôles", "title": "Deux programmes, deux rôles",
    "body": ["D'abord la passerelle, la même pour tous ; puis le BFF de chaque application."],
    "show": [e["id"] for e in c_ents],
    "links": [L(f"c-{c}", "c-gw") for c, _ in CLI]
    + [L("c-gw", b) for b in ("c-bp", "c-bc", "c-api")]
    + [L("c-bp", f"c-{s}") for s in ("crs", "tar", "chs")]
    + [L("c-bc", f"c-{s}") for s in ("crs", "chs")]
    + [L("c-api", f"c-{s}") for s in ("crs", "pay")],
    "hud": [{"label": "passerelle", "value": "règles"}, {"label": "BFF", "value": "code de l'appli"}],
    "script": [
        wait(900),
        send(["c-par", "c-gw"], label="sans clé"),
        scene(say="La passerelle refuse un partenaire sans clé : **401**, le BFF n'est même pas appelé.",
              set=[{"id": "c-par", "tone": "r", "label": "401"}]),
        wait(1200),
        scene(say="Avec sa clé, il passe, tant qu'il reste dans son **quota**.",
              set=[{"id": "c-par", "tone": "v", "label": "clé ok"}]),
        send(["c-par", "c-gw", "c-api", "c-crs"], label="courses"),
        scene(say="L'appli passager, elle, passe par **son** BFF, qui assemble la course, le prix et le chauffeur.",
              set=[{"id": "c-bp", "label": "assemble"}]),
        send(["c-pas", "c-gw", "c-bp"], label="écran course"),
        send(["c-bp", "c-crs"], label="course"),
        send(["c-bp", "c-tar"], label="prix"),
        send(["c-bp", "c-chs"], label="chauffeur"),
        send(["c-bp", "c-gw", "c-pas"], label="une réponse"),
        scene(say="La passerelle applique des **règles**, le BFF contient le **code propre à l'application**.", set=[{"id": "c-bp", "label": None}]),
        wait(3000),
    ],
}

# ---------- 4. les outils de la passerelle
d_ents = [
    ent("d-cli", "node", (-15, 0), (7.0, 2.6), "v", title="application"),
    ent("d-gw", "layer", (-1, 0), (14, 9.5), "y", title="passerelle d'entrée", sub="Kong, APISIX, Traefik étendu, cloud",
        detail="Un **outil de passerelle** : on le configure, on n'y écrit pas de code."),
    ent("d-tls", "node", (-3.2, -1.6), (5.4, 2.0), "n", parent="d-gw", title="TLS",
        detail="Chaque règle est un **module** (un plugin chez Kong) qu'on active et qu'on règle."),
    ent("d-key", "node", (3.2, -1.6), (5.4, 2.0), "n", parent="d-gw", title="clés"),
    ent("d-quo", "node", (-3.2, 2.2), (5.4, 2.0), "n", parent="d-gw", title="quotas"),
    ent("d-rte", "node", (3.2, 2.2), (5.4, 2.0), "n", parent="d-gw", title="routage"),
    ent("d-bff", "node", (14, 0), (7.0, 2.6), "b", title="BFF"),
]
step_d = {
    "id": "outils", "label": "Les outils", "title": "Les outils de la passerelle",
    "body": ["Une passerelle d'entrée se prend presque toujours toute faite : c'est un outil qu'on configure."],
    "show": ["d-cli", "d-gw", "d-bff"],
    "links": [L("d-cli", "d-gw"), L("d-gw", "d-bff")],
    "hud": [{"label": "modules actifs", "value": 0}],
    "script": [
        wait(900),
        scene(say="On **active** des modules et on les **règle** : TLS, clés, quotas, routage.",
              show=["d-tls", "d-key", "d-quo", "d-rte"], hud=[hud("modules actifs", 4)]),
        send(["d-cli", "d-gw", "d-bff"], label="requête"),
        wait(1300),
        scene(say="Ce que ces outils ne font pas, ou mal : **assembler** une réponse à partir de plusieurs services. C'est le travail du BFF.",
              set=[{"id": "d-bff", "label": "assemble : du code"}]),
        wait(3000),
    ],
}

# ---------- 5. le BFF en REST ou en GraphQL
e_ents = [
    ent("e-pas", "node", (-16, -4), (7.6, 2.6), "v", title="appli passager"),
    ent("e-par", "node", (-16, 4), (7.6, 2.6), "v", title="partenaires"),
    ent("e-gw", "node", (-6, 0), (5.6, 12.0), "y", title="passerelle"),
    ent("e-gql", "node", (3.5, -4), (7.4, 2.8), "b", title="serveur GraphQL", sub="un schéma",
        detail="Un **serveur GraphQL** joue le rôle du BFF : l'application cliente décrit les champs qu'elle veut, en une requête."),
    ent("e-rest", "node", (3.5, 4), (7.4, 2.6), "b", title="API REST partenaires"),
] + services("e", 15, ys=[-6.0, -2.0, 2.0], which=SVC[:3])
step_e = {
    "id": "graphql", "label": "REST ou GraphQL", "title": "Le BFF en REST ou en GraphQL",
    "body": ["Derrière une seule passerelle, un BFF en GraphQL et une API REST pour les partenaires."],
    "show": [e["id"] for e in e_ents],
    "links": [L("e-pas", "e-gw"), L("e-par", "e-gw"), L("e-gw", "e-gql"), L("e-gw", "e-rest")]
    + [L("e-gql", f"e-{s}") for s in ("crs", "tar", "chs")] + [L("e-rest", "e-crs")],
    "hud": [{"label": "BFF", "value": "GraphQL"}],
    "script": [
        wait(900),
        scene(say="L'appli passager envoie **une requête GraphQL** : la course, son prix, le nom du chauffeur, rien de plus.",
              set=[{"id": "e-pas", "label": "course, prix, chauffeur"}]),
        send(["e-pas", "e-gw", "e-gql"], label="requête"),
        send(["e-gql", "e-crs"], label="course"),
        send(["e-gql", "e-tar"], label="prix"),
        send(["e-gql", "e-chs"], label="nom"),
        send(["e-gql", "e-gw", "e-pas"], label="ces champs"),
        scene(say="Les partenaires gardent leur **API REST**, derrière la même passerelle : REST et GraphQL cohabitent.",
              set=[{"id": "e-pas", "label": None}]),
        send(["e-par", "e-gw", "e-rest", "e-crs"], label="GET /rides"),
        scene(say="GraphQL ou REST, c'est **la manière d'écrire** le BFF, pas une autre architecture.",
              hud=[hud("BFF", "GraphQL + REST")]),
        wait(3000),
    ],
}

# ---------- 6. la fédération GraphQL
g_ents = [
    ent("g-pas", "node", (-16, 0), (7.6, 2.6), "v", title="appli passager"),
    ent("g-gw", "node", (-6, 0), (5.6, 12.0), "y", title="passerelle"),
    ent("g-rt", "node", (3.5, 0), (7.4, 2.8), "b", title="serveur GraphQL", sub="un schéma",
        detail="Au départ, **un seul serveur GraphQL** et un seul schéma, tenus par une équipe."),
] + services("g", 15, ys=[-5.0, 0.0, 5.0], which=SVC[:3])
step_g = {
    "id": "federation", "label": "Fédération", "title": "La fédération GraphQL",
    "body": ["Quand le schéma grossit, chaque service en publie sa part."],
    "show": [e["id"] for e in g_ents],
    "links": [L("g-pas", "g-gw"), L("g-gw", "g-rt")] + [L("g-rt", f"g-{s}") for s in ("crs", "tar", "chs")],
    "hud": [{"label": "schéma", "value": "1 équipe"}],
    "script": [
        wait(900),
        scene(say="Un seul schéma, tenu par une seule équipe : chaque nouveau champ **passe par elle**.",
              set=[{"id": "g-rt", "tone": "r", "label": "3 équipes attendent"}]),
        wait(1400),
        scene(say="Avec la **fédération**, chaque service publie **sa part** du schéma : un **sous-graphe**.",
              set=[{"id": "g-crs", "label": "type Course"}, {"id": "g-tar", "label": "type Tarif"},
                   {"id": "g-chs", "label": "type Chauffeur"}],
              hud=[hud("schéma", "3 sous-graphes")]),
        wait(1300),
        scene(say="Un **routeur** GraphQL les assemble en un schéma unique : les applications clientes ne voient que lui.",
              set=[{"id": "g-rt", "tone": "b", "title": "routeur GraphQL", "sub": None, "label": "compose"}]),
        send(["g-pas", "g-gw", "g-rt"], label="requête"),
        send(["g-rt", "g-crs"], label="course"),
        send(["g-rt", "g-tar"], label="prix"),
        send(["g-rt", "g-chs"], label="nom"),
        send(["g-rt", "g-gw", "g-pas"], label="une réponse"),
        scene(say="Devant le routeur, la **passerelle** garde les clés et les quotas.",
              set=[{"id": "g-gw", "label": "clés, quotas"}]),
        wait(3000),
    ],
}

# ---------- 6. quand s'en passer
f_ents = [
    ent("f-web", "node", (-11, 0), (7.6, 2.6), "v", title="un site"),
    ent("f-gw", "node", (-1, 0), (6.0, 2.6), "y", title="passerelle"),
    ent("f-bff", "node", (-1, 4.5), (6.0, 2.6), "b", title="BFF"),
    ent("f-rp", "node", (-1, 0), (6.0, 2.6), "n", title="reverse proxy", sub="TLS, routage"),
    ent("f-api", "node", (10, 0), (8.0, 2.6), "g", title="une API",
        detail="Une seule **API**, une seule application cliente : il n'y a rien à router ni à assembler."),
]
step_f = {
    "id": "sans", "label": "S'en passer", "title": "Quand s'en passer",
    "body": ["Une passerelle ou un BFF de plus, c'est un programme de plus à faire tourner."],
    "show": ["f-web", "f-gw", "f-bff", "f-api"],
    "links": [L("f-web", "f-gw"), L("f-gw", "f-bff"), L("f-bff", "f-api")],
    "hud": [{"label": "à faire tourner", "value": 3}],
    "script": [
        wait(900),
        scene(say="Une seule application, une seule API : le BFF n'a **rien à assembler**.",
              set=[{"id": "f-bff", "tone": "r", "label": "inutile"}]),
        wait(1200),
        scene(say="Pas de partenaires ni de quotas : une passerelle d'API n'apporte rien qu'un reverse proxy ne fasse déjà.",
              set=[{"id": "f-gw", "tone": "r", "label": "de trop"}]),
        wait(1200),
        scene(say="Il reste un **reverse proxy** pour TLS et le routage, et le site appelle l'API **sans passerelle ni BFF**. On ajoutera une couche le jour où un besoin la justifie.",
              hide=["f-gw", "f-bff"], show=["f-rp"],
              link=[L("f-web", "f-rp"), L("f-rp", "f-api")], hud=[hud("à faire tourner", 2)]),
        send(["f-web", "f-rp", "f-api"], label="requête"),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "edge-gateway-bff-graphql", "title": "À l'entrée des micro-services", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "v", "label": "application cliente"}, {"tone": "g", "label": "service"},
               {"tone": "y", "label": "passerelle d'entrée"}, {"tone": "b", "label": "BFF"}],
    "entities": a_ents + b_ents + c_ents + d_ents + e_ents + g_ents + f_ents,
    "steps": [step_a, step_b, step_c, step_d, step_e, step_g, step_f],
}
write(lesson, *outputs(HERE, "entree.scene.json", "entree"))
