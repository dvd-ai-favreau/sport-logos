# Mail sport hebdo

- `build_mail.py` : générateur du mail HTML (sans images : pastilles de texte aux couleurs des clubs, drapeaux emoji). `python3 -I build_mail.py mail` écrit `/home/claude/mail/mail2.html` ; `python3 -I build_mail.py preview` écrit `mail2_preview.html`.
- `exemple_mail_20dec2026.html` : mail généré le 20 déc. 2026 (référence de mise en page).
- Les données (classements, résultats, programme, annexe) sont dans le script et se mettent à jour chaque lundi.
- Les images sont supprimées par les connecteurs mail, d'où les pastilles de texte.

## Tableau de bord
- `build_dash.py` lit les données de `build_mail.py` (même classements, résultats, programme, annexe) et `dash_head.html` (CSS et logos), puis écrit `dash_static.html`.
- Publication : document `files/index.html` de l'artefact `ae56a4a6-596d-4ba0-94e2-1a64534bb5af`, champ `text` (outil db_write_files, op merge, ifVersion = version courante).
- Règle du 1er janvier : les blocs `data-until="2026-12-31"` disparaissent d'eux-mêmes à partir du 1er janvier 2027.
