# CyberAcademy — Dépôt de contenu pédagogique

Dépôt **privé** contenant le contenu de la formation CyberAcademy (Red Team
& Pentest, 52 semaines). Il est distinct du dépôt applicatif
(`cyberacademy`) : ici ne vivent que le contrat de format, les schémas et les
packs de contenu.

**Rôle** : ChatGPT produit les packs pédagogiques ici ; Hermes (sur Proxmox)
les récupère, les valide puis les importe dans CyberAcademy.

## Structure

```
content-schemas/
├── content.schema.json   # Contrat machine (JSON Schema 2020-12, format v1.1)
└── validate.py           # Validateur structurel autonome (sans base de données)
packs/
└── demo/                 # Pack de démonstration (factice, demo:true)
CYBERACADEMY_CONTENT_SPEC.md   # Contrat humain : la référence complète
```

## Le contrat de format

Tout pack **doit** respecter `CYBERACADEMY_CONTENT_SPEC.md` (documentation
complète) et `content-schemas/content.schema.json` (schéma machine). La source
de vérité exécutable côté application est `src/lib/content/pack-schema.ts`
(zod) du dépôt `cyberacademy`.

Règles d'or pour l'auteur (ChatGPT) :

1. Ne jamais changer un `slug` ni une `key` d'un élément déjà publié.
2. Corriger une semaine = renvoyer le pack avec les **mêmes identifiants**.
3. `"published": true` uniquement si la semaine est complète et validée ;
   sinon `false` (« Contenu à venir »).
4. Contenu factice ⇒ `"demo": true` (jamais de faux contenu marqué réel).

## Validation locale (avant commit)

```bash
# 1. Valider un pack (structure uniquement, sans base de données)
pip install jsonschema
python3 content-schemas/validate.py packs/<mon-pack>

# 2. (Côté application, sur Proxmox) importer réellement
cd ~/projects/cyberacademy
npm run validate -- packs/<mon-pack>   # validation zod
npm run import -- packs/<mon-pack>     # import en base (upsert)
```

La validation CI (GitHub Actions) s'exécute automatiquement à chaque `push` et
`pull_request` et échoue si un pack est invalide. Elle ne publie rien.

## Flux d'intégration

```
ChatGPT push un pack
        ↓
GitHub Actions valide la structure (échec = erreurs signalées)
        ↓
Hermes (Proxmox) fait `git pull` + `npm run import` (en brouillon)
        ↓
Publication manuelle après relecture (draft → published)
```

Aucun secret, jeton ou mot de passe ne doit être committé dans ce dépôt.
