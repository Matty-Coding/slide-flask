# Risposte alle domande

## Risposta 1
Tenere separati i file Python (radice), i template HTML (`templates/`) e i file statici (`static/`) serve sia a **Flask** sia a chi sviluppa:
- **Per Flask**: `render_template(...)` cerca automaticamente solo dentro `templates/`, mentre la route automatica `/static/...` serve direttamente i file in `static/` senza passare dal motore Jinja2 (cosa inutile e rischiosa su CSS o file binari).
- **Per gli sviluppatori**: chi si occupa della grafica/HTML sa esattamente dove trovare pagine e fogli di stile senza toccare la logica Python, rispettando la **separazione delle responsabilità**.

[Torna alla domanda](teoria.md#domanda-1)

---

## Risposta 2
- Se `tasks = []` (lista vuota): Jinja2 salta il corpo del ciclo ed esegue il ramo **`{% else %}`**, producendo esattamente `<p>Vuoto</p>`.
- Se `tasks = [{"titolo": "Latte"}]`: esegue il ciclo una volta con `loop.index = 1` e produce `<li>1 - Latte</li>` (il ramo `{% else %}` viene ignorato).

[Torna alla domanda](teoria.md#domanda-2)

---

## Risposta 3
Dentro `<title>` comparirà **`Home — Todo List`**, perché `{{ super() }}` inserisce il contenuto originale del blocco `titolo` definito in `base.html` (`"Todo List"`) esattamente nel punto in cui `{{ super() }}` è scritto.

[Torna alla domanda](teoria.md#domanda-3)

---

## Risposta 4
- **`{% include %}`** è adatto quando vuoi inserire un frammento fisso di HTML così com'è (es. una barra di navigazione o un footer) che legge direttamente le variabili già presenti nella pagina.
- **`{% macro %}`** è adatta quando hai un **componente parametrizzato** da chiamare più volte con dati diversi (come `card_task(task)` dentro un ciclo `for`), proprio come una funzione Python riutilizzabile.

[Torna alla domanda](teoria.md#domanda-4)

---

## Risposta 5
È molto meglio fare sia il filtraggio sia l'ordinamento **nella view Python** prima di chiamare `render_template(...)`.  
Il template deve occuparsi solo di *presentare* i dati già pronti: mettere logica di filtraggio e ordinamento dentro Jinja2 rende il file `.html` complesso, difficile da testare e viola la separazione delle responsabilità.

[Torna alla domanda](teoria.md#domanda-5)
