# Oral : liens vers le code et les preuves

> Ouvrir avec **Ctrl+Shift+V** (aperçu Markdown), puis cliquer sur les liens. Les liens `#Lnn` ouvrent le fichier à la bonne ligne.
> Fichier local, **ne pas committer**.

---

## Le cœur du code : `td1/skeleton-multi-llm-en.py`

| Quoi | Lien | À dire |
|---|---|---|
| Config des modèles (aucun modèle en dur) | [modeles-autorises.json](td1/modeles-autorises.json#L19) · [chargement](td1/skeleton-multi-llm-en.py#L84) · [clients_from_config](td1/skeleton-multi-llm-en.py#L384) | Models and parameters come from a config file |
| Prompt + empreinte SHA-256 | [SYSTEM_PROMPT](td1/skeleton-multi-llm-en.py#L104) · [build_prompt](td1/skeleton-multi-llm-en.py#L124) · [prompts-en.md](td1/prompts-en.md) | Same fingerprint for all models on a question |
| Interface commune des clients | [ClientLLM](td1/skeleton-multi-llm-en.py#L208) · [ClientHTTP](td1/skeleton-multi-llm-en.py#L281) · [ClientSimule](td1/skeleton-multi-llm-en.py#L260) | One abstract interface, real and simulated clients |
| Erreurs réseau / 429 / retry | [RETRY_AFTER_MAX_S](td1/skeleton-multi-llm-en.py#L138) · [retry_delay](td1/skeleton-multi-llm-en.py#L246) · [timeout](td1/skeleton-multi-llm-en.py#L332) | One retry at most, on 429 if Retry-After ≤ 60 s, on timeout/5xx after 5 s |
| SQL → exécution → verdict | [extract_sql](td1/skeleton-multi-llm-en.py#L407) · [judge](td1/skeleton-multi-llm-en.py#L433) · [verdict_for](td1/skeleton-multi-llm-en.py#L421) · [sandbox read-only](td1/sandbox_sqlite.py) | Query runs read-only, value compared with the reference |
| Une ligne de trace par appel | [class Trace](td1/skeleton-multi-llm-en.py#L170) · [TableTraces.ajouter](td1/skeleton-multi-llm-en.py#L484) · [tracer](td1/skeleton-multi-llm-en.py#L584) | Written by the code, every attempt, never by hand |
| **Le vote (TD2)** | [**vote_k_sur_n**](td1/skeleton-multi-llm-en.py#L603) · [majorité stricte](td1/skeleton-multi-llm-en.py#L628) · [doublons](td1/skeleton-multi-llm-en.py#L636) · [abstention](td1/skeleton-multi-llm-en.py#L650) | See TD2 below |
| README rejouable | [Replay from a fresh clone](README.md#L91) | Every command runs from a fresh clone |
| Pas de secret | [.gitignore](.gitignore) | Keys only in environment variables; none in the git history |

---

## TD1 : comparer les modèles

### R1. Référence indépendante
- [reference-td1.csv](td1/reference-td1.csv) : 20 requêtes et valeurs, avec `written_by` / `checked_by` ; **identiques au corrigé officiel**
- [build_reference.py : convention de l'âge](td1/reference/build_reference.py#L11) · [age_on](td1/reference/build_reference.py#L29)
- [independent_check.py : anniversaires en vraies dates](td1/reference/independent_check.py#L27) · [is_25](td1/reference/independent_check.py#L34), recalcul Python 20/20
- À dire : *"SQL on the read-only base, then recomputed in Python from the CSV files with no shared code: 20 of 20 agree."*

### R2. Traces
- [traces-td1.csv](td1/traces-td1.csv) : 104 lignes, toutes les tentatives
- **Trace expliquée, qwen C17, deux HTTP 429** : [tentative 1](td1/traces-td1.csv#L535) · [tentative 2](td1/traces-td1.csv#L536), tokens vides et non 0
- [Explication écrite R2](reports/td1.md#L34)
- Fichiers bruts par opérateur : [td1/traces/](td1/traces/)

### R3. Causes des échecs
- [model-question-comparison-en.csv](td1/model-question-comparison-en.csv) : colonne `explanation`
- [Pivot modèles × questions](td1/pivot-models-x-questions.md)
- [Causes, rapport TD1](reports/td1.md#L53)
- [Résumé des 5 modèles](td1/five-model-summary-en.csv)
- À dire : *"Every failure involves an age filter. C17 is an access failure, not a wrong answer."*

---

## TD2 : vote, faux consensus, routage

### Q1. Le vote qui s'abstient
- **Code** : [vote_k_sur_n](td1/skeleton-multi-llm-en.py#L603)
- **Explication du contrat, en français** : [A-quorum/README.md §2](td2/A-quorum/README.md#L11)
- **Tests 12/12** : [vote_tests.py](td2/A-quorum/vote_tests.py) → [voting-tests.csv](td2/A-quorum/voting-tests.csv)
- **Driver + panel déclaré** : [vote_all.py](td2/A-quorum/vote_all.py#L35)
- **Les 20 décisions 2-sur-3** : [vote-decisions.csv](td2/A-quorum/vote-decisions.csv) : [C10 abstention](td2/A-quorum/vote-decisions.csv#L11) · [C17 abstention, qwen indisponible](td2/A-quorum/vote-decisions.csv#L18)
- **2-sur-3 vs 3-sur-5** : [tableau commenté](td2/A-quorum/README.md#L62) · [C02/C08, ce qui change](td2/A-quorum/README.md#L102) · [vote-decisions-3of5.csv](td2/A-quorum/vote-decisions-3of5.csv)
- **Sortie du vote sur C10** : [atelier-vote-C10.json](td2/A-quorum/atelier-vote-C10.json)
- À dire : *"Strict majority n//2 < k ≤ n; an unavailable member stays in n and does not vote; a duplicate is refused; no majority means abstention, never an invented value. 2-of-3: 18 right, 0 wrong, 2 abstentions."*

### Q2. Le faux consensus C10
- **Explication** : [B-consensus/README.md](td2/B-consensus/README.md#L5)
- **Les deux traces fausses (119 410)** : [qwen C10](td1/traces-td1.csv#L477) · [dots C10](td1/traces-td1.csv#L629)
- **Référence 558 980** : [reference-td1.csv C10](td1/reference-td1.csv#L11)
- **Fixture de bord (attendu 1100, les requêtes fausses donnent 100)** : [wrong_consensus_check.py](td2/B-consensus/wrong_consensus_check.py#L34) · [FIXTURE_EXPECTED](td2/B-consensus/wrong_consensus_check.py#L43) → [sortie](td2/B-consensus/wrong-consensus-check-output.json)
- **Requête delta** : [delta-C10.sql](td2/B-consensus/delta-C10.sql) · [delta_c10.py](td2/B-consensus/delta_c10.py) → [sortie](td2/B-consensus/delta-c10-output.json)
- **Cas synthétique DEMO-VOTE** : [README §Case 2](td2/B-consensus/README.md#L101) · [demo_vote_toy.py](td2/B-consensus/demo_vote_toy.py)
- À dire : *"Qwen and Dots, two providers, both return 119,410: both keep only one branch of the completed age. Agreement is not proof; the boundary fixture detects it."*

### Q3. La règle de routage
- **La règle en une page** : [C-routing/README.md §Rule](td2/C-routing/README.md#L5) · [contrôle par usage](td2/C-routing/README.md#L15)
- **Simulateur adapté** : [RESOURCES](td2/C-routing/routage-adapte.py#L19) · [choose](td2/C-routing/routage-adapte.py#L49)
- **Sorties avant / après** : [before.jsonl](td2/C-routing/routing-simulator-before.jsonl) · [after.jsonl](td2/C-routing/routing-simulator-after.jsonl)
- **Simulateur fourni** : [atelier-routage.py](td2/C-routing/atelier-routage.py)
- À dire : *"Each family goes to the cheapest model that was right on it in TD 1, citing the cells; age goes to 120b because 20b failed C02, C08, C11; if the first model is unavailable: next model, defer, or abstain."*

### Rapport
- [reports/td2.md](reports/td2.md) : [Q1](reports/td2.md#L17) · [Q2](reports/td2.md#L23) · [Q3](reports/td2.md#L31)

---

## TD3 : coûts et décision

- [td3/README.md](td3/README.md) · [configurations.py](td3/configurations.py) → [configuration-comparison.csv](td3/configuration-comparison.csv) · [cost-calculation.csv](td3/cost-calculation.csv)
- [decision.md](td3/decision.md) · [slides.html](td3/slides/slides.html)
- [Preuve du plan Free (coût réel 0)](td1/evidence/plans.md)
- À ajouter quand les fichiers existent : `td3/day-prices.csv`, `td3/traces-day-model.csv`, `td3/analysis.md`, `td3/modified-case.md`, `td3/slide3-sources.md`, `td3/review-A.md`, `td3/review-B.md`, `td3/review-C.md`

## Qui a fait quoi
- [contributions.csv](contributions.csv)

## Contrôle en production (réponse prête)
1. **Avant livraison, sans référence** : SQL en lecture seule + contrôle de forme ; toute requête avec un âge rejouée sur la **fixture de bord** ([exemple C10](td2/B-consensus/wrong_consensus_check.py#L34)) ; chiffre client = **vote 2-sur-3** ; pas de majorité ou contrôle en erreur = pas de livraison, on passe à un analyste.
2. **Chaque semaine** : on tire au hasard **50 questions du trafic réel** (stratifié, beaucoup d'âge). Un analyste écrit la requête exacte, comme notre [référence](td1/reference/build_reference.py). On compte les erreurs **par modèle et par version** (`model_returned` dans la [trace](td1/skeleton-multi-llm-en.py#L170)) et on publie le taux **avec son intervalle de Wilson à 95 %**. Si la borne haute dépasse le point de bascule, la famille passe en quorum ou le modèle sort du panel.
3. **Chaque jour, depuis le log** (mêmes colonnes que [traces-td1.csv](td1/traces-td1.csv)) : taux d'accord par modèle, taux d'abstention par famille, taux de 429/404, version du modèle, `prompt_sha256`, coût par question. Exemple du jour : 120b en 404, le routage s'abstient au lieu de livrer sans contrôle.
