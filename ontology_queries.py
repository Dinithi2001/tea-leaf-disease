"""
All access to the tea-leaf ontology goes through SPARQL queries in this module.

Disease knowledge (which conditions, leaf maturity stages and symptoms favour each
disease) is read from the ontology at runtime:

  * Environmental, maturity and symptom support are inferred by evaluating the SWRL
    rules stored in the ontology with SPARQL: a rule fires for a leaf when every
    condition class in the rule body is matched by one of the leaf's facts.
  * Each symptom has its own symptomSupported rule, so a disease's symptom score is
    the share of its symptom rules that fire.
  * Weather thresholds (e.g. HighHumidity: minHumidity 80) are data property values
    on each condition individual (minHumidity, minTemperature, maxTemperature,
    minSunshineHours, minLeafWetnessHours). They are read with SPARQL and compared
    against the weather readings to decide which conditions hold.
  * Membership conditions list their allowed values instead of a bound, e.g.
    MonsoonSeason_Instance states monsoonMonth once per monsoon month; the condition
    holds when the current month is one of them.
  * Treatment recommendations are Treatment individuals linked to each disease by
    hasTreatment, carrying treatmentText and stepOrder.
  * Symptom display text comes from rdfs:label / rdfs:comment on each symptom class,
    and each disease's incubationPeriod explains why weather may not match symptoms.

Every symptom, condition and maturity stage is a class with one individual named
<Class>_Instance (e.g. YoungLeaf_Instance of YoungLeaf); leaves point at those.

The SWRL rules are evaluated with SPARQL rather than sync_reasoner_pellet(), since
Pellet's bundled Jena jars require a JDK newer than what's installed here.
"""
import uuid
from contextlib import contextmanager

from owlready2 import get_ontology, default_world, destroy_entity

ONTOLOGY_PATH = "ontology/research2.rdf"
BASE_IRI = "http://www.semanticweb.org/user/ontologies/2026/7/tea-leaf-diseases-detection/"

onto = get_ontology(ONTOLOGY_PATH).load()
# The ontology IRI has no trailing "/", so owlready2 would otherwise look entities up
# under "...detection#" instead of "...detection/" where they are defined.
ns = onto.get_namespace(BASE_IRI)

# Every query below is complete on its own (PREFIX lines included, no placeholders),
# so it can be pasted as-is into Protégé's SPARQL Query tab and gives the same answer
# there. Queries about one leaf return a ?leaf column: Protégé lists every leaf
# individual, and the Python code keeps only the rows for the leaf it is diagnosing.


def sparql(query):
    return list(default_world.sparql(query))


# ---------- Rule requirements: what each disease's SWRL rules ask for ----------

# Weather conditions in the body of each environmentallySupported rule.
ENVIRONMENT_REQUIREMENTS_QUERY = """
PREFIX t:    <http://www.semanticweb.org/user/ontologies/2026/7/tea-leaf-diseases-detection/>
PREFIX swrl: <http://www.w3.org/2003/11/swrl#>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?disease ?requiredCondition WHERE {
  ?rule rdf:type swrl:Imp ; swrl:head ?conclusion ; swrl:body ?conditions .
  ?conclusion rdf:first ?conclusionAtom .
  ?conclusionAtom swrl:propertyPredicate t:environmentallySupported ;
                  swrl:argument2 ?disease .
  ?conditions rdf:rest*/rdf:first ?conditionAtom .
  ?conditionAtom swrl:classPredicate ?requiredCondition .
  ?requiredCondition rdfs:subClassOf t:EnvironmentalCondition .
}
"""

# Leaf maturity stages in the body of each maturitySupported rule.
MATURITY_REQUIREMENTS_QUERY = """
PREFIX t:    <http://www.semanticweb.org/user/ontologies/2026/7/tea-leaf-diseases-detection/>
PREFIX swrl: <http://www.w3.org/2003/11/swrl#>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?disease ?requiredStage WHERE {
  ?rule rdf:type swrl:Imp ; swrl:head ?conclusion ; swrl:body ?conditions .
  ?conclusion rdf:first ?conclusionAtom .
  ?conclusionAtom swrl:propertyPredicate t:maturitySupported ;
                  swrl:argument2 ?disease .
  ?conditions rdf:rest*/rdf:first ?conditionAtom .
  ?conditionAtom swrl:classPredicate ?requiredStage .
  ?requiredStage rdfs:subClassOf t:LeafMaturityStage .
}
"""

# Symptoms in the body of each symptomSupported rule.
SYMPTOM_REQUIREMENTS_QUERY = """
PREFIX t:    <http://www.semanticweb.org/user/ontologies/2026/7/tea-leaf-diseases-detection/>
PREFIX swrl: <http://www.w3.org/2003/11/swrl#>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?disease ?requiredSymptom WHERE {
  ?rule rdf:type swrl:Imp ; swrl:head ?conclusion ; swrl:body ?conditions .
  ?conclusion rdf:first ?conclusionAtom .
  ?conclusionAtom swrl:propertyPredicate t:symptomSupported ;
                  swrl:argument2 ?disease .
  ?conditions rdf:rest*/rdf:first ?conditionAtom .
  ?conditionAtom swrl:classPredicate ?requiredSymptom .
  ?requiredSymptom rdfs:subClassOf t:Symptom .
}
"""


# ---------- Rule inference: which rules fire for a leaf ----------
# A rule fires for a leaf when none of its required items is missing from the leaf.

# Diseases whose environmentallySupported rule fires, through the leaf's hasCondition.
ENVIRONMENT_INFERENCE_QUERY = """
PREFIX t:    <http://www.semanticweb.org/user/ontologies/2026/7/tea-leaf-diseases-detection/>
PREFIX swrl: <http://www.w3.org/2003/11/swrl#>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?leaf ?disease WHERE {
  ?leaf rdf:type t:LeafInstance .
  ?rule rdf:type swrl:Imp ; swrl:head ?conclusion ; swrl:body ?conditions .
  ?conclusion rdf:first ?conclusionAtom .
  ?conclusionAtom swrl:propertyPredicate t:environmentallySupported ;
                  swrl:argument2 ?disease .
  FILTER NOT EXISTS {
    ?conditions rdf:rest*/rdf:first ?requiredAtom .
    ?requiredAtom swrl:classPredicate ?requiredCondition .
    ?requiredCondition rdfs:subClassOf t:EnvironmentalCondition .
    FILTER NOT EXISTS { ?leaf t:hasCondition ?leafCondition .
                        ?leafCondition rdf:type ?requiredCondition . }
  }
}
"""

# Diseases whose maturitySupported rule fires, through the leaf's hasMaturity.
MATURITY_INFERENCE_QUERY = """
PREFIX t:    <http://www.semanticweb.org/user/ontologies/2026/7/tea-leaf-diseases-detection/>
PREFIX swrl: <http://www.w3.org/2003/11/swrl#>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?leaf ?disease WHERE {
  ?leaf rdf:type t:LeafInstance .
  ?rule rdf:type swrl:Imp ; swrl:head ?conclusion ; swrl:body ?conditions .
  ?conclusion rdf:first ?conclusionAtom .
  ?conclusionAtom swrl:propertyPredicate t:maturitySupported ;
                  swrl:argument2 ?disease .
  FILTER NOT EXISTS {
    ?conditions rdf:rest*/rdf:first ?requiredAtom .
    ?requiredAtom swrl:classPredicate ?requiredStage .
    ?requiredStage rdfs:subClassOf t:LeafMaturityStage .
    FILTER NOT EXISTS { ?leaf t:hasMaturity ?leafStage .
                        ?leafStage rdf:type ?requiredStage . }
  }
}
"""

# The symptom of every symptomSupported rule that fires through the leaf's hasSymptom,
# so a disease with one rule per symptom can be scored by how many of its rules fire.
MATCHED_SYMPTOMS_QUERY = """
PREFIX t:    <http://www.semanticweb.org/user/ontologies/2026/7/tea-leaf-diseases-detection/>
PREFIX swrl: <http://www.w3.org/2003/11/swrl#>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?leaf ?disease ?matchedSymptom WHERE {
  ?leaf rdf:type t:LeafInstance .
  ?rule rdf:type swrl:Imp ; swrl:head ?conclusion ; swrl:body ?conditions .
  ?conclusion rdf:first ?conclusionAtom .
  ?conclusionAtom swrl:propertyPredicate t:symptomSupported ;
                  swrl:argument2 ?disease .
  ?conditions rdf:rest*/rdf:first ?matchedAtom .
  ?matchedAtom swrl:classPredicate ?matchedSymptom .
  ?matchedSymptom rdfs:subClassOf t:Symptom .
  FILTER NOT EXISTS {
    ?conditions rdf:rest*/rdf:first ?requiredAtom .
    ?requiredAtom swrl:classPredicate ?requiredSymptom .
    ?requiredSymptom rdfs:subClassOf t:Symptom .
    FILTER NOT EXISTS { ?leaf t:hasSymptom ?leafSymptom .
                        ?leafSymptom rdf:type ?requiredSymptom . }
  }
}
"""


# ---------- Disease and symptom information ----------

# Display label and description of every symptom class.
SYMPTOM_INFO_QUERY = """
PREFIX t:    <http://www.semanticweb.org/user/ontologies/2026/7/tea-leaf-diseases-detection/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?symptom ?displayName ?description WHERE {
  ?symptom rdfs:subClassOf t:Symptom .
  OPTIONAL { ?symptom rdfs:label   ?displayName . }
  OPTIONAL { ?symptom rdfs:comment ?description . }
}
"""

# Time from infection to visible symptoms, for each disease that documents it.
INCUBATION_QUERY = """
PREFIX t:    <http://www.semanticweb.org/user/ontologies/2026/7/tea-leaf-diseases-detection/>

SELECT ?disease ?incubationPeriod WHERE {
  ?disease t:incubationPeriod ?incubationPeriod .
}
"""

# Every leaf maturity stage class that has an individual a leaf can point at,
# with that individual's stageOrder (1 = youngest).
MATURITY_STAGES_QUERY = """
PREFIX t:    <http://www.semanticweb.org/user/ontologies/2026/7/tea-leaf-diseases-detection/>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?maturityStage ?stageOrder WHERE {
  ?maturityStage rdfs:subClassOf t:LeafMaturityStage .
  ?stageItem     rdf:type        ?maturityStage .
  OPTIONAL { ?stageItem t:stageOrder ?stageOrder . }
}
"""

# Every numeric bound on every environmental condition individual, e.g.
# (HighHumidity_Instance, HighHumidity, minHumidity, 80.0).
THRESHOLD_DEFINITIONS_QUERY = """
PREFIX t:    <http://www.semanticweb.org/user/ontologies/2026/7/tea-leaf-diseases-detection/>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl:  <http://www.w3.org/2002/07/owl#>

SELECT ?conditionItem ?conditionClass ?limitName ?limitValue WHERE {
  ?conditionItem  rdf:type         ?conditionClass .
  ?conditionClass rdfs:subClassOf  t:EnvironmentalCondition .
  ?conditionItem  ?limitName       ?limitValue .
  ?limitName      rdf:type         owl:DatatypeProperty .
}
"""

# Treatment steps of every disease, in the order they should be shown.
TREATMENTS_QUERY = """
PREFIX t:    <http://www.semanticweb.org/user/ontologies/2026/7/tea-leaf-diseases-detection/>

SELECT ?disease ?stepOrder ?treatmentText WHERE {
  ?disease        t:hasTreatment   ?treatmentStep .
  ?treatmentStep  t:stepOrder      ?stepOrder ;
                  t:treatmentText  ?treatmentText .
}
ORDER BY ?disease ?stepOrder
"""


# ---------- How weather readings are compared with the ontology's bounds ----------

# Which weather reading each bound property applies to, and how it is compared.
# min* bounds are inclusive and max* bounds exclusive, so a reading exactly on a shared
# boundary (HighTemperature min 25 / LowTemperature max 25) falls on one side only.
BOUND_PROPERTIES = {
    "minHumidity": ("humidityValue", ">="),
    "minTemperature": ("temperatureValue", ">="),
    "maxTemperature": ("temperatureValue", "<"),
    "minSunshineHours": ("sunshineHours", ">="),
    "minLeafWetnessHours": ("leafWetnessHours", ">="),
}
READING_LABELS = {
    "humidityValue": ("humidity", "%"),
    "temperatureValue": ("temperature", "°C"),
    "sunshineHours": ("sunshine", " h"),
    "leafWetnessHours": ("leaf wetness", " h"),
}
COMPARE = {">=": lambda value, bound: value >= bound, "<": lambda value, bound: value < bound}

# Membership properties: a condition individual states the property once per allowed
# value (e.g. MonsoonSeason_Instance monsoonMonth 5, 6, 7, ...), and the condition holds
# when the reading is one of those values. All values of one property form a single check.
MEMBERSHIP_PROPERTIES = {
    "monsoonMonth": "month",
}
READING_LABELS["month"] = ("month", "")

# The queries for each kind of rule, passed to get_rule_conditions / infer_supported_diseases.
ENVIRONMENT = {"requirements": ENVIRONMENT_REQUIREMENTS_QUERY, "inference": ENVIRONMENT_INFERENCE_QUERY}
MATURITY = {"requirements": MATURITY_REQUIREMENTS_QUERY, "inference": MATURITY_INFERENCE_QUERY}
SYMPTOM = {"requirements": SYMPTOM_REQUIREMENTS_QUERY}


def disease_name(disease_individual):
    """RedRust_Disease -> RedRust"""
    return disease_individual.name.removesuffix("_Disease")


def instance_of(class_name):
    """YoungLeaf -> the YoungLeaf_Instance individual"""
    return getattr(ns, f"{class_name}_Instance")


@contextmanager
def temp_leaf(**facts):
    """
    Creates a throwaway LeafInstance carrying the given property values
    (e.g. hasCondition=[...]), and removes it afterwards so facts from one
    diagnosis never leak into the next.
    """
    leaf = ns.LeafInstance(f"leaf_{uuid.uuid4().hex}", namespace=ns)
    for prop, values in facts.items():
        setattr(leaf, prop, list(values))
    try:
        yield leaf
    finally:
        destroy_entity(leaf)


def _threshold_rows():
    """(condition individual, condition class, bound property, bound value) for every known bound."""
    return [(condition, cls, prop, float(bound))
            for condition, cls, prop, bound in sparql(THRESHOLD_DEFINITIONS_QUERY)
            if prop.name in BOUND_PROPERTIES]


def _membership_rows():
    """
    (condition individual, condition class, membership property, sorted allowed values)
    for every membership property, with all values of one property grouped together,
    e.g. (MonsoonSeason_Instance, MonsoonSeason, monsoonMonth, [5, 6, 7, 9, 10, 11, 12]).
    """
    grouped = {}
    for condition, cls, prop, value in sparql(THRESHOLD_DEFINITIONS_QUERY):
        if prop.name in MEMBERSHIP_PROPERTIES:
            grouped.setdefault((condition, cls, prop), set()).add(int(value))
    return [(condition, cls, prop, sorted(values))
            for (condition, cls, prop), values in grouped.items()]


def evaluate_weather(readings):
    """
    readings: {"humidityValue": 96, "temperatureValue": 20, "sunshineHours": 2, "month": 12}
    Returns (condition individuals that hold, names of thresholds that were met).
    A condition holds when it has at least one bound or membership check in the ontology
    and the readings pass all of them; a check on a reading that isn't available never passes.
    Min/max bounds compare against one value each; a membership property (monsoonMonth)
    passes when the reading is any one of its values.
    """
    bounds_per_condition = {}
    met = set()
    for condition, cls, prop, bound in _threshold_rows():
        reading, op = BOUND_PROPERTIES[prop.name]
        value = readings.get(reading)
        ok = value is not None and COMPARE[op](float(value), bound)
        bounds_per_condition.setdefault(condition, []).append(ok)
        if ok:
            met.add(f"{cls.name}.{prop.name}")
    for condition, cls, prop, values in _membership_rows():
        value = readings.get(MEMBERSHIP_PROPERTIES[prop.name])
        ok = value is not None and int(value) in values
        bounds_per_condition.setdefault(condition, []).append(ok)
        if ok:
            met.add(f"{cls.name}.{prop.name}")
    conditions = [c for c, results in bounds_per_condition.items() if all(results)]
    return conditions, met


def get_condition_thresholds():
    """
    {"HeavyMist": [{"threshold": "HeavyMist.minHumidity", "reading": "humidityValue",
                    "label": "humidity", "unit": "%", "op": ">=", "bound": 95.0}, ...],
     "MonsoonSeason": [{"threshold": "MonsoonSeason.monsoonMonth", "reading": "month",
                        "label": "month", "unit": "", "op": "in",
                        "values": [5, 6, 7, 9, 10, 11, 12]}], ...}
    A membership property gives one entry holding all its values (op "in"), not one per value.
    """
    thresholds = {}
    for _, cls, prop, bound in _threshold_rows():
        reading, op = BOUND_PROPERTIES[prop.name]
        label, unit = READING_LABELS[reading]
        thresholds.setdefault(cls.name, []).append({
            "threshold": f"{cls.name}.{prop.name}", "reading": reading, "label": label,
            "unit": unit, "op": op, "bound": bound,
        })
    for _, cls, prop, values in _membership_rows():
        reading = MEMBERSHIP_PROPERTIES[prop.name]
        label, unit = READING_LABELS[reading]
        thresholds.setdefault(cls.name, []).append({
            "threshold": f"{cls.name}.{prop.name}", "reading": reading, "label": label,
            "unit": unit, "op": "in", "values": values,
        })
    return thresholds


def get_rule_conditions(rule_kind):
    """{"RedRust_Disease": ["BrightSunshine", "HighTemperature"], ...}"""
    conditions = {}
    for disease, cls in sparql(rule_kind["requirements"]):
        conditions.setdefault(disease.name, []).append(cls.name)
    return {d: sorted(c) for d, c in conditions.items()}


def infer_supported_diseases(leaf, rule_kind):
    """Disease keys (e.g. "BlisterBlight_Disease") whose SWRL rule fires for the leaf."""
    return sorted(disease.name for row_leaf, disease in sparql(rule_kind["inference"])
                  if row_leaf == leaf)


def get_maturity_stages():
    """["YoungLeaf", "MatureLeaf"], ordered by stageOrder so the youngest stage comes first."""
    stages = []
    for cls, order in sparql(MATURITY_STAGES_QUERY):
        if not isinstance(order, int):
            raise ValueError(f"{cls.name}_Instance needs an integer stageOrder in the ontology, "
                             f"found {order!r}")
        stages.append((order, cls.name))
    return [name for _, name in sorted(stages)]


def get_disease_symptoms():
    """{"RedRust": ["ReddishHairySpot", "RustySpot", ...], ...}, from the symptom SWRL rules."""
    return {d.removesuffix("_Disease"): s for d, s in sorted(get_rule_conditions(SYMPTOM).items())}


def get_symptom_info():
    """{"RustySpot": ("Rusty spot", "Olive-green to red circular spots ..."), ...}"""
    return {cls.name: (str(label) if label else cls.name, str(comment) if comment else "")
            for cls, label, comment in sparql(SYMPTOM_INFO_QUERY)}


def get_incubation_periods():
    """{"BlisterBlight": "8-10 days from penetration to the first visible symptom ...", ...}"""
    return {disease_name(disease): str(period) for disease, period in sparql(INCUBATION_QUERY)}


def get_treatments():
    """{"RedRust": ["Use rust-resistant plant varieties where available.", ...], ...}"""
    treatments = {}
    for disease, _, text in sparql(TREATMENTS_QUERY):
        treatments.setdefault(disease_name(disease), []).append(str(text))
    return treatments


def get_matched_symptoms(symptom_names):
    """{"RedRust": ["RustySpot"], ...}: the symptoms of each symptom SWRL rule that fires
    for a leaf carrying the reported symptoms."""
    observed = [instance_of(name) for name in symptom_names]
    with temp_leaf(hasSymptom=observed) as leaf:
        matched = {}
        for row_leaf, disease, symptom in sparql(MATCHED_SYMPTOMS_QUERY):
            if row_leaf == leaf:
                matched.setdefault(disease_name(disease), []).append(symptom.name)
    return matched
