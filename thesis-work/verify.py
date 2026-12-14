import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ontology_queries as q

symptoms = {
    'BlisterBlight': {'TranslucentSpot', 'WhitePowderyProtrusion'},
    'GreyBlight': {'ConcentricRingPatch', 'GreySilveredCenter', 'BlackFruitingBodyDots'},
    'RedRust': {'RustySpot', 'ReddishHairySpot', 'StemDieback', 'YellowPatchVariegation'},
    'Cercosporella': {'SmallGreySpotBlackMargin', 'DiffuseSpotSpread', 'Defoliation'},
}
environment = {
    'BlisterBlight': {'HighHumidity', 'LowTemperature', 'MonsoonSeason'},
    'GreyBlight': {'HighHumidity', 'PlantStress'},
    'RedRust': {'BrightSunshine', 'HighTemperature'},
    'Cercosporella': {'HeavyMist'},
}
maturity = {
    'BlisterBlight': {'YoungLeaf'},
    'GreyBlight': {'MatureLeaf'},
    'RedRust': {'YoungLeaf', 'MatureLeaf'},
    'Cercosporella': {'MatureLeaf'},
}
months = {5, 6, 7, 9, 10, 11, 12}

def subsets(items):
    items = sorted(items)
    for count in range(len(items) + 1):
        yield from itertools.combinations(items, count)

groups = {}
for humidity, temperature, sunshine, month in itertools.product(
    [65, 79.9, 80, 87, 94.9, 95, 99],
    [15, 21, 24.9, 25, 30, 38],
    [0, 3, 5.9, 6, 9], range(1, 13)
):
    expected = {'LowTemperature' if temperature < 25 else 'HighTemperature'}
    for active, condition in [(humidity >= 80, 'HighHumidity'), (humidity >= 95, 'HeavyMist'),
                              (sunshine >= 6, 'BrightSunshine'), (month in months, 'MonsoonSeason')]:
        if active:
            expected.add(condition)
    found, _ = q.evaluate_weather(dict(humidityValue=humidity, temperatureValue=temperature,
                                      sunshineHours=sunshine, month=month))
    assert {x.name.removesuffix('_Instance') for x in found} == expected, (humidity, temperature, sunshine, month)
    groups['weather'] = groups.get('weather', 0) + 1

conditions = set().union(*environment.values()) | {'LeafWetnessLong'}
for active, stage in itertools.product(subsets(conditions), [None, 'YoungLeaf', 'MatureLeaf']):
    facts = [q.instance_of(x) for x in active]
    stages = [q.instance_of(stage)] if stage else []
    with q.temp_leaf(hasCondition=facts, hasMaturity=stages) as leaf:
        assert set(q.infer_supported_diseases(leaf, q.ENVIRONMENT)) == {
            d + '_Disease' for d, requires in environment.items() if requires <= set(active)
        }
        assert set(q.infer_supported_diseases(leaf, q.MATURITY)) == {
            d + '_Disease' for d, requires in maturity.items() if stage in requires
        }
        leaf_iri = leaf.iri
    assert q.ns.world[leaf_iri] is None
    groups['environment_maturity_cleanup'] = groups.get('environment_maturity_cleanup', 0) + 1

for observed in subsets(set().union(*symptoms.values())):
    expected = {d: sorted(x & set(observed)) for d, x in symptoms.items() if x & set(observed)}
    result = {d: sorted(s) for d, s in q.get_matched_symptoms(observed).items()}
    assert result == expected, (observed, result, expected)
    groups['symptoms'] = groups.get('symptoms', 0) + 1

assert {k.removesuffix('_Disease'): set(v) for k, v in q.get_rule_conditions(q.ENVIRONMENT).items()} == environment
assert {k.removesuffix('_Disease'): set(v) for k, v in q.get_rule_conditions(q.MATURITY).items()} == maturity
assert {k: set(v) for k, v in q.get_disease_symptoms().items()} == symptoms
assert {k: len(v) for k, v in q.get_treatments().items()} == {
    'BlisterBlight': 8, 'RedRust': 3, 'GreyBlight': 2, 'Cercosporella': 2, 'Healthy': 1
}
groups['metadata'] = 4
print(json.dumps(groups))
