#!/usr/bin/env python3
"""
CyberAcademy — Validation structurelle d'un pack pédagogique (format v1.1).

Valide la structure d'un pack contre content.schema.json SANS accès à la base
de données. Conçu pour la CI GitHub Actions et la vérification locale.

Dépendance : `jsonschema` (pip install jsonschema).

Usage :
    python3 validate.py <dossier-du-pack> [<autre-dossier>...]

Sortie : code 0 si valide, 1 sinon, 2 si usage incorrect.

Ce validateur vérifie :
  1. conformité de manifest.json, phases/*.json, weeks/*/week.json
     (schéma JSON : types, champs obligatoires, patterns, plages, enums) ;
  2. unicité des number de phase/semaine et des slug ;
  3. existence sur disque de chaque fichier .md référencé ;
  4. cohérence : phase référencée, lesson d'un exercice, key unique,
     nombre de bonnes réponses par type de question, options requises.

Note : la vérification « phase existe en base » et l'import effectif relèvent
du dépôt applicatif (npm run import), pas de ce validateur.
"""

import json
import os
import sys

try:
    from jsonschema import Draft202012Validator
except ImportError:
    sys.stderr.write(
        "Dépendance manquante : installez jsonschema (pip install jsonschema).\n"
    )
    sys.exit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(HERE, "content.schema.json")

KNOWN_PHASES = {"phase-%d" % i for i in range(1, 7)}

errors = []


def fail(msg):
    errors.append(msg)


def load_validator():
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        root = json.load(f)
    return Draft202012Validator(root), root


def validate_json(path, def_name, base_validator):
    """Valide un fichier JSON contre la définition `$defs/<def_name>`."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        fail("JSON invalide ou illisible : %s (%s)" % (path, e))
        return None

    sub = base_validator.evolve(schema={"$ref": "#/$defs/%s" % def_name})
    errs = sorted(sub.iter_errors(data), key=lambda e: list(e.absolute_path))
    if errs:
        e = errs[0]
        loc = ".".join(str(p) for p in e.absolute_path) or "(racine)"
        fail("%s non conforme : %s → %s" % (path, loc, e.message))
        return None
    return data


def check_file_exists(week_dir, ref):
    if not os.path.isfile(os.path.join(week_dir, ref)):
        fail("Fichier référencé introuvable : %s" % ref)


def validate_pack(pack_dir, base_validator):
    manifest_path = os.path.join(pack_dir, "manifest.json")
    if not os.path.isfile(manifest_path):
        fail("[%s] manifest.json introuvable" % pack_dir)
        return

    manifest = validate_json(manifest_path, "manifest", base_validator)
    if manifest is None:
        return
    print("\u2713 manifest (packId=%s)" % manifest.get("packId"))

    # Phases
    phases_dir = os.path.join(pack_dir, "phases")
    phase_slugs = set()
    phase_numbers = set()
    if os.path.isdir(phases_dir):
        for name in sorted(os.listdir(phases_dir)):
            if not name.endswith(".json"):
                continue
            p = os.path.join(phases_dir, name)
            phase = validate_json(p, "phase", base_validator)
            if phase is None:
                continue
            if phase["slug"] in phase_slugs:
                fail("slug de phase dupliqué : %s" % phase["slug"])
            if phase["number"] in phase_numbers:
                fail("number de phase dupliqué : %s" % phase["number"])
            phase_slugs.add(phase["slug"])
            phase_numbers.add(phase["number"])
            print("  \u2713 phase %s (n°%s)" % (phase["slug"], phase["number"]))

    # Semaines
    weeks_dir = os.path.join(pack_dir, "weeks")
    week_slugs = set()
    week_numbers = set()
    if os.path.isdir(weeks_dir):
        for entry in sorted(os.listdir(weeks_dir)):
            week_dir = os.path.join(weeks_dir, entry)
            if not os.path.isdir(week_dir):
                continue
            week_file = os.path.join(week_dir, "week.json")
            if not os.path.isfile(week_file):
                fail("[%s] week.json manquant" % entry)
                continue
            week = validate_json(week_file, "week", base_validator)
            if week is None:
                continue

            if week["slug"] in week_slugs:
                fail("slug de semaine dupliqué : %s" % week["slug"])
            if week["number"] in week_numbers:
                fail("number de semaine dupliqué : %s" % week["number"])
            week_slugs.add(week["slug"])
            week_numbers.add(week["number"])

            if week["phase"] not in phase_slugs and week["phase"] not in KNOWN_PHASES:
                fail("[%s] phase \"%s\" inconnue (ni dans le pack, ni phase-1..6)"
                     % (week["slug"], week["phase"]))

            lesson_slugs = set()
            for l in week.get("lessons", []):
                lesson_slugs.add(l["slug"])
                check_file_exists(week_dir, l["file"])
            for lab in week.get("labs", []):
                check_file_exists(week_dir, lab["file"])
            for ex in week.get("exercises", []):
                check_file_exists(week_dir, ex["file"])
                if ex.get("lesson") and ex["lesson"] not in lesson_slugs:
                    fail("[%s] exercice %s : leçon \"%s\" inconnue dans la semaine"
                         % (week["slug"], ex["slug"], ex["lesson"]))

            quiz = week.get("quiz")
            if quiz:
                keys = set()
                for q in quiz.get("questions", []):
                    if q["key"] in keys:
                        fail("[%s] quiz : key de question dupliquée \"%s\""
                             % (week["slug"], q["key"]))
                    keys.add(q["key"])
                    opts = q.get("options") or []
                    n_correct = sum(1 for o in opts if o.get("isCorrect"))
                    if q["type"] == "SINGLE" and n_correct != 1:
                        fail("[%s] question %s : SINGLE exige exactement 1 bonne réponse (trouvé %d)"
                             % (week["slug"], q["key"], n_correct))
                    if q["type"] == "TRUE_FALSE" and len(opts) != 2:
                        fail("[%s] question %s : TRUE_FALSE exige exactement 2 options"
                             % (week["slug"], q["key"]))
                    if q["type"] == "MULTIPLE" and n_correct < 1:
                        fail("[%s] question %s : MULTIPLE exige au moins 1 bonne réponse"
                             % (week["slug"], q["key"]))
                    if q["type"] != "FREE_TEXT" and not opts:
                        fail("[%s] question %s : type %s exige des options"
                             % (week["slug"], q["key"], q["type"]))
                    if q["type"] == "FREE_TEXT" and not q.get("rubric"):
                        fail("[%s] question %s : FREE_TEXT exige une grille \"rubric\""
                             % (week["slug"], q["key"]))

            parts = [
                "%s (n°%s)" % (week["slug"], week["number"]),
                "%d leçons" % len(week.get("lessons", [])),
                "%d TP" % len(week.get("labs", [])),
                "%d exercices" % len(week.get("exercises", [])),
                ("%d questions" % len(week.get("quiz", {}).get("questions", [])))
                if week.get("quiz") else "sans quiz",
                "publié" if week.get("published") else "brouillon",
            ]
            print("  \u2713 " + " · ".join(parts))


def main():
    dirs = sys.argv[1:]
    if not dirs:
        sys.stderr.write("Usage : python3 validate.py <dossier-du-pack> [<autre>...]\n")
        sys.exit(2)

    base_validator, _ = load_validator()
    for d in dirs:
        if not os.path.isdir(d):
            fail("Dossier introuvable : %s" % d)
            continue
        print("Validation de %s" % d)
        validate_pack(d, base_validator)

    if errors:
        sys.stderr.write("\n\u2717 %d erreur(s) de structure :\n" % len(errors))
        for e in errors:
            sys.stderr.write("  - %s\n" % e)
        sys.exit(1)
    print("\n\u2713 Pack(s) structurellement valide(s).")
    sys.exit(0)


if __name__ == "__main__":
    main()
