---
title: "À l'entrée des micro-services : passerelle, BFF ou GraphQL ?"
description: "Ce que l'entrée d'une architecture micro-services doit faire, et qui le fait : la passerelle d'entrée pour ce qui est commun à toutes les applications clientes, le BFF (Backend For Frontend), en REST ou en GraphQL, pour ce qui est propre à une interface. Les outils de passerelle, la fédération GraphQL, et quand s'en passer."
tags:
  - bit
  - architecture
  - microservices
  - api
difficulty: intermediate
duration: 15
requires: "0.8.0"
contract:
  goal: "Savoir ce qu'on place à l'entrée d'une architecture micro-services, passerelle d'entrée, BFF en REST ou en GraphQL, et choisir selon les besoins des applications clientes"
  level: intermediate
  profile: [learner, professional]
  knows: ["le client-serveur et HTTP", "une API REST", "ce qu'est un micro-service"]
  subject: ["passerelle d'entrée (edge gateway)", "BFF (Backend For Frontend)", "besoins transverses et besoins propres à une interface", "outils de passerelle : Kong, APISIX, Traefik, passerelles des clouds", "GraphQL comme couche d'agrégation", "fédération GraphQL"]
  validated_by: boris
  validated_on: 2026-12-13
---

Dans une architecture micro-services, des **applications clientes** (une appli mobile, un site, le programme d'un partenaire) appellent des **services**. Entre les deux, il faut une **entrée**. Vous verrez ce qu'elle doit faire, pourquoi ces besoins sont de **deux natures**, et qui s'en charge : la **passerelle d'entrée**, le **BFF** (*Backend For Frontend*, un serveur propre à une application), en REST ou en GraphQL. L'exemple suivi : une application de VTC, avec une appli pour les passagers, une pour les chauffeurs, les programmes de partenaires, et quatre services.

**Prérequis** : le client-serveur et HTTP ([Le web : une adresse, une requête, une page](https://byte-layers.com/fr/bits/web-request-response)), une API REST ([Les protocoles entre programmes](https://byte-layers.com/fr/bits/communication-protocols)), et ce qu'est un micro-service ([Monolithe, monolithe modulaire, micro-services](https://byte-layers.com/fr/bits/monolith-to-microservices)).

# L'entrée des micro-services

## Ce que l'entrée doit faire

Notre contexte simplifié : une appli de VTC organisée en micro-services. **Trois applications clientes** (l'appli des passagers, celle des chauffeurs et les programmes de partenaires, comme un comparateur de prix) appellent **quatre services** (courses, tarifs, chauffeurs, paiement). Que faut-il placer **à l'entrée**, entre les applications et les services ? Regardez ce que chaque application attend.

```scene
lesson: assets/entree.scene.json
step: besoins
```

Certains besoins sont **communs à toutes les applications** : chiffrer avec TLS, savoir qui appelle, journaliser, et pour les partenaires, vérifier une **clé** et compter un **quota**. Ce sont des règles, les mêmes pour tous. D'autres sont **propres à une application** : l'écran d'une course, dans l'appli des passagers, veut la course, son prix et son chauffeur, assemblés en une réponse. L'appli des chauffeurs veut d'autres données, et les partenaires encore d'autres.

## Les solutions possibles

Pour gérer les requêtes qui entrent dans notre système, plusieurs solutions sont possibles. On peut tout mettre dans les services, ou placer un programme entre les applications et les services : une **passerelle**, un seul programme par lequel passent toutes les requêtes, ou un **BFF** (*Backend For Frontend*), un serveur propre à chaque application, qui appelle les services pour elle.

```scene
lesson: assets/entree.scene.json
step: solutions
```

Ce tableau compare les trois solutions sur les besoins communs à toutes les applications et sur ceux propres à une application :

| Solution | Besoins communs (clés, quotas, TLS) | Besoins propres à une application (assembler) |
|---|---|---|
| Tout dans chaque service | répétés dans chaque service | faits par l'application, en plusieurs appels |
| Une passerelle seule | écrits **une fois** | toujours faits par l'application |
| Un BFF seul | répétés dans chaque BFF | faits **pour chaque application** |

Aucune ne traite bien à la fois les besoins communs et ceux propres à chaque application.

## Deux programmes, deux rôles

Dans notre système, une requête passe par deux programmes. D'abord la **passerelle**, la même pour toutes les applications : elle vérifie qui appelle, sa clé, son quota, et refuse ce qui n'est pas en règle. Puis, si elle est acceptée, le **BFF** de l'application : il demande aux services ce qu'il faut et renvoie **une seule réponse**.

```scene
lesson: assets/entree.scene.json
step: deux-couches
```

La **passerelle d'entrée** (*edge gateway*) est le seul programme joignable depuis Internet : une requête refusée n'atteint ni BFF ni service. Derrière la passerelle, chaque application a son **BFF**, écrit par l'équipe de cette application : il appelle les services et **assemble** une réponse adaptée à ses écrans. Pour les partenaires, ce BFF est l'**API partenaires** qu'on leur ouvre. La passerelle applique des règles, le BFF contient le **code propre à l'application**.

## Les outils de la passerelle

La passerelle d'entrée, le programme par lequel passent toutes les requêtes, s'écrit rarement soi-même : on choisit un outil, et on le configure.

```scene
lesson: assets/entree.scene.json
step: outils
```

**Kong** et **APISIX** sont des passerelles d'API libres. Chaque cloud a aussi sa passerelle (AWS API Gateway, Azure API Management…). Ces passerelles fonctionnent par **modules qu'on active** : TLS, clés, quotas, routage. Pour choisir, deux questions : l'héberger soi-même (Kong, APISIX), ou la louer à un cloud et payer souvent à l'appel ? Et les fonctions dont on a besoin sont-elles gratuites, ou réservées à une version payante ?

**Traefik** n'est pas une passerelle d'API au départ, mais un **reverse proxy** : un serveur qui reçoit les requêtes à la place des programmes placés derrière lui, déchiffre la connexion TLS et transmet chaque requête au bon programme. Ses *middlewares* et ses plugins lui ajoutent clés et quotas.

Ce que ces outils, Traefik compris, font mal, c'est **assembler** une réponse à partir de plusieurs services. Certains savent fusionner deux réponses simples, mais assembler un écran demande du code propre à l'application : ce travail-là revient au BFF.

> 💡 **Remarque.** Cette passerelle gère le trafic qui **entre**. Le trafic **d'un service à l'autre** (chiffrement, nouvelles tentatives) relève d'autre chose, un maillage de services (*service mesh*) comme Istio ou Linkerd.

## Le BFF en REST ou en GraphQL

Un BFF, le serveur qui assemble les réponses d'une application, s'écrit le plus souvent comme une API REST. Il peut aussi être un serveur **GraphQL**, et un BFF REST et un serveur GraphQL peuvent vivre côte à côte.

```scene
lesson: assets/entree.scene.json
step: graphql
```

Avec **GraphQL**, l'API a un **schéma** (la liste des types et des champs qu'on peut demander), et l'application cliente écrit une requête qui décrit **exactement les champs** qu'elle veut : un serveur GraphQL assemble donc la réponse comme le ferait un BFF. Et comme chaque application choisit ses champs, un seul serveur GraphQL peut remplacer plusieurs BFF REST, un par application. GraphQL ne change pas l'architecture : derrière la même passerelle, l'appli passager parle GraphQL et les partenaires gardent leur API REST.

> 💡 **Remarque.** GraphQL a ses coûts : les requêtes passent en général par une seule adresse en `POST`, donc le cache HTTP ordinaire, qui se règle par adresse, sert peu ; et une requête peut demander beaucoup de données imbriquées, donc il faut limiter sa profondeur ou son coût, pas seulement compter les appels.

## La fédération GraphQL

Quand un seul serveur GraphQL sert toutes les applications clientes, son **schéma** (la liste des champs qu'on peut demander) est tenu par une seule équipe. Quand les services se multiplient, chaque changement doit attendre que cette équipe ait le temps de le faire.

```scene
lesson: assets/entree.scene.json
step: federation
```

Avec la **fédération**, chaque service publie **sa part** du schéma, un **sous-graphe**, et son équipe la fait évoluer seule. Un **routeur** GraphQL (Apollo Router, Cosmo…) les assemble en un schéma unique et envoie à chaque service la partie de la requête qui le concerne. La passerelle d'entrée est placée **devant** le routeur, pour les clés et les quotas. Le routeur est un programme de plus à faire tourner : la fédération se justifie quand plusieurs équipes font évoluer le schéma.

## Quand s'en passer

Une passerelle et des BFF, ce sont des programmes de plus à déployer, à surveiller et à faire tenir. Parfois, on peut s'en passer.

```scene
lesson: assets/entree.scene.json
step: sans
```

Une seule application cliente et une seule API : un BFF n'aurait **rien à assembler**. Pas de partenaires, pas de quotas : une passerelle d'API n'apporte rien qu'un **reverse proxy** (TLS, routage) ne fasse déjà. On ajoute une couche le jour où un **besoin** la justifie : une deuxième application cliente, qui attend d'autres données, justifie un BFF, des clés et des quotas justifient une passerelle.

> ⚠️ **Si vous ajoutez une couche**, chaque requête fait un **saut réseau** de plus, donc un peu de latence. Et la passerelle devient le **point unique de panne** de tout le système : elle se déploie en plusieurs exemplaires ([Rester en service](https://byte-layers.com/fr/bits/high-availability)).

## À vous : quelle entrée pour chaque situation ?

Pour chaque situation, choisissez ce qu'il faut placer à l'entrée du système.

```quiz
title: "Quelle entrée ?"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Une application web, une seule API, aucun partenaire."
    answers:
      - "Le site appelle l'API directement, derrière un reverse proxy"
      - "Une passerelle d'entrée et un BFF"
      - "Un routeur GraphQL fédéré"
    correct: 1
    explanation: "Rien à assembler, aucune règle d'API à appliquer : une couche de plus ne coûterait que du travail."
  - prompt: "Vous ouvrez votre API à vingt partenaires, chacun avec sa clé et son quota."
    answers:
      - "Vérifier la clé dans chaque service"
      - "Une passerelle d'entrée qui vérifie les clés et compte les quotas"
      - "Un BFF par partenaire"
    correct: 2
    explanation: "Clés et quotas sont des règles communes, les mêmes pour tous : le travail d'une passerelle, écrit une fois."
  - prompt: "L'appli mobile fait cinq appels pour afficher un écran, sur un réseau lent."
    answers:
      - "Augmenter le quota de l'appli"
      - "Un BFF mobile, en REST ou en GraphQL, qui assemble l'écran en une réponse"
      - "Ajouter des modules à la passerelle"
    correct: 2
    explanation: "Assembler demande du code propre à cet écran : c'est le rôle du BFF, pas de la passerelle."
```

> 📖 [Pattern : API Gateway (microservices.io, en anglais)](https://microservices.io/patterns/apigateway.html) · [Backends for Frontends (Sam Newman, en anglais)](https://samnewman.io/patterns/architectural/bff/) · [Apprendre GraphQL (graphql.org, en anglais)](https://graphql.org/learn/) · [La fédération GraphQL (Apollo, en anglais)](https://www.apollographql.com/docs/graphos/schema-design/federated-schemas/federation) · [Qu'est-ce qu'un service mesh ? (Istio, en anglais)](https://istio.io/latest/about/service-mesh/)

## Quatre questions pour vérifier ce que vous avez retenu

```quiz
title: "L'entrée des micro-services"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Quelles sont les deux natures de besoins à l'entrée ?"
    answers:
      - "Les besoins communs à toutes les applications clientes, et ceux propres à une application"
      - "Les besoins en lecture, et ceux en écriture"
      - "Les besoins du web, et ceux du mobile"
    correct: 1
    explanation: "Clés, quotas, TLS valent pour tous ; assembler un écran ne vaut que pour une application."
  - prompt: "Que fait une passerelle d'entrée, et que ne fait-elle pas ?"
    answers:
      - "Elle applique les règles communes ; elle n'assemble pas les réponses d'une application"
      - "Elle assemble les réponses ; elle ne vérifie pas les clés"
      - "Elle remplace les services"
    correct: 1
    explanation: "Elle se configure par modules (clés, quotas, routage) ; l'assemblage demande du code, celui du BFF."
  - prompt: "Un serveur GraphQL devant les services, c'est :"
    answers:
      - "Une autre architecture, incompatible avec une passerelle"
      - "Une manière d'écrire un BFF, qui peut vivre derrière la passerelle à côté d'une API REST"
      - "Un remplaçant de TLS"
    correct: 2
    explanation: "GraphQL fait le travail d'un BFF ; la passerelle garde les règles communes devant lui."
  - prompt: "Qu'apporte la fédération GraphQL ?"
    answers:
      - "Chaque service publie sa part du schéma, et un routeur les réunit en un seul"
      - "Elle chiffre le trafic entre les services"
      - "Elle supprime le besoin d'une passerelle d'entrée"
    correct: 1
    explanation: "Les sous-graphes restent chez leurs services ; le routeur présente un schéma unique aux applications clientes."
```

## Récap

- À l'entrée, deux natures de besoins : **communs à toutes les applications** (TLS, identité, clés, quotas) et **propres à une application cliente** (assembler un écran).
- La **passerelle d'entrée** (*edge gateway*) applique les règles communes, une fois : un **outil qu'on configure** (Kong, APISIX, Traefik, la passerelle d'un cloud).
- Le **BFF** assemble pour une application : du **code propre à l'application**, écrit par l'équipe de cette application.
- Le BFF peut être en **REST** ou en **GraphQL** ; la **fédération** réunit les schémas des services derrière un routeur. Les deux vivent derrière la même passerelle.
- Une couche de plus se justifie par un **besoin**, pas par principe.

Pour aller plus loin : les autres pièces placées devant les services (annuaire, micro-frontends) dans [Passerelle d'API, BFF et micro-frontends](https://byte-layers.com/fr/bits/api-gateway-bff-microfrontends) ; GraphQL comme protocole dans [Les protocoles entre programmes](https://byte-layers.com/fr/bits/communication-protocols) ; et une passerelle Kong devant un BFF NestJS, construite pas à pas, dans le lab [Micro-services avec NestJS](https://byte-layers.com/fr/labs/hopla-microservices).

```ack
J'ai compris
```
