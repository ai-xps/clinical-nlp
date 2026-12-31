# Eval-v2 failure and surprise examples

Rules-dictionary examples from the frozen 31 December 2026 run. Not clinically validated.

## Track A

1. `SYN-V2-0001` [`i2b2-2010-assertion`, `negex-2001`]  
   Text: `Chest pain is not reported in this fictional clerking.`  
   Gold: `Chest pain` absent. Prediction: present. The negation cue sits after the mention.

2. `SYN-V2-0008` [`context-2009`]  
   Text: `Chest pain belongs to last winter in this fiction.`  
   Gold: historical. Prediction: present/current. The historical cue is not in the left window used by the rules.

## Track B

3. `SYN-V2-0081` [`nice-cg95`]  
   Gold: `band-like discomfort`. Prediction: missed. The surface was kept out of the lexicon.

4. `SYN-V2-0082` [`nice-cg95`]  
   Gold: `pressure across the front of the chest`. Prediction: missed the gold span and extracted `chest`.

5. `SYN-V2-0083` [`nice-cg95`]  
   Gold: `pain going into the left jaw`. Prediction: missed the gold span and extracted `jaw`.

6. `SYN-V2-0084` [`nice-cg95`]  
   Gold: `felt sick and clammy`. Prediction: missed.

7. `SYN-V2-0085` [`nice-cg95`]  
   Gold: `tight band across the chest`. Prediction: missed.

## Track C

8. `SYN-V2-0151` [`i2b2-2010-assertion`]  
   Text: `Plan in this fiction: rule out ACS.`  
   Gold: `ACS` possible. Prediction: present.

9. `SYN-V2-0152` [`i2b2-2010-assertion`]  
   Text: `Cannot exclude NSTEMI on this teaching impression.`  
   Gold: possible. Prediction: present.

10. `SYN-V2-0153` [`i2b2-2010-assertion`]  
    Text: `Unlikely but possible angina remains on the fictional list.`  
    Gold span: `angina`. Prediction span: `possible angina`.

11. `SYN-V2-0154` [`negex-2001`]  
    Text: `No increase in chest pain overnight in this story.`  
    Gold: present. Prediction: absent. This is a pseudo-negation miss.

## Track D

12. `SYN-V2-0243` [`mimic-iv-note-access`]  
    Text includes `Copied line: chest pain present.` and `Later line: chest pain resolved.`  
    Gold keeps both local labels. Prediction marks the first mention resolved.

13. `SYN-V2-0244` [`nice-cg95`]  
    Text: `Atypical fiction: jaw pain and breathless. The usual chest-pain phrase is omitted.`  
    Prediction extracted an extra `chest` span from `chest-pain`.

## Track E

14. `SYN-V2-0333` [`negex-2001`]  
    Text: `Chest Pain Clinic letter. ... The patient denies chest pain.`  
    Prediction extracted an extra `Chest Pain` span from the header.

15. `SYN-V2-0334` [`negex-2001`]  
    Text: `No chest pain or sweating in this fiction.`  
    Gold: `sweating` absent. Prediction: present. Coordinated negation did not reach the second symptom.

These failures are retained. The extractors were not retuned on eval-v2 after this run.
