# Real public source register

These sources are real published standards. They are not patient notes.

| ID | Source | Used for | Not used for |
| --- | --- | --- | --- |
| `fhir-r4-observation` | [HL7 FHIR R4 Observation](https://hl7.org/fhir/R4/observation.html) | Preliminary annotation, code, source reference and components | A live Patient resource or diagnosis |
| `ukcore-observation` | [UK Core Observation](https://fhir.hl7.org.uk/StructureDefinition/UKCore-Observation) | Reference for future validation | No profile assertion or UK Core conformance claim |
| `dcb0129` | [NHS England DCB0129](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dcb0129-clinical-risk-management-its-application-in-the-manufacture-of-health-it-systems) | Manufacturer clinical risk expectations | A claim of compliance |
| `dcb0160` | [NHS England clinical risk standards](https://digital.nhs.uk/services/clinical-safety/clinical-risk-management-standards) | Adopter duties if deployed | A deployment |
| `i2b2-2010-assertion` | 2010 i2b2/VA assertion task | Assertion phenomena | Challenge notes |
| `negex-2001` | Chapman et al. NegEx | Negation phenomena | NegEx source code |
| `context-2009` | Harkema et al. ConText | Scope, temporality, experiencer | ConText source code |
| `nice-cg95` | NICE CG95 public guidance | Chest-pain dimensions | Copied guideline prose |
| `mimic-iv-note-access` | PhysioNet MIMIC-IV-Note | Access rule: keep credentialed notes out | Any note text |

Real notes from MIMIC, i2b2, n2c2, or any care system are not in this repository.
