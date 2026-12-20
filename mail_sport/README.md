# Mail sport hebdo

- `build_mail.py` : générateur du mail HTML (sans images : pastilles de texte aux couleurs des clubs, drapeaux emoji). `python3 -I build_mail.py mail` écrit `/home/claude/mail/mail2.html` ; `python3 -I build_mail.py preview` écrit `mail2_preview.html`.
- `exemple_mail_20dec2026.html` : mail généré le 20 déc. 2026 (référence de mise en page).
- Les données (classements, résultats, programme, annexe) sont dans le script et se mettent à jour chaque lundi.
- Les images sont supprimées par les connecteurs mail, d'où les pastilles de texte.
