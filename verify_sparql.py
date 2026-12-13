"""Independent check of ontology_queries.py against the rules as documented in the thesis."""
import itertools, sys, time
sys.path.insert(0, ".")
import ontology_queries as q

# ---- expected knowledge, written by hand from the thesis tables (independent of the ontology)
THRESH = {  # condition: list of (reading, op, bound)
    "HighHumidity": [("humidity", ">=", 80)],
    "LowTemperature": [("temperature", "<", 25)],
    "HighTemperature": [("temperature", ">=", 25)],
    "BrightSunshine": [("sunshine", ">=", 6)],
    "HeavyMist": [("humidity", ">=", 95)],
    "LeafWetnessLong": [("leafWetness", ">=", 8)],   # no leaf-wetness reading is supplied
    "MonsoonSeason": [("month", "in", {5, 6, 7, 9, 10, 11, 12})],
}
ENV = {"BlisterBlight": {"HighHumidity", "LowTemperature", "MonsoonSeason"},
       "RedRust": {"BrightSunshine", "HighTemperature"},
       "GreyBlight": {"HighHumidity", "PlantStress"},
       "Cercosporella": {"HeavyMist"}}
MAT = {"BlisterBlight": {"YoungLeaf"}, "RedRust": {"YoungLeaf", "MatureLeaf"},
       "GreyBlight": {"MatureLeaf"}, "Cercosporella": {"MatureLeaf"}}
SYM = {"BlisterBlight": {"TranslucentSpot", "WhitePowderyProtrusion"},
       "RedRust": {"RustySpot", "ReddishHairySpot", "YellowPatchVariegation", "StemDieback"},
       "GreyBlight": {"ConcentricRingPatch", "GreySilveredCenter", "BlackFruitingBodyDots"},
       "Cercosporella": {"SmallGreySpotBlackMargin", "DiffuseSpotSpread", "Defoliation"}}
ALL_COND = ["HighHumidity", "LowTemperature", "HighTemperature", "BrightSunshine",
            "PlantStress", "LeafWetnessLong", "PoorAirCirculation", "HeavyMist", "MonsoonSeason"]
OPS = {">=": lambda a, b: a >= b, "<": lambda a, b: a < b, "in": lambda a, b: a in b}
res = {}
def report(name, n, bad):
    res[name] = (n, len(bad)); print(f"{name}: {n} cases, {len(bad)} mismatches", flush=True)
    for b in bad[:5]: print("   ", b)
def count_leaves():
    return len(list(q.ns.LeafInstance.instances()))

leaves_before = count_leaves()

# 1. weather -> conditions
bad = []; n = 0
for h, t, s, m in itertools.product([40, 79.9, 80, 85, 94.9, 95, 100], [15, 24.9, 25, 28, 30, 35], [0, 2, 5.9, 6, 8], range(1, 13)):
    got, _ = q.evaluate_weather({"humidityValue": h, "temperatureValue": t, "sunshineHours": s, "month": m})
    got = {c.name.removesuffix("_Instance") for c in got}
    vals = {"humidity": h, "temperature": t, "sunshine": s, "month": m}
    exp = {c for c, bs in THRESH.items() if all(r in vals and OPS[o](vals[r], b) for r, o, b in bs)}
    n += 1
    if got != exp: bad.append((h, t, s, sorted(got), sorted(exp)))
report("weather -> conditions", n, bad)

# 2. environmental + maturity rule inference over every combination of conditions and maturity
bad = []; n = 0
for k in range(len(ALL_COND) + 1):
    for conds in itertools.combinations(ALL_COND, k):
        for mat in (None, "YoungLeaf", "MatureLeaf"):
            facts = {"hasCondition": [q.instance_of(c) for c in conds]}
            if mat: facts["hasMaturity"] = [q.instance_of(mat)]
            with q.temp_leaf(**facts) as leaf:
                env = {d.removesuffix("_Disease") for d in q.infer_supported_diseases(leaf, q.ENVIRONMENT)}
                mt = {d.removesuffix("_Disease") for d in q.infer_supported_diseases(leaf, q.MATURITY)}
            exp_env = {d for d, need in ENV.items() if need <= set(conds)}
            exp_mt = {d for d, m in MAT.items() if mat in m}
            n += 1
            if env != exp_env or mt != exp_mt: bad.append((conds, mat, sorted(env), sorted(exp_env), sorted(mt), sorted(exp_mt)))
report("environment + maturity rules", n, bad)

# 3. symptom rules over every subset of the 12 symptoms
allsym = sorted(set().union(*SYM.values()))
bad = []; n = 0
for k in range(len(allsym) + 1):
    for sub in itertools.combinations(allsym, k):
        got = {d: set(v) for d, v in q.get_matched_symptoms(sub).items()}
        exp = {d: set(sub) & s for d, s in SYM.items() if set(sub) & s}
        n += 1
        if got != exp: bad.append((sub, got, exp))
report("symptom rules", n, bad)

# 4. rule bodies read from the ontology equal the documented knowledge
bad = []
env = {d.removesuffix("_Disease"): set(c) for d, c in q.get_rule_conditions(q.ENVIRONMENT).items()}
mat = {d.removesuffix("_Disease"): set(c) for d, c in q.get_rule_conditions(q.MATURITY).items()}
sym = {d: set(c) for d, c in q.get_disease_symptoms().items()}
if env != ENV: bad.append(("env", env))
if mat != MAT: bad.append(("mat", mat))
if sym != SYM: bad.append(("sym", sym))
report("rule bodies", 3, bad)

# 5. treatments
tr = q.get_treatments(); bad = []
if set(tr) != set(ENV) | {"Healthy"}: bad.append(("diseases", sorted(tr)))
if any(not v or any(not x.strip() for x in v) for v in tr.values()): bad.append("empty step")
print("   treatment steps per disease:", {k: len(v) for k, v in tr.items()}, "total", sum(len(v) for v in tr.values()))
report("treatments", len(tr), bad)

# 6. clean-up: no temporary leaves left behind
after = count_leaves()
report("clean-up (leaf individuals before/after)", 1, [] if after == leaves_before else [(leaves_before, after)])
print("leaves before/after:", leaves_before, after)
print("TOTAL cases:", sum(n for n, _ in res.values()), "mismatches:", sum(b for _, b in res.values()))