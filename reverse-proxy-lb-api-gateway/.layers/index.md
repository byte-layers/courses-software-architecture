---
title: "Reverse proxy, load balancer, API gateway : qui fait quoi ?"
description: "Trois rôles devant des serveurs : le reverse proxy reçoit les requêtes à leur place, le répartiteur de charge les distribue entre des copies, la passerelle d'API applique des règles d'accès. Ce que chacun résout, et les outils qui en cumulent plusieurs."
tags:
  - bit
  - architecture
  - network
  - api
difficulty: beginner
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
