---
title: "Reverse proxy, load balancer, API gateway : qui fait quoi ?"
description: "Trois rôles devant des serveurs : le reverse proxy reçoit les requêtes à leur place, le répartiteur de charge les distribue entre des copies, la passerelle d'API applique des règles d'accès. Ce que chacun résout, et les outils qui en cumulent plusieurs."
tags:
  - bit
  - architecture
  - network
  - api
difficulty: beginner
duration: 10
requires: "0.8.0"
contract:
  goal: "Distinguer les rôles de reverse proxy, de répartiteur de charge et de passerelle d'API, et reconnaître ceux qu'un même outil cumule."
  level: beginner
  profile: [learner, professional]
  knows: ["le client-serveur et HTTP (bit web-request-response)", "ce qu'est une API"]
  subject: ["reverse proxy", "répartiteur de charge (load balancer)", "passerelle d'API (API gateway)", "rôle et outil : un outil peut cumuler plusieurs rôles"]
  source: "lake/bronze/local/2026-12-18-gateway-graphql-schemas/gateway-proxy-lb.png"
  source_use: inspire
  source_reason: "Les définitions et la remarque de Boris sur le cumul donnent le fil ; les infographies sont de tiers, donc redessinées."
  validated_by: boris
  validated_on: 2026-12-18
---

Entre Internet et les programmes d'une application, on place souvent un serveur intermédiaire. Selon les équipes, on l'appelle **reverse proxy**, **load balancer** ou **API gateway**, et les trois noms se mélangent vite. Vous verrez le problème que chacun résout, et pourquoi un même outil peut en remplacer trois. L'exemple suivi : une librairie en ligne, avec un site, une API qui donne les livres et leurs prix, et des partenaires qui appellent cette API.

**Prérequis** : le client-serveur et HTTP ([Le web : une adresse, une requête, une page](https://byte-layers.com/fr/bits/web-request-response)), et ce qu'est une API, un programme que d'autres programmes appellent.

# Trois rôles devant des serveurs

## Une librairie en ligne, sans rien devant

Une librairie en ligne tourne avec deux programmes : le **site**, qui envoie les pages, et l'**API**, qui donne les livres et leurs prix. Au départ, le navigateur d'une lectrice appelle directement chacun des deux.

```scene
lesson: assets/roles.scene.json
step: sans-rien
```

Le site et l'API sont **joignables depuis Internet** : chacun a son adresse publique et son **certificat HTTPS**, le fichier qui prouve son identité au navigateur et qu'il faut renouveler. Chacun reçoit aussi directement les attaques qui viennent d'Internet.

## Le reverse proxy : une seule adresse devant les serveurs

La librairie ne veut plus exposer son site et son API un par un. Elle place devant eux un **reverse proxy** : un serveur qui reçoit toutes les requêtes **à leur place**, puis les leur transmet.

```scene
lesson: assets/roles.scene.json
step: reverse-proxy
```

Le reverse proxy déchiffre les requêtes HTTPS, puis envoie chacune au **bon programme** d'après le chemin demandé : `/api/livres` va à l'API, `/accueil` va au site. On règle ensuite le site et l'API pour qu'ils n'acceptent que ses requêtes : depuis Internet, on ne voit que lui. Les certificats sont tous chez lui, qu'il serve un nom de domaine ou plusieurs : le site et l'API n'en gèrent plus. Et si l'API change de machine, le navigateur continue d'appeler la même adresse.

## Le load balancer : répartir entre des copies

À la rentrée, l'API de la librairie reçoit trop de requêtes pour un seul programme. On en lance trois **copies identiques**, et on place devant elles un **load balancer**, ou répartiteur de charge.

```scene
lesson: assets/roles.scene.json
step: load-balancer
```

Le load balancer **distribue les requêtes** entre les copies, par exemple à tour de rôle. Il surveille aussi leur état : une copie qui ne répond plus est **laissée de côté**, et les autres prennent sa part. Le reverse proxy choisit entre des programmes **différents**, le site ou l'API ; le load balancer choisit entre des copies **identiques**.

## L'API gateway : des règles sur les appels d'API

La librairie ouvre son API à des partenaires, comme un comparateur de prix. Il faut alors savoir **qui appelle**, et **combien de fois**. C'est le travail d'une **API gateway**, ou passerelle d'API.

```scene
lesson: assets/roles.scene.json
step: api-gateway
```

Chaque partenaire reçoit une **clé**, qu'il joint à ses requêtes, et un **quota**, un nombre d'appels à ne pas dépasser, par exemple 100 par jour. L'API gateway vérifie la clé et le quota **avant** de laisser passer la requête. Sans clé valable, elle répond `401` (appelant non reconnu) ; quota dépassé, elle répond `429` (trop de requêtes). Dans les deux cas, l'API n'est pas appelée. Pour les partenaires, la gateway prend la place du reverse proxy : une requête acceptée va au load balancer, qui choisit une copie de l'API. Ces règles sont écrites une fois, dans la gateway, et pas dans le code de l'API.

## Trois rôles, pas forcément trois machines

Reverse proxy, load balancer et API gateway sont des **rôles**, pas des machines. Un même logiciel, comme nginx ou Kong, remplit souvent plusieurs de ces rôles. Pour reconnaître un rôle, regardez ce qu'il **décide** pour chaque requête : **où** l'envoyer, vers **quelle** copie, ou **si** elle passe.

```scene
lesson: assets/roles.scene.json
step: cumul
```

Ce tableau compare quatre logiciels répandus : nginx, HAProxy, Traefik et Kong. Il en existe d'autres, dont ceux que louent les clouds.

| Logiciel | Reverse proxy | Load balancer | API gateway |
|---|---|---|---|
| **nginx**, **HAProxy** | oui | oui | en partie : limite le débit ; le quota par jour et la vérification des clés sont à ajouter soi-même |
| **Traefik** | oui | oui | en partie : limite le débit ; les clés se vérifient avec une extension, un programme à soi, ou l'édition commerciale de Traefik |
| **Kong** | oui | oui | oui, c'est son rôle principal ; vérifiez ce que couvre la version gratuite |

La répartition peut aussi se faire dans la gateway ou le reverse proxy. Entre micro-services, un service qui en appelle un autre peut choisir lui-même une copie, dans la liste que tient un **annuaire de services** (*service registry*).

On peut donc commencer avec un seul programme, et n'en ajouter un second que le jour où un rôle manque.

> ⚠️ **Si le programme placé devant les serveurs tombe, plus rien n'est joignable** : toutes les requêtes passent par lui. En production, on le fait donc tourner en plusieurs exemplaires ([Rester en service](https://byte-layers.com/fr/bits/high-availability)).

## Quel rôle pour quelle situation ?

Pour choisir, on part du **besoin** : cacher des serveurs et aiguiller les requêtes, répartir entre des copies, ou contrôler qui appelle l'API. Quel rôle répond à chaque situation ?

```quiz
title: "Quel rôle ?"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Un blog et une boutique tournent sur le même serveur. Vous voulez une seule entrée en HTTPS, qui envoie chaque visiteur vers le bon programme."
    answers:
      - "Un load balancer"
      - "Un reverse proxy"
      - "Une API gateway"
    correct: 2
    explanation: "Deux programmes différents derrière une seule entrée : c'est aiguiller, le rôle du reverse proxy."
  - prompt: "Un site de billetterie est trop lent le jour des ventes. Vous lancez quatre copies du même programme."
    answers:
      - "Un load balancer"
      - "Une API gateway"
      - "Rien : le navigateur choisira une copie"
    correct: 1
    explanation: "Des copies identiques à se partager : c'est répartir la charge, le rôle du load balancer."
  - prompt: "Une API météo est vendue à des entreprises : 1 000 appels par jour pour les unes, 100 000 pour les autres."
    answers:
      - "Un reverse proxy"
      - "Un load balancer"
      - "Une API gateway"
    correct: 3
    explanation: "Il faut savoir qui appelle et compter ses appels : ce sont des règles d'API, le rôle de l'API gateway."
```

## Quatre questions pour vérifier ce que vous avez retenu

```quiz
title: "Reverse proxy, load balancer, API gateway"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Que voit-on depuis Internet quand un reverse proxy est placé devant un site et une API ?"
    answers:
      - "Le reverse proxy seulement"
      - "Le site et l'API, chacun avec son adresse"
      - "L'API seulement"
    correct: 1
    explanation: "Il reçoit les requêtes à la place des serveurs, réglés pour n'accepter que les siennes."
  - prompt: "Qu'est-ce qui distingue un load balancer d'un reverse proxy qui aiguille ?"
    answers:
      - "Le load balancer choisit entre des copies identiques, le reverse proxy entre des programmes différents"
      - "Le load balancer vérifie les clés des partenaires"
      - "Le load balancer ne sert que pour les sites, jamais pour les API"
    correct: 1
    explanation: "Aiguiller, c'est trouver le bon programme. Répartir, c'est partager le travail entre des copies du même programme."
  - prompt: "Un partenaire a dépassé son quota. Que se passe-t-il ?"
    answers:
      - "L'API lui répond plus lentement"
      - "L'API gateway répond 429, sans appeler l'API"
      - "Le load balancer lui donne une copie à lui"
    correct: 2
    explanation: "La gateway vérifie la clé et le quota avant de laisser passer. La requête refusée n'atteint pas l'API."
  - prompt: "Pour avoir les trois rôles, combien de programmes faut-il installer ?"
    answers:
      - "Trois, toujours"
      - "Deux au moins"
      - "Un seul peut suffire, selon l'outil"
    correct: 3
    explanation: "Ce sont des rôles. Kong tient les trois ; nginx, HAProxy ou Traefik en tiennent deux et une partie du troisième."
```

## Récap

- Le **reverse proxy** décide **où** va la requête : il la reçoit à la place des serveurs, déchiffre le HTTPS et l'aiguille vers le bon programme.
- Le **load balancer** (répartiteur de charge) décide **laquelle** des copies identiques répond, et laisse de côté celle qui ne répond plus.
- L'**API gateway** (passerelle d'API) décide **si** l'appel passe : qui appelle, avec quelle clé, dans quel quota.
- Ce sont des **rôles**, qu'on reconnaît à ce qu'ils décident : un même outil peut en tenir plusieurs, et on n'ajoute que ceux dont on a besoin.

> 📖 [Répartition de charge HTTP (nginx, en anglais)](https://docs.f5.com/nginx/admin-guide/load-balancer/http-load-balancer/) · [Middlewares de Traefik (en anglais)](https://doc.traefik.io/traefik/reference/routing-configuration/http/middlewares/overview/) · [Clés d'API avec Kong (en anglais)](https://developer.konghq.com/plugins/key-auth/) · [Le code 429 (MDN)](https://developer.mozilla.org/fr/docs/Web/HTTP/Reference/Status/429)

Pour aller plus loin : les copies et ce qu'elles ne doivent pas garder en mémoire, avec un répartiteur à piloter, dans [Tenir la charge](https://byte-layers.com/fr/bits/scaling-load-balancing) ; l'API gateway devant des micro-services dans [À l'entrée des micro-services](https://byte-layers.com/fr/bits/edge-gateway-bff-graphql).

```ack
J'ai compris
```
