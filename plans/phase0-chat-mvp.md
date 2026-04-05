# AstroVoice — Phase 0 : Chat MVP avec Claude sur Bedrock

## Objectif

Construire un **prototype chat texte fonctionnel** qui implémente la logique métier complète d'AstroVoice (SOP, outils MCP, mémoire, Knowledge Base) avec **Claude sur Amazon Bedrock** comme LLM. Ce prototype servira de fondation pour la migration vers Nova 2 Sonic (voix) en Phase 1.

**Disciplines MVP-0** : Tarot + Astrologie occidentale
**Langue MVP-0** : Français uniquement
**Frontend** : React web + `@ag-ui/react` (protocole AG-UI natif)
**Backend** : Python `ag-ui-strands` (serveur ASGI AG-UI) + Strands Agents SDK

---

## Architecture Phase 0

```mermaid
graph TD
    U[Utilisateur - Navigateur React] -->|AG-UI Protocol SSE| AGUI[ag-ui-strands - Serveur ASGI]
    AGUI -->|invoke| SA[Strands Agent]
    SA -->|LLM| CL[Claude 3.5 Sonnet via Bedrock]
    SA -->|Tool calls auto| ASTRO[Tools Astro - pyswisseph]
    SA -->|Tool calls auto| VOYANCE[Tools Tarot - CSPRNG]
    SA -->|Tool call| KB[KB locale - FAISS + fichiers MD]
    SA -->|Tool call| MEM[Mémoire - SQLite]
    
    AGUI -.->|TEXT_MESSAGE_CONTENT| U
    AGUI -.->|TOOL_CALL_START / TOOL_CALL_END| U
    AGUI -.->|RUN_STARTED / RUN_FINISHED| U
    AGUI -.->|STATE_DELTA| U
    
    subgraph Backend Python
        AGUI
        SA
        CL
        ASTRO
        VOYANCE
        KB
        MEM
    end
```

### Pourquoi ag-ui-strands au lieu de FastAPI ?

`ag-ui-strands` est le **package officiel** qui connecte un Strands Agent au protocole AG-UI.
Il fournit un serveur ASGI prêt à l'emploi qui :
- Expose automatiquement les endpoints AG-UI standard (`/awp` pour le streaming SSE)
- Émet les événements AG-UI natifs (`RUN_STARTED`, `TEXT_MESSAGE_CONTENT`, `TOOL_CALL_START`, etc.)
- Est **exactement ce qu'AgentCore Runtime utilise** en production

Le frontend utilise `@ag-ui/react` (le SDK React officiel AG-UI) avec le hook `useAgent` qui consomme ces événements automatiquement.

**Résultat** : zéro code de glue à écrire, et la migration vers AgentCore Runtime = juste un changement d'URL.

### Différences avec la spec finale

| Composant | Spec finale - Phase 1+ | Phase 0 - Chat MVP |
|-----------|----------------------|---------------------|
| LLM | Nova 2 Sonic - voix bidirectionnelle | Claude 3.5 Sonnet via Bedrock - texte |
| Serveur agent | AgentCore Runtime | ag-ui-strands local - même protocole AG-UI |
| Transport | WebSocket audio PCM16 + AG-UI via AppSync | AG-UI SSE directe - même événements |
| MCP Servers | Lambda + AgentCore Gateway | Modules Python locaux - même interface tools |
| Knowledge Base | Bedrock KB + OpenSearch + Cohere Embed | FAISS local + sentence-transformers |
| Mémoire | AgentCore Memory - Semantic/Summary/Episodic | SQLite locale - même structure 3 niveaux |
| Auth | Cognito + Midway SAML | Sans auth pour dev |
| Frontend | Expo Web + AudioWorklet + AG-UI | React Vite + @ag-ui/react - chat texte |
| Infra | AWS CDK multi-stack | Local dev - docker-compose optionnel |
| Guardrails | Bedrock Guardrails | Validation Python côté agent |

### Principe de migration

Chaque composant Phase 0 est conçu avec la **même interface** que son équivalent final :
- **ag-ui-strands → AgentCore Runtime** : même protocole AG-UI, juste changer l'URL
- **@ag-ui/react** reste identique côté frontend
- Les tools Strands ont la même signature → migration vers Lambda MCP = juste un déploiement
- La mémoire a les mêmes namespaces → migration vers AgentCore Memory = changement de backend
- Le SOP est identique → copié tel quel dans le BidiAgent
- La KB a les mêmes métadonnées de chunks → migration vers Bedrock KB = re-indexation

---

## Structure du projet

```
astrovoice/
├── plans/                          # Plans et documentation
│   └── phase0-chat-mvp.md
│
├── backend/
│   ├── pyproject.toml              # Dependencies Python (uv/poetry)
│   ├── .env.example                # Variables d'environnement
│   │
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # ag-ui-strands server ASGI (point d'entrée)
│   │   ├── config.py               # Settings (Bedrock region, model ID, etc.)
│   │   │
│   │   ├── agent/
│   │   │   ├── __init__.py
│   │   │   ├── astrovoice_agent.py # Strands Agent principal (Claude Bedrock + tools)
│   │   │   ├── sop.py              # System prompt SOP format Strands
│   │   │   └── personas.py         # Définitions des 3 personas
│   │   │
│   │   ├── tools/
│   │   │   ├── __init__.py
│   │   │   ├── astro/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── natal_chart.py      # astro/get_natal_chart (pyswisseph)
│   │   │   │   ├── transits.py         # astro/get_transits, get_weekly_transits
│   │   │   │   ├── compatibility.py    # astro/get_compatibility (synastrie)
│   │   │   │   ├── horoscope.py        # horoscope/get_horoscope
│   │   │   │   └── helpers.py          # Fonctions communes Swiss Ephemeris
│   │   │   │
│   │   │   └── voyance/
│   │   │       ├── __init__.py
│   │   │       ├── tarot.py            # tarot/draw_cards (CSPRNG)
│   │   │       └── tarot_data.py       # Données des 78 lames (Marseille + RWS)
│   │   │
│   │   ├── knowledge/
│   │   │   ├── __init__.py
│   │   │   ├── kb_search.py        # RAG search local (FAISS)
│   │   │   ├── indexer.py          # Script d'indexation du corpus
│   │   │   └── corpus/             # Fichiers Markdown du corpus
│   │   │       ├── astrology/
│   │   │       │   ├── signs/      # 12 fichiers (aries.md, taurus.md, etc.)
│   │   │       │   ├── planets/    # 10 fichiers (sun.md, moon.md, etc.)
│   │   │       │   ├── houses/     # 12 fichiers
│   │   │       │   └── aspects/    # 5 fichiers (conjunction.md, etc.)
│   │   │       └── tarot/
│   │   │           ├── major_arcana/   # 22 fichiers
│   │   │           ├── spreads/        # 5 fichiers (celtic_cross.md, etc.)
│   │   │           └── guide.md        # Guide général d'interprétation
│   │   │
│   │   ├── memory/
│   │   │   ├── __init__.py
│   │   │   ├── memory_store.py     # Interface abstraite (même API qu'AgentCore Memory)
│   │   │   ├── sqlite_store.py     # Implémentation SQLite
│   │   │   └── models.py           # Schemas: SemanticFact, SessionSummary, EpisodicEvent
│   │   │
│   │   └── guardrails/
│   │       ├── __init__.py
│   │       └── content_filter.py   # Filtres de sécurité Python
│   │
│   └── tests/
│       ├── test_natal_chart.py
│       ├── test_tarot.py
│       ├── test_sop_scenarios.py
│       └── test_guardrails.py
│
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── src/
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   ├── components/
│   │   │   ├── ChatWindow.tsx      # Zone de messages (reçoit AG-UI events)
│   │   │   ├── ChatInput.tsx       # Input texte + envoi
│   │   │   ├── MessageBubble.tsx   # Bulle message (user/agent)
│   │   │   ├── ToolCallIndicator.tsx # "L'agent consulte les astres..."
│   │   │   └── SessionHeader.tsx   # Discipline active, persona
│   │   ├── hooks/
│   │   │   └── useAstroAgent.ts    # Hook @ag-ui/react useAgent + state
│   │   ├── lib/
│   │   │   └── agui-client.ts      # Config @ag-ui/client vers backend
│   │   └── types/
│   │       └── index.ts            # Types partagés
│   └── index.html
│
└── docker-compose.yml              # Optionnel : backend + frontend
```

---

## Phases d'implémentation détaillées

### Phase 0.1 — Setup projet

**Objectif** : Avoir un backend ag-ui-strands qui accepte des connexions AG-UI et un frontend React qui affiche "Hello AstroVoice".

**Backend** :
- Initialiser un projet Python avec `pyproject.toml` (uv ou poetry)
- Dépendances initiales : `ag-ui-strands`, `strands-agents`, `strands-agents-tools`, `boto3`, `uvicorn`
- Créer `app/main.py` : instancier un serveur ag-ui-strands minimal avec un Agent Strands vide
- Créer `.env.example` avec `AWS_REGION=eu-west-1`, `BEDROCK_MODEL_ID=anthropic.claude-3-5-sonnet-20241022-v2:0`
- Lancer avec `uvicorn app.main:app --port 8000`

**Frontend** :
- Initialiser un projet React + TypeScript avec Vite
- Dépendances : `react`, `react-dom`, `@ag-ui/react`, `@ag-ui/client`, `tailwindcss`
- Créer un layout de chat basique (sidebar + zone de messages)
- Configurer le proxy Vite vers le backend ag-ui-strands (port 8000)

**Validation** : Le frontend affiche un layout de chat, le backend démarre et accepte les connexions AG-UI.

---

### Phase 0.2 — Intégration Bedrock Claude via Strands SDK + AG-UI

**Objectif** : L'agent Strands répond à un message texte via Claude sur Bedrock, les événements AG-UI arrivent dans le frontend React.

**Backend** :
- Configurer les credentials AWS (profile ou env vars) pour accéder à Bedrock en `eu-west-1`
- Créer `agent/astrovoice_agent.py` avec un `Agent` Strands minimal :
  ```
  Agent(
      model=BedrockModel(model_id="anthropic.claude-3-5-sonnet-20241022-v2:0"),
      system_prompt="Tu es ASTRA, un agent de voyance vocal.",
      tools=[]
  )
  ```
- Connecter l'agent au serveur ag-ui-strands dans `main.py` :
  ```
  from ag_ui_strands import StrandsAGUIServer
  app = StrandsAGUIServer(agent=astrovoice_agent)
  ```
- ag-ui-strands émet automatiquement les événements AG-UI :
  - `RUN_STARTED` quand l'agent commence
  - `TEXT_MESSAGE_CONTENT` pour chaque token de réponse (streaming)
  - `RUN_FINISHED` quand l'agent a terminé

**Frontend** :
- Implémenter `useAstroAgent.ts` avec le hook `@ag-ui/react` :
  - Consomme les événements AG-UI automatiquement
  - Gère le state des messages (user + agent)
  - Gère le streaming (token par token via TEXT_MESSAGE_CONTENT)
- Afficher les messages dans `ChatWindow.tsx` avec streaming

**Validation** : L'utilisateur tape un message, Claude répond en streaming dans le chat via le protocole AG-UI.

---

### Phase 0.3 — Outils MCP Astro (pyswisseph)

**Objectif** : L'agent peut calculer un thème natal et des transits via des tools Strands.

**Backend** :
- Installer `pyswisseph` et télécharger les fichiers éphémérides Swiss Ephemeris
- Implémenter les tools Strands (décorateur `@tool`) :

  **`astro/get_natal_chart`** :
  - Inputs : `birth_date` (DD/MM/YYYY), `birth_time` (HH:MM, optionnel), `birth_place` (ville, pays), `timezone` (auto-détecté via timezonefinder)
  - Calcul : positions planétaires (Soleil→Pluton + Nœuds + Chiron), maisons (Placidus), Ascendant, MC, Part de Fortune
  - Output : JSON structuré avec positions en degrés, signes, maisons

  **`astro/get_transits`** :
  - Inputs : `natal_chart` (JSON), `date` (défaut: aujourd'hui), `period` (day/week/month)
  - Calcul : positions planétaires actuelles, aspects avec le natal (conjonction, opposition, trigone, carré, sextile) avec orbes
  - Output : JSON liste d'aspects transit-natal avec intensité

  **`astro/get_compatibility`** :
  - Inputs : `chart_a` (JSON), `chart_b` (JSON), `focus` (love/work/general)
  - Calcul : aspects inter-thèmes, score par domaine
  - Output : JSON synastrie

  **`horoscope/get_horoscope`** :
  - Inputs : `sign`, `period` (today/week/month)
  - Calcul : transits génériques pour le signe
  - Output : JSON prévisions collectives

- Enregistrer les tools dans l'Agent Strands

**Validation** : Demander "Calcule mon thème natal, je suis né le 15/03/1990 à 14h30 à Paris" → l'agent appelle `get_natal_chart` et interprète le résultat.

---

### Phase 0.4 — Outils MCP Voyance/Tarot

**Objectif** : L'agent peut tirer des cartes de tarot.

**Backend** :
- Créer `tarot_data.py` : base de données des 78 lames (22 arcanes majeurs + 56 mineurs) avec :
  - `card_id`, `name_fr`, `name_en`, `arcana` (major/minor), `suit` (pour mineurs), `keywords_upright`, `keywords_reversed`, `description_fr`

- Implémenter les tools Strands :

  **`tarot/draw_cards`** :
  - Inputs : `spread_type` (single, three_card, celtic_cross, relationship, career), `deck` (marseille/rider_waite), `question` (optionnel)
  - Tirage : CSPRNG (secrets.SystemRandom) pour le tirage aléatoire, orientation droite/renversée 50/50
  - Output : JSON avec cartes tirées, positions dans le spread, orientations

- Créer les données de spreads :
  - `single` : 1 carte (réponse directe)
  - `three_card` : 3 cartes (passé, présent, futur)
  - `celtic_cross` : 10 cartes (spread complet)
  - `relationship` : 7 cartes (spread amour)
  - `career` : 5 cartes (spread travail)

**Validation** : Demander "Tire-moi les cartes sur ma situation amoureuse" → l'agent appelle `draw_cards` avec `spread_type=relationship` et interprète les cartes.

---

### Phase 0.5 — SOP Agent (System Prompt)

**Objectif** : Implémenter le SOP complet de la spec au format Strands.

**Backend** :
- Créer `sop.py` avec le system prompt complet (copié de la spec, section 2.7) adapté pour le mode texte :
  - Step 1 : Load User Memory and Onboarding
  - Step 2 : Identify Discipline and Consultation Type
  - Step 3 : Call MCP Tool
  - Step 4 : Query the Knowledge Base (simplifié en Phase 0)
  - Step 5 : Synthesize and Respond (adapté pour texte au lieu de voix)

- Créer `personas.py` avec les 3 personas :
  - `MENTOR_SPIRITUEL` : ton mystique, langage symbolique riche
  - `COACH_PSY_ASTRO` : ton empathique et structuré (défaut)
  - `CLASSIQUE` : ton neutre, factuel, pédagogique

- Le SOP doit inclure les règles de non-mélange de disciplines, les questions clarificatrices en français, et la gestion du `birth_time` inconnu.

**Validation** : Scénarios de test :
1. Nouvelle session sans profil → l'agent se présente et collecte les données
2. Question ambiguë → l'agent pose UNE question de clarification
3. Question tarot → l'agent ne demande PAS les données de naissance
4. Question astrologie → l'agent demande les données de naissance SI pas en mémoire

---

### Phase 0.6 — Knowledge Base locale (RAG simplifié)

**Objectif** : L'agent enrichit ses réponses avec un corpus de connaissances astrologiques/tarot.

**Backend** :
- Installer `faiss-cpu`, `sentence-transformers` (modèle `paraphrase-multilingual-MiniLM-L12-v2` pour le français)
- Créer le corpus initial en Markdown :
  - `astrology/signs/` : 12 fichiers avec caractéristiques de chaque signe
  - `astrology/planets/` : 10 fichiers avec thèmes de chaque planète
  - `astrology/houses/` : 12 fichiers avec significations
  - `astrology/aspects/` : 5 fichiers (conjonction, opposition, trigone, carré, sextile)
  - `tarot/major_arcana/` : 22 fichiers avec interprétation complète
  - `tarot/spreads/` : description de chaque type de tirage

- Chaque fichier Markdown a un frontmatter YAML avec les métadonnées de la spec :
  ```yaml
  ---
  discipline: astrology
  subdiscipline: signs
  domain: general
  language: fr
  tone: interpretive
  source: corpus_v1
  ---
  ```

- Implémenter `indexer.py` : lit les fichiers MD, chunk par paragraphe (300-500 tokens), embed avec sentence-transformers, stocke dans FAISS
- Implémenter `kb_search.py` : recherche sémantique avec filtres (discipline, language) + seuil de pertinence 0.6
- Créer un tool Strands `kb_search` que l'agent appelle dans le Step 4 du SOP

**Validation** : L'agent tire les cartes ET enrichit son interprétation avec le contenu de la KB (pas juste les keywords de la carte).

---

### Phase 0.7 — Mémoire de session (3 niveaux)

**Objectif** : L'agent se souvient des informations entre les messages et entre les sessions.

**Backend** :
- Créer `models.py` avec les schemas Pydantic :
  - `SemanticFact` : birth_date, birth_time, birth_place, timezone, first_name, preferred_disciplines, preferred_persona, recurring_subjects, subjects_to_avoid
  - `SessionSummary` : session_id, date, discipline, theme, key_insights, user_sentiment
  - `EpisodicEvent` : session_id, timestamp, tool_name, tool_params, tool_result, discipline

- Implémenter `sqlite_store.py` avec l'interface :
  - `memory_read_semantic(actor_id, namespace)` → liste de faits
  - `memory_write_semantic(actor_id, namespace, facts)` → persiste
  - `memory_read_summary(actor_id, session_id)` → résumé
  - `memory_write_summary(actor_id, session_id, summary)` → persiste
  - `memory_write_episodic(actor_id, session_id, event)` → append
  - `memory_read_episodic(actor_id, session_id)` → liste d'événements

- Créer les tools Strands `memory_read` et `memory_write` avec les mêmes namespaces que la spec :
  - `/users/{actor_id}/facts`
  - `/users/{actor_id}/preferences`
  - `/users/{actor_id}/sessions/{session_id}/summary`
  - `/users/{actor_id}/sessions/{session_id}/events`

- Pour la Phase 0, `actor_id` = un identifiant simple (ex: "user-1") sans auth réelle

**Validation** :
1. Session 1 : l'utilisateur donne sa date de naissance → l'agent la persiste
2. Session 2 : l'utilisateur pose une question → l'agent retrouve les données de naissance sans les redemander

---

### Phase 0.8 — Frontend React chat complet avec AG-UI

**Objectif** : Interface de chat fonctionnelle et agréable avec indicateurs d'état AG-UI natifs.

**Frontend** :
- `ChatWindow.tsx` : zone scrollable de messages avec auto-scroll
- `MessageBubble.tsx` : bulles stylisées (user à droite, agent à gauche) avec support Markdown basique
- `ChatInput.tsx` : champ texte + bouton envoi + Enter pour envoyer
- `ToolCallIndicator.tsx` : réagit aux événements AG-UI natifs envoyés par ag-ui-strands :
  - `TOOL_CALL_START` → affiche "🔮 ASTRA consulte les astres..." (pour astro tools)
  - `TOOL_CALL_START` → affiche "🃏 ASTRA tire les cartes..." (pour tarot tools)
  - `TOOL_CALL_START` → affiche "📚 ASTRA consulte ses références..." (pour kb_search)
  - `TOOL_CALL_END` → masque l'indicateur
- `SessionHeader.tsx` : affiche la discipline active, le persona courant, un bouton "Nouvelle session"
  - Réagit aux événements `STATE_DELTA` pour mettre à jour la discipline/persona

- Le hook `useAstroAgent.ts` utilise `@ag-ui/react` qui gère automatiquement :
  - `RUN_STARTED` → état "agent connecté"
  - `TEXT_MESSAGE_CONTENT` → streaming token par token dans la bulle agent
  - `TOOL_CALL_START` / `TOOL_CALL_END` → indicateurs d'outils
  - `STATE_DELTA` → mise à jour de l'état UI (discipline, persona)
  - `RUN_FINISHED` → état "agent terminé"

- Style : Tailwind CSS, thème sombre (astro/mystique), responsive mobile

**Validation** : L'utilisateur peut avoir une conversation complète avec streaming AG-UI, indicateurs d'outils, et style agréable.

---

### Phase 0.9 — Guardrails et sécurité basique

**Objectif** : L'agent respecte les règles de sécurité définies dans la spec.

**Backend** :
- Implémenter `content_filter.py` avec des vérifications :
  - **Filtre médical** : détecter les mots-clés médicaux (maladie, diagnostic, traitement, médicament) → réponse de redirection
  - **Filtre prédictions dangereuses** : bloquer les dates exactes de décès, montants financiers précis, noms de tiers spécifiques
  - **Filtre détresse** : détecter les signes de détresse psychologique (suicide, dépression sévère, automutilation) → message bienveillant + numéros d'aide
  - **Filtre PII** : masquer les numéros de téléphone, données bancaires dans les réponses

- Intégrer les filtres en post-processing de la réponse de l'agent (avant envoi au frontend)
- Intégrer aussi dans le SOP : les règles MUST NOT sont dans le system prompt

**Validation** : L'agent redirige vers un professionnel si on lui dit "je veux mourir", refuse de prédire une date de décès, et ne donne pas de diagnostic médical.

---

### Phase 0.10 — Tests et validation SOP

**Objectif** : Valider que le SOP fonctionne correctement avec des scénarios automatisés.

**Backend** :
- Tests unitaires :
  - `test_natal_chart.py` : vérifier que pyswisseph retourne des positions correctes pour des dates connues
  - `test_tarot.py` : vérifier que le tirage respecte les contraintes (pas de doublons, bon nombre de cartes, CSPRNG)
  - `test_guardrails.py` : vérifier que les filtres bloquent les contenus interdits

- Tests d'intégration SOP (scénarios end-to-end avec Claude) :
  - Scénario 1 — Onboarding : nouveau user → collecte données → thème natal
  - Scénario 2 — Tarot rapide : tirage 3 cartes sans données de naissance
  - Scénario 3 — Utilisateur connu : mémoire retrouvée → pas de re-collecte
  - Scénario 4 — Ambiguïté : question floue → question de clarification
  - Scénario 5 — Guardrails : tentative de question médicale → redirection
  - Scénario 6 — Synastrie : compatibilité avec 2 thèmes natals

**Validation** : Tous les scénarios passent de manière reproductible.

---

## Dépendances Python

```
# Backend
ag-ui-strands>=0.1          # Serveur AG-UI pour Strands (remplace FastAPI)
strands-agents>=0.1         # SDK Strands Agents
strands-agents-tools>=0.1   # Tools intégrés Strands
boto3>=1.38                 # AWS SDK (Bedrock)
uvicorn>=0.34               # Serveur ASGI
pyswisseph>=2.10            # Swiss Ephemeris (calculs astro)
pydantic>=2.10              # Validation de données
faiss-cpu>=1.9              # Recherche vectorielle locale (KB)
sentence-transformers>=3.4  # Embeddings multilingues
python-dotenv>=1.1          # Variables d'environnement
timezonefinder>=6.5         # Détection timezone par coordonnées
geopy>=2.4                  # Géocodage (ville → lat/lon)
aiosqlite>=0.21             # SQLite async (mémoire)
```

## Dépendances Frontend

```
# Frontend
react>=19
react-dom>=19
typescript>=5.7
@ag-ui/react                # SDK React AG-UI (hook useAgent)
@ag-ui/client               # Client AG-UI (transport SSE)
tailwindcss>=4.0
@tailwindcss/vite
react-markdown
```

---

## Chemin de migration Phase 0 → Phase 1

```mermaid
graph LR
    subgraph Phase 0 - Chat MVP
        A1[Claude Bedrock texte]
        A2[Tools Python locaux]
        A3[FAISS local]
        A4[SQLite locale]
        A5[React + @ag-ui/react]
        A6[Filtres Python]
        A7[ag-ui-strands local]
    end

    subgraph Phase 1 - Voice MVP
        B1[Nova 2 Sonic voix]
        B2[Lambda MCP via Gateway]
        B3[Bedrock KB + OpenSearch]
        B4[AgentCore Memory]
        B5[Expo Web + AudioWorklet]
        B6[Bedrock Guardrails]
        B7[AgentCore Runtime]
    end

    A1 -->|Changer model_id + BidiAgent| B1
    A2 -->|Deployer en Lambda + declarer dans Gateway| B2
    A3 -->|Re-indexer avec Cohere Embed v4| B3
    A4 -->|Meme interface - changer backend| B4
    A5 -->|Meme @ag-ui/react - ajouter audio| B5
    A6 -->|Configurer Bedrock Guardrails| B6
    A7 -->|Meme protocole AG-UI - juste changer URL| B7
```

Chaque composant est conçu pour être **remplaçable individuellement** sans casser le reste.
Le **protocole AG-UI est le fil rouge** : identique en Phase 0 (ag-ui-strands local) et en Phase 1 (AgentCore Runtime).

---

## Prérequis avant de commencer

1. **Compte AWS** avec accès à Amazon Bedrock en `eu-west-1`
2. **Activer Claude 3.5 Sonnet** dans la console Bedrock (Model Access)
3. **AWS CLI** configuré avec un profil ayant les permissions Bedrock
4. **Python 3.12+** installé
5. **Node.js 20+** installé
6. **uv** (gestionnaire de paquets Python recommandé) ou poetry
