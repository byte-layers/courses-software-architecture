---
title: "REST, BFF, GraphQL : une page, combien de requêtes ?"
description: "Une même page, « Mon compte » dans une boutique en ligne, remplie en REST, avec un BFF (Backend For Frontend), puis en GraphQL : les requêtes, les réponses, et ce que chaque solution demande d'écrire côté serveur."
tags:
  - bit
  - architecture
  - api
  - graphql
difficulty: beginner
duration: 14
requires: "0.8.0"
contract:
  goal: "Comparer, sur une même page, ce que le client demande et reçoit en REST, avec un BFF et en GraphQL, et dire ce que chaque solution oblige à écrire côté serveur."
  level: beginner
  profile: [learner, professional]
  knows: ["une requête HTTP et sa réponse en JSON", "une API REST : ressources et verbes (bit communication-protocols)"]
  subject: ["sur-chargement et sous-chargement (over-fetching, under-fetching)", "BFF (Backend For Frontend)", "requête GraphQL", "schéma GraphQL", "resolver"]
  source: "lake/bronze/local/2026-12-18-gateway-graphql-schemas/rest-bff-graphql.png"
  source_use: inspire
  source_reason: "L'exemple « un utilisateur et ses commandes » et la comparaison en trois temps de Boris sont gardés ; le schéma est de ByteByteGo, donc redessiné."
  validated_by: boris
  validated_on: 2026-12-18
---

Une page web affiche souvent des données qui viennent de plusieurs services. Comment les obtenir ? Vous verrez trois façons de faire : appeler chaque service en **REST**, passer par un **BFF** (*Backend For Frontend*, un serveur écrit pour une application), ou envoyer une requête **GraphQL**, qui liste les champs voulus. L'exemple suivi : la page « Mon compte » d'une boutique en ligne, où Bob retrouve son nom et ses commandes.

**Prérequis** : une requête HTTP et sa réponse en JSON ([Le web : une adresse, une requête, une page](https://byte-layers.com/fr/bits/web-request-response)), et une API REST, ses ressources et ses verbes ([Les protocoles entre programmes](https://byte-layers.com/fr/bits/communication-protocols)).

# Une page, plusieurs services

## L'exemple : la page « Mon compte » d'une boutique en ligne

Bob ouvre la page « Mon compte » d'une boutique en ligne. Il y voit **son nom** et **ses commandes** : un clavier à 100 €, une souris à 25 €.

```scene
lesson: assets/account.scene.json
step: page
```

Côté serveur, la boutique est découpée en services. Le nom de Bob vient du **service utilisateurs**, ses commandes viennent du **service commandes** : la page a donc besoin de ces deux services. Combien de requêtes doit-elle faire, et quels champs reçoit-elle ? La réponse change selon qu'on choisit REST, un BFF ou GraphQL.

## En REST : une requête par ressource

Pour remplir la page « Mon compte » en REST, le navigateur demande Bob au service utilisateurs, et ses commandes au service commandes.

```scene
lesson: assets/account.scene.json
step: rest
```

Voici les deux requêtes et leurs réponses :

```text
GET /users/123
{ "id": 123, "name": "Bob",
  "email": "bob@example.com",
  "address": "12 rue des Lilas" }

GET /users/123/orders
[ { "id": 456,
    "product": "Clavier",
    "price": 100,
    "status": "livrée" },
  { "id": 457,
    "product": "Souris",
    "price": 25,
    "status": "expédiée" } ]
```

Avec cette API, il faut **deux requêtes**, car aucune réponse ne contient à elle seule tout ce que la page affiche : c'est l'*under-fetching*. Et les réponses contiennent des champs que la page n'affiche pas, comme l'adresse : c'est l'*over-fetching*. Sur un réseau mobile lent, chaque requête et chaque champ en trop retardent l'affichage de la page.

## Avec un BFF : une requête, un endpoint écrit pour la page

Un **BFF** (*Backend For Frontend*) est un serveur écrit pour une application, ici le site de la boutique. Pour la page « Mon compte », le navigateur n'appelle plus qu'un **endpoint** de ce BFF, c'est-à-dire une adresse de son API.

```scene
lesson: assets/account.scene.json
step: bff
```

La page fait **une seule requête**. Le BFF appelle le service utilisateurs et le service commandes, qui envoient aussi des champs inutiles pour cette page, comme l'adresse ou le statut. Sur huit champs différents (quatre par utilisateur, quatre par commande), il en **garde trois** et **assemble** la réponse :

```text
GET /account/123
{ "name": "Bob",
  "orders": [ { "product": "Clavier", "price": 100 }, { "product": "Souris", "price": 25 } ] }
```

Le tri et l'assemblage se font maintenant sur le serveur, et plus dans le navigateur, qui ne reçoit que les champs utiles. En échange, il faut écrire et faire tourner le BFF, et y ajouter ou modifier un endpoint quand une page a besoin d'autres données.

## En GraphQL : la page écrit les champs qu'elle veut

Avec **GraphQL**, la page « Mon compte » envoie la liste des champs qu'elle veut : le nom de Bob, le produit et le prix de ses commandes.

```scene
lesson: assets/account.scene.json
step: graphql
```

La requête part en `POST` vers une adresse unique, en général `/graphql` :

```graphql
query {
  user(id: 123) {
    name
    orders { product price }
  }
}
```

Sous la clé `data`, la réponse a **la même forme que la requête**, avec ces champs et rien d'autre :

```json
{ "data": { "user": { "name": "Bob",
  "orders": [ { "product": "Clavier", "price": 100 }, { "product": "Souris", "price": 25 } ] } } }
```

## Derrière la requête GraphQL : un schéma et des resolvers

Avec GraphQL, on ne crée pas un endpoint pour chaque page du site. Mais l'équipe du serveur doit écrire ce qu'on peut demander au serveur, et comment le serveur trouve les données.

```scene
lesson: assets/account.scene.json
step: resolvers
```

Le **schéma** est la liste de ce qu'on peut demander, avec le type de chaque champ. Le `!` veut dire « obligatoire », les crochets `[ ]` une liste :

```graphql
type Query { user(id: ID!): User }
type User  { id: ID!  name: String!  orders: [Order!]! }
type Order { product: String!  price: Float!  status: String! }
```

Les **resolvers** sont les fonctions qui vont chercher les données. Ici, en JavaScript, un pour l'utilisateur et un pour ses commandes. Ils ne s'appellent pas entre eux : le serveur appelle `user`, puis passe l'utilisateur trouvé à `orders`. `args` contient les valeurs écrites dans la requête, ici `id`, et `getJson` appelle un service et lit sa réponse :

```js
const resolvers = {
  Query: { user: (parent, args) => getJson(`/users/${args.id}`) },
  User: { orders: (user) => getJson(`/users/${user.id}/orders`) },
};
```

Le nom, le produit ou le prix n'ont pas de resolver écrit : le serveur les lit dans l'objet déjà trouvé. Et il n'appelle que les resolvers des champs demandés : une page qui ne demande que le nom ne déclenche pas d'appel au service commandes.

## La page change : qui doit modifier quoi ?

La boutique veut afficher le **statut** de chaque commande, « livrée » ou « expédiée », sur la page « Mon compte ». Le service commandes l'envoie déjà. En REST, la page le reçoit donc ; avec un BFF ou GraphQL, pas encore.

```scene
lesson: assets/account.scene.json
step: change
```

Dans les deux cas, la page change : elle affiche le statut. La différence est **côté serveur**. Avec le **BFF**, il faut le modifier, car il n'envoyait pas le statut. Avec **GraphQL**, rien ne change, car `status` est déjà dans le schéma : la page l'ajoute seulement à sa requête.

```graphql
orders { product price status }
```

> ⚠️ **Si le champ n'est pas dans le schéma**, comme un numéro de suivi, il faut aussi modifier le serveur GraphQL : ajouter le champ au schéma, et parfois écrire un resolver.

## REST, BFF ou GraphQL : lequel choisir ?

Pour choisir entre REST, un BFF et GraphQL, on regarde combien de données une page assemble, et combien d'applications différentes appellent les services. Ce tableau reprend la page « Mon compte » :

| | REST | BFF | GraphQL |
|---|---|---|---|
| **Requêtes du navigateur** | 2 | 1 | 1 |
| **Champs reçus** | tous ceux de la ressource | ceux choisis par le BFF | ceux demandés par la page |
| **À écrire côté serveur** | rien de plus que les services | un serveur, et un endpoint par besoin | un serveur, un schéma et des resolvers |
| **Si la page veut un champ de plus** | on modifie la page, si la ressource contient le champ | on modifie la page, et le BFF s'il n'envoie pas le champ | on modifie la page, si le champ est dans le schéma |
| **Garder une réponse en cache** (la réutiliser sans refaire la requête) | simple : une adresse par ressource | simple : une adresse par endpoint | plus difficile : une seule adresse, en général en `POST` |
| **À surveiller** | le nombre de requêtes | un serveur de plus par application | les requêtes trop lourdes, à limiter |
| **Quand le choisir** | quelques pages simples | des pages qui assemblent beaucoup, pour une ou deux applications | plusieurs applications qui veulent chacune des champs différents |

Rien n'oblige à n'en garder qu'un : un site peut utiliser GraphQL pendant que des partenaires appellent une API REST. Que choisiriez-vous dans ces trois situations ?

```quiz
title: "Lequel choisir ?"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Un petit site affiche une liste d'articles, puis un article. Une seule API lui donne les deux."
    answers:
      - "REST, sans rien ajouter"
      - "Un BFF"
      - "GraphQL"
    correct: 1
    explanation: "Chaque page correspond à une ressource : il n'y a rien à assembler."
  - prompt: "L'application mobile d'une banque ouvre sur un écran qui réunit cinq services. C'est la seule application de la banque."
    answers:
      - "REST : cinq requêtes depuis le téléphone"
      - "Un BFF, qui assemble l'écran en une réponse"
      - "Réunir les cinq services en un seul"
    correct: 2
    explanation: "Une seule application, beaucoup à assembler : un endpoint écrit pour cet écran évite cinq allers-retours sur un réseau mobile."
  - prompt: "Un site, une application mobile et une montre affichent les mêmes produits, chacun avec des champs différents, qui changent souvent."
    answers:
      - "REST : tout le monde reçoit tous les champs"
      - "Un nouvel endpoint à chaque changement"
      - "GraphQL : chaque application demande ses champs"
    correct: 3
    explanation: "Chaque application écrit sa propre requête sur le même schéma. Un BFF par application marcherait aussi, mais il faudrait en écrire trois et les modifier à chaque changement."
```

## Quatre questions pour vérifier ce que vous avez retenu

```quiz
title: "REST, BFF, GraphQL"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "En REST, la page « Mon compte » reçoit l'adresse de Bob, qu'elle n'affiche pas. Comment cela s'appelle-t-il ?"
    answers:
      - "L'over-fetching"
      - "L'under-fetching"
      - "Un resolver"
    correct: 1
    explanation: "Over-fetching : recevoir plus que le nécessaire. Under-fetching : ne pas recevoir assez en une réponse, et devoir redemander."
  - prompt: "Avec un BFF, qui appelle le service utilisateurs et le service commandes ?"
    answers:
      - "Le navigateur"
      - "Le BFF"
      - "Personne : les données sont copiées dans la page"
    correct: 2
    explanation: "Le navigateur fait une requête au BFF, qui appelle les deux services et assemble la réponse."
  - prompt: "Qu'est-ce qui décide des champs présents dans une réponse GraphQL ?"
    answers:
      - "L'adresse appelée"
      - "La requête envoyée par la page"
      - "Le service commandes"
    correct: 2
    explanation: "La page écrit les champs qu'elle veut, parmi ceux du schéma, et la réponse a la même forme que la requête."
  - prompt: "Que faut-il écrire côté serveur pour GraphQL ?"
    answers:
      - "Rien : GraphQL lit les services tout seul"
      - "Un endpoint par page"
      - "Un schéma, et des resolvers qui vont chercher les données"
    correct: 3
    explanation: "Le schéma dit ce qu'on peut demander, les resolvers disent où trouver chaque donnée."
```

## Récap

- En **REST**, une requête par ressource : simple, mais parfois plusieurs requêtes (*under-fetching*) et des champs inutiles (*over-fetching*).
- Un **BFF** assemble côté serveur : une requête pour la page, un serveur et ses endpoints à écrire et à entretenir.
- En **GraphQL**, la page écrit les **champs** qu'elle veut et reçoit une réponse de la même forme. Un champ de plus, déjà dans le schéma : on ne modifie que la page.
- GraphQL évite un endpoint par page, pas le travail côté serveur : il faut un **schéma** et des **resolvers**.

> 📖 [Écrire une requête GraphQL (graphql.org, en anglais)](https://graphql.org/learn/queries/) · [Le rôle des resolvers (graphql.org, en anglais)](https://graphql.org/learn/execution/) · [GraphQL et HTTP (graphql.org, en anglais)](https://graphql.org/learn/serving-over-http/) · [Backends for Frontends (Sam Newman, en anglais)](https://samnewman.io/patterns/architectural/bff/)

Pour aller plus loin : la place d'un BFF ou d'un serveur GraphQL derrière une passerelle, et le partage d'un schéma entre plusieurs équipes, dans [À l'entrée des micro-services](https://byte-layers.com/fr/bits/edge-gateway-bff-graphql).

```ack
J'ai compris
```
