---
id: task-3
title: Binários de release para x64 e ARM64
status: To Do
assignee: []
created_date: '2026-11-27 18:45'
labels: [rust, release]
dependencies: []
priority: medium
child_of: task-2
related_to: []
SP-spec: ''
SP-plans: []
---

## Description

Why: o plugin `task-trail` vai oferecer a instalação do Task Viewer baixando um binário pronto, em
vez de levar o binário dentro do plugin (o que incharia o histórico do marketplace e entregaria
todas as plataformas a cada usuário). Para isso, cada versão do viewer precisa ser publicada nas
Releases deste repositório, com binários para no mínimo x64 e ARM64, gerados automaticamente.

Open: quais sistemas entram além do Linux (macOS, Windows)?
Open: como o plugin descobre a versão e confere a integridade do binário baixado (checksums).

## Acceptance Criteria

- [ ] #1 Publicar uma nova versão gera automaticamente uma Release com binários x64 e ARM64 para cada sistema suportado
- [ ] #2 Cada binário vem acompanhado de um checksum publicado na mesma Release
- [ ] #3 Os binários ARM64 foram executados de verdade numa máquina ou runner ARM64, não só compilados
- [ ] #4 O README diz como baixar e instalar o binário de cada plataforma

## Implementation Steps

TBD — needs analysis
