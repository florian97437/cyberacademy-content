# CyberAcademy — Spécification du format de contenu (contrat ChatGPT ↔ CyberAcademy)

Version du format : **1.1** — Date : 2026-10-18
Ce document est le **contrat** entre ChatGPT (auteur des contenus) et CyberAcademy
(le moteur de formation). Il décrit comment produire un « pack pédagogique »
importable, sans dépendre du code du site.

---

## 1. Vue d'ensemble

Un **pack** est un dossier autonome et versionné contenant la totalité du contenu
d'une ou plusieurs semaines. Il est importé en base via une commande unique. Le
même pack peut être **ré-importé** pour mettre à jour une semaine déjà publiée :
grâce aux identifiants stables (voir §4), la progression de l'étudiant et
l'historique des tentatives de quiz sont **préservés**.

La formation complète se construit **progressivement** : chaque semaine est un
pack (ou un lot de semaines) fourni par ChatGPT au fil du temps, et importé sans
perturber les semaines déjà en place.

---

## 2. Structure exacte des fichiers

```
<dossier-du-pack>/
├── manifest.json                # Métadonnées du pack (obligatoire)
├── phases/
│   ├── phase-1.json             # Une phase = une phase du cursus
│   ├── phase-2.json
│   └── ... (phase-N.json)
└── weeks/
    ├── w01/
    │   ├── week.json            # Métadonnées de la semaine (obligatoire)
    │   ├── lessons/
    │   │   ├── w01-l01.md       # Leçon (Markdown long)
    │   │   └── w01-l02.md
    │   ├── labs/
    │   │   └── w01-lab01.md     # TP pratique (Markdown)
    │   ├── exercises/
    │   │   └── w01-ex01.md      # Exercice (Markdown)
    │   └── (autres ressources si besoin)
    └── w02/
        ├── week.json
        └── ...
```

Règles de structure :
- `manifest.json` et, pour chaque semaine, `week.json` sont **obligatoires**.
- Les fichiers `.md` référencés par `week.json` (via les champs `file`) doivent
  exister à l'emplacement indiqué (chemin **relatif au dossier de la semaine**).
- Tout fichier `.json` présent dans `phases/` est importé ; tout sous-dossier de
  `weeks/` contenant un `week.json` est importé.
- Les fichiers non référencés (images, annexes) sont ignorés par l'import ; les
  **images** s'utilisent dans le Markdown via une URL externe (`https://…`) ou
  un chemin absolu servi par le site — voir §5 (illustrations, évolution à venir).

---

## 3. Convention de nommage et identifiants stables

Les identifiants servent à l'**upsert** : ils doivent être **stables dans le
temps**. Si ChatGPT modifie le contenu d'une semaine puis renvoie le pack, les
identifiants doivent être **inchangés** pour que la mise à jour se fasse sans
casser la progression.

| Élément | Champ d'identité | Convention | Exemple |
|---|---|---|---|
| Phase | `slug` | `phase-N` | `phase-1` |
| Semaine | `slug` | `wNN` (2 chiffres, zéro-paddé) | `w01`, `w27` |
| Leçon | `slug` | `wNN-lMM` | `w01-l01` |
| TP | `slug` | `wNN-labMM` | `w01-lab01` |
| Exercice | `slug` | `wNN-exMM` | `w01-ex01` |
| Quiz / Examen | `slug` | `wNN-quiz` / `wNN-exam` | `w01-quiz`, `w01-exam` |
| Question | `key` | `q-` + libellé court, unique dans le quiz | `q-phases-premiere` |

Contraintes techniques (appliquées par la validation, §7) :
- `slug` et `key` : uniquement `[a-z0-9-]` (minuscules, chiffres, tirets), pas
  d'espace, pas d'accent, pas d'underscore.
- `number` d'une semaine : entier positif, **unique** dans tout le cursus (1–52).
- `number` d'une phase : entier positif, unique (1–6).
- La `key` d'une question est **unique au sein de son quiz** (pas besoin d'être
  unique globalement).

---

## 4. Schémas JSON (version 1.1)

Les schémas sont validés par [zod](https://zod.dev) au moment de l'import. Toute
déviation provoque un échec d'import avec message explicite (aucun contenu n'est
écrit en cas d'erreur de validation sur un fichier).

### 4.1 `manifest.json`

```json
{
  "schemaVersion": "1.1",
  "packId": "semaine-01",
  "title": "Semaine 1 — Fondations du pentest",
  "description": "Contenu réel de la semaine 1.",
  "version": "1.0.0",
  "demo": false
}
```

| Champ | Type | Obligatoire | Notes |
|---|---|---|---|
| `schemaVersion` | `"1.0"` ou `"1.1"` | oui | Version du format de ce pack |
| `packId` | string | oui | Identifiant du pack (libre, non utilisé pour l'upsert) |
| `title` | string | oui | Titre du pack |
| `description` | string | non | Description libre |
| `version` | string | non | Version du pack (ex. `1.0.0`) |
| `demo` | boolean | non | `true` si contenu factice de test |

### 4.2 `phases/phase-N.json`

```json
{
  "slug": "phase-1",
  "number": 1,
  "title": "Fondations du pentest professionnel",
  "description": "Semaines 1 à 8 — Méthodologie, cadre juridique, éthique et bases techniques.",
  "published": true
}
```

| Champ | Type | Obligatoire | Notes |
|---|---|---|---|
| `slug` | string | oui | Identifiant stable |
| `number` | int > 0 | oui | Ordre de la phase |
| `title` | string | oui | |
| `description` | string | non | |
| `published` | boolean | non (défaut `false`) | Visibilité de la phase |

Les six phases du cursus (déjà en base) :

| `slug` | `number` | Titre | Semaines |
|---|---|---|---|
| `phase-1` | 1 | Fondations du pentest professionnel | 1–8 |
| `phase-2` | 2 | Pentest Web et API | 9–16 |
| `phase-3` | 3 | Active Directory offensif et défensif | 17–28 |
| `phase-4` | 4 | Systèmes et infrastructures avancés | 29–36 |
| `phase-5` | 5 | Red Team, simulation et détection | 37–44 |
| `phase-6` | 6 | Projet final et préparation à la certification | 45–52 |

### 4.3 `weeks/wNN/week.json`

```json
{
  "schemaVersion": "1.1",
  "slug": "w01",
  "number": 1,
  "phase": "phase-1",
  "title": "Méthodologie et cadre du pentest",
  "summary": "Une phrase de présentation.",
  "durationEstimateMinutes": 600,
  "objectives": ["…", "…"],
  "prerequisites": ["…", "…"],
  "successCriteria": ["…", "…"],
  "externalResources": [
    { "title": "OWASP Testing Guide", "url": "https://owasp.org/…" }
  ],
  "published": true,
  "demo": false,
  "lessons": [
    { "slug": "w01-l01", "title": "…", "order": 1, "durationMinutes": 90, "file": "lessons/w01-l01.md" }
  ],
  "labs": [
    { "slug": "w01-lab01", "title": "…", "order": 1, "objective": "…", "file": "labs/w01-lab01.md" }
  ],
  "exercises": [
    { "slug": "w01-ex01", "title": "…", "order": 1, "lesson": "w01-l01", "file": "exercises/w01-ex01.md" }
  ],
  "quiz": { … }
}
```

| Champ | Type | Obligatoire | Notes |
|---|---|---|---|
| `schemaVersion` | `"1.0"`/`"1.1"` | non (défaut `"1.1"`) | |
| `slug` | string | oui | Identifiant stable (`wNN`) |
| `number` | int > 0 | oui | Numéro de semaine (1–52, unique) |
| `phase` | string | oui | `slug` d'une phase **existante** |
| `title` | string | oui | |
| `summary` | string | non | Résumé court |
| `durationEstimateMinutes` | int > 0 | non | Durée totale estimée |
| `objectives` | string[] | non | Objectifs pédagogiques |
| `prerequisites` | string[] | non | Prérequis |
| `successCriteria` | string[] | non | Critères de réussite |
| `externalResources` | `{title,url}[]` | non | Liens externes (URL valide) |
| `published` | boolean | non (défaut `false`) | **`false` ⇒ « Contenu à venir »** |
| `demo` | boolean | non (défaut `false`) | Badge « Démo » dans l'UI |
| `lessons` | `LessonMeta[]` | non (défaut `[]`) | |
| `labs` | `LabMeta[]` | non (défaut `[]`) | |
| `exercises` | `ExerciseMeta[]` | non (défaut `[]`) | |
| `quiz` | `Quiz` | non | Quiz de fin de semaine (optionnel) |

> **Règle de publication** : une semaine avec `"published": false` est rendue en
> « Contenu à venir » (cadenas). Mettez `published: true` uniquement quand la
> semaine est complète et validée. Les leçons, TP, exercices et quiz héritent de
> l'état `published` de la semaine.

#### `LessonMeta`

```json
{ "slug": "w01-l01", "title": "Les phases d'un pentest", "order": 1, "durationMinutes": 90, "file": "lessons/w01-l01.md" }
```

`slug` (unique), `title`, `order` (int), `durationMinutes` (int > 0, optionnel),
`file` (chemin relatif du Markdown).

#### `LabMeta` (TP)

```json
{
  "slug": "w01-lab01",
  "title": "TP : cartographier un réseau cible",
  "order": 1,
  "objective": "Identifier les hôtes et services exposés.",
  "topology": "Kali → réseau virtuel → cible Debian",
  "vms": ["Kali Linux (attaquant)", "Debian (cible)"],
  "hardware": "8 Go de RAM, 40 Go de disque",
  "expectedResults": "…",
  "troubleshooting": "…",
  "proofs": "…",
  "validationCriteria": "…",
  "file": "labs/w01-lab01.md"
}
```

`slug`, `title`, `order`, `file` obligatoires ; `objective`, `topology`, `vms`
(`string[]`), `hardware`, `expectedResults`, `troubleshooting`, `proofs`,
`validationCriteria` optionnels.

#### `ExerciseMeta`

```json
{ "slug": "w01-ex01", "title": "…", "order": 1, "lesson": "w01-l01", "file": "exercises/w01-ex01.md" }
```

`slug`, `title`, `file` obligatoires ; `order` (int) ; `lesson` (optionnel) =
`slug` d'une leçon de la même semaine pour rattacher l'exercice à cette leçon.
Sans `lesson`, l'exercice est rattaché à la semaine.

### 4.4 `Quiz` (quiz de semaine ou examen)

```json
{
  "slug": "w01-quiz",
  "title": "Quiz de fin de semaine 1",
  "type": "WEEK_QUIZ",
  "passThreshold": 80,
  "questions": [ … ]
}
```

| Champ | Type | Obligatoire | Notes |
|---|---|---|---|
| `slug` | string | oui | Identifiant stable |
| `title` | string | oui | |
| `type` | `"WEEK_QUIZ"` \| `"WEEK_EXAM"` | non (défaut `WEEK_QUIZ`) | `WEEK_EXAM` = examen de fin de semaine |
| `passThreshold` | int 0–100 | non (défaut `80`) | Seuil de réussite en % |
| `questions` | `Question[]` | non (défaut `[]`) | |

#### `Question`

```json
{
  "key": "q-phases-premiere",
  "type": "SINGLE",
  "prompt": "Quelle est la première phase d'un pentest ?",
  "explanation": "La reconnaissance précède toutes les autres phases.",
  "points": 1,
  "options": [
    { "label": "A", "text": "Exploitation", "isCorrect": false },
    { "label": "B", "text": "Reconnaissance", "isCorrect": true }
  ]
}
```

| Champ | Type | Obligatoire | Notes |
|---|---|---|---|
| `key` | string | oui | Identifiant **stable**, unique dans le quiz |
| `type` | `SINGLE` \| `MULTIPLE` \| `TRUE_FALSE` \| `FREE_TEXT` | oui | |
| `prompt` | string | oui | Énoncé |
| `explanation` | string | non (défaut `""`) | **Corrigé privé** (voir §8) |
| `points` | int > 0 | non (défaut `1`) | Barème |
| `rubric` | string | non | **Grille de correction** (questions rédactionnelles) |
| `options` | `AnswerOption[]` | non | `{label, text, isCorrect}` — requis sauf pour `FREE_TEXT` |

Types de questions :
- `SINGLE` : une seule bonne réponse (`options` avec un `isCorrect: true`).
- `MULTIPLE` : plusieurs bonnes réponses (l'étudiant doit cocher **exactement**
  le bon ensemble).
- `TRUE_FALSE` : deux options « Vrai » / « Faux ».
- `FREE_TEXT` : réponse libre. **Jamais corrigé automatiquement** — nécessite la
  grille `rubric` et une validation manuelle (voir §8).

---

## 5. Format Markdown des contenus longs

Les leçons, TP et exercices sont du **Markdown** (CommonMark + GFM) rendu par le
lecteur. Fonctionnalités supportées :

- **Titres** (`#` … `####`), paragraphes, **listes** ordonnées/non ordonnées,
  **tableaux** GFM, **liens**, **texte** gras/italique, **blocs de citation**.
- **Blocs de code** avec coloration syntaxique (langue via la balise `````) :
  `bash`, `python`, `powershell`, `js`, `json`, `yaml`, `sql`, etc. Chaque bloc
  dispose d'un bouton « Copier ».
- **Schémas Mermaid** : bloc de code `` ```mermaid `` rendu en diagramme
  (flowchart, sequenceDiagram, etc.), sécurité `strict`.
- **Encadrés pédagogiques** (syntaxe `:::` — remark-directive) :

| Syntaxe | Type | Usage |
|---|---|---|
| `:::info` | Information | Précision, définition |
| `:::warning` | Avertissement | Attention (légal, sécurité) |
| `:::danger` | Danger | Interdit / illégal / destructif |
| `:::tip` | Astuce | Conseil pratique |
| `:::success` | Succès | Point à retenir, validation |

  Chaque encadré se ferme par `:::`. Exemple :

  ```markdown
  :::warning
  Ne scannez **jamais** un réseau sans autorisation écrite.
  :::
  ```

- **Images** : syntaxe standard `![alt](url)`. Les URL `https://` fonctionnent
  telles quelles. (Le service d'illustrations locales est une évolution à venir,
  voir §10.)

Exemple de structure de leçon recommandée (convention, non imposée) :

```markdown
# Titre de la leçon

## Objectifs pédagogiques
- …

## <Section 1>
… :::info encadrés :::

```bash
commande
```

## <Section 2>
… ```mermaid …

## Points clés à retenir
1. …
```

---

## 6. Exemple complet et fonctionnel

Le dépôt contient un pack de démonstration importable : **`packs/demo/`**. Il est
**purement technique** (contenu factice, `"demo": true`) et sert de modèle de
référence. Arborescence :

```
packs/demo/
├── manifest.json
├── phases/phase-1.json … phase-6.json
└── weeks/
    ├── w01/
    │   ├── week.json               (2 leçons, 1 TP, 1 exercice, 1 quiz à 4 questions)
    │   ├── lessons/w01-l01.md      (tableaux, Mermaid, code, les 5 encadrés)
    │   ├── lessons/w01-l02.md
    │   ├── labs/w01-lab01.md
    │   └── exercises/w01-ex01.md
    └── w02/
        ├── week.json
        └── lessons/w02-l01.md
```

Ce pack illustre **tous** les types d'éléments (leçon, TP, exercice, quiz QCM
unique/multiple, vrai/faux, réponse libre avec barème). À utiliser comme gabarit.

---

## 7. Validation et mise à jour

### Validation (à l'import)
1. `manifest.json` présent et conforme à `manifestSchema`.
2. Chaque `phase-N.json` conforme à `phaseSchema`.
3. Chaque `week.json` conforme à `weekSchema` (zod) : regex des slugs/keys,
   `number` positif, `passThreshold` 0–100, `url` valides, etc.
4. La `phase` référencée par une semaine doit **exister** (sinon erreur).
5. Chaque `file` référencé doit **exister** sur disque (sinon erreur de lecture).

Toute erreur de validation **interrompt l'import** avec un message explicite.

### Mise à jour (ré-import, upsert)
- **Phase / Semaine / Leçon / TP / Exercice / Quiz** : identifiés par `slug` ;
  l'import fait un *upsert* (crée s'il n'existe pas, met à jour sinon).
- **Question** : identifiée par `key` (unique dans le quiz) ; l'upsert **préserve
  l'identifiant** de la question, donc l'historique des tentatives reste lié.
- Les `options` d'une question sont recréées à chaque import (pas d'identifiant
  stable nécessaire pour elles).
- Une **question retirée** du pack (ou sans `key`) est supprimée du quiz, ainsi
  que ses réponses associées. Les tentatives des questions inchangées sont
  conservées.
- Le champ `contentVersion` d'une semaine/leçon est incrémenté à chaque mise à
  jour (traçabilité).
- La progression de l'étudiant (`WeekProgress`, `LessonProgress`) est **jamais
  touchée** par l'import : elle est liée aux identifiants stables.

### Règles d'or pour ChatGPT
1. **Ne jamais changer un `slug` ou une `key`** d'un élément déjà publié.
2. Pour corriger une semaine, renvoyer le pack avec les **mêmes identifiants**
   et le contenu modifié.
3. Pour publier une nouvelle semaine, `"published": true` uniquement si elle est
   complète ; sinon `false` (« Contenu à venir »).
4. Ne jamais inventer de contenu de test marqué comme réel : `"demo": true`
   pour tout contenu factice.

---

## 8. Sécurité et séparation des corrigés

- **Corrigés privés** : les champs `isCorrect` (options) et `explanation`
  (question) ne sont **jamais envoyés au navigateur** avant la soumission du
  quiz. La page de quiz ne reçoit que `id`, `label`, `text` des options.
- **Correction côté serveur** : la soumission est évaluée par une action serveur
  (`src/actions/quiz.ts`), qui calcule score, pourcentage, réussite et renvoie
  le détail (y compris le corrigé) **après** soumission.
- **Questions rédactionnelles** (`FREE_TEXT`) : jamais notées automatiquement ;
  elles nécessitent une **validation manuelle** via la grille `rubric`. Elles
  sont marquées « à corriger manuellement » dans le résultat.
- **Rendu Markdown sûr (anti-XSS)** : le HTML brut n'est pas ré-interprété ;
  les liens externes sont émis en `target=_blank rel=noopener` ; Mermaid est
  rendu en `securityLevel: strict`.
- **Aucune exécution de code** : les blocs de code sont affichés, jamais exécutés.
  **Aucune commande des TP n'est exécutée automatiquement** sur Proxmox ou un
  autre système. (Toute interaction Proxmox future passera par un mécanisme
  isolé et explicitement autorisé — hors périmètre actuel.)

---

## 9. Procédure d'import

Depuis la racine du projet (base de données démarrée) :

```bash
# Importer un pack (crée ou met à jour)
npm run import -- <dossier-du-pack>

# Exemple : le pack de démonstration
npm run import -- packs/demo
```

Le script (`scripts/import-pack.ts` → `src/lib/content/pack-importer.ts`) :
1. charge `manifest.json` ;
2. importe les phases, puis les semaines (leçons, TP, exercices, quiz) ;
3. écrit une entrée dans la table `ImportLog` (statut `SUCCESS`/`ERROR`) ;
4. affiche un résumé JSON (`phases`, `weeks`, `lessons`, `labs`, `exercises`,
   `quizzes`, `questions`).

Autres commandes utiles :

```bash
npm run db:migrate     # appliquer les migrations Prisma
npm run seed           # admin + 6 phases + squelette des 52 semaines + pack démo
npm run dev            # serveur de développement (port 3000)
npm run build && PORT=3100 npm run start   # production
```

---

## 10. État de la plateforme

### Fonctionnalités implémentées (testées)
- **Authentification** : compte unique, mot de passe hashé (bcrypt), session JWT
  (jose, HS256, 7 j) en cookie `httpOnly` (flag `Secure` configurable via
  `SESSION_COOKIE_SECURE`).
- **Navigation** : sidebar repliable, 6 phases, 52 semaines (squelette),
  semaines non publiées = « Contenu à venir ».
- **Tableau de bord** : semaine courante, progression globale et par phase,
  temps d'apprentissage cumulé, leçons suivies, quiz validés, derniers résultats,
  prochaine séance recommandée.
- **Lecteur de cours** : sommaire (h2/h3), code avec bouton « Copier », Mermaid,
  tableaux, les 5 encadrés, navigation précédent/suivant, marquage « terminé »,
  suivi du temps de lecture.
- **Semaine** : objectifs, prérequis, durée, leçons, TP, quiz, critères de
  réussite, ressources externes, statut (non commencé / en cours / terminé /
  à revoir).
- **Quiz** : QCM unique/multiple, vrai/faux, réponse libre ; correction serveur ;
  seuil paramétrable ; historique des tentatives ; **corrigé non fuité**.
- **Import** : format v1.1, upsert par identifiants stables, validation zod,
  journal d'import, préservation de la progression et de l'historique.
- **Déploiement** : Docker Compose (PostgreSQL + app), `.env.example` documenté.

### Reste à développer (évolutions planifiées, non bloquantes)
- **Affichage des exercices** dans l'UI (ils sont importés et stockés, mais pas
  encore rendus sur la page semaine/leçon).
- **Reprise de lecture** au dernier emplacement (le champ `lastAnchor` existe en
  base, sans UI/action de sauvegarde encore).
- **Notes personnelles** (modèle `Note` en base, pas d'UI).
- **Dépôt de livrables** / fichiers (modèle `Deliverable` en base, pas d'UI).
- **Correction manuelle** des réponses rédactionnelles (grille `rubric` stockée,
  pas d'interface de notation).
- **Illustrations locales** : service d'images embarquées dans un pack (chemin
  `assets/` copié et servi) — actuellement, images via URL externe uniquement.
- **Interface d'administration** (gestion des packs, brouillons, publication via
  UI) — l'import est en CLI pour l'instant.
- **Certificats, gamification, laboratoire Proxmox connecté** — hors périmètre,
  architecture réservée uniquement.

---

## 11. Prochaine étape (hors de ce document)

Import de la **semaine 1 réelle** rédigée intégralement par ChatGPT, sous forme
d'un pack conforme à cette spécification, puis test sur CyberAcademy. ChatGPT
ne doit produire que le contenu ; le développement et l'intégration restent du
ressort de CyberAcademy (Hermes).
