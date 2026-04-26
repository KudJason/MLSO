# MLSO Comprehensive SHACL Validation Report

**Generated:** 2026-04-26T22:04:38.698032+00:00

## Summary

- **Total NodeShapes:** 18
- **Total test instances:** 27
- **Valid instances (pass):** 17
- **Invalid instances (expected to fail):** 10
- **Overall conformance:** ✅ All valid pass, all invalid correctly rejected

## Expected Invalid Cases

1. ❌ LoRA rank 15 not in allowed values [4,8,16,32,64,128]
2. ❌ LoRA alpha -5 < minInclusive 1
3. ❌ TrainableParameterRatio 1.5 > maxInclusive 1.0
4. ❌ DistillationTemperature 25.0 > maxInclusive 20.0
5. ❌ TopK 200 > maxInclusive 100
6. ❌ MaxIterations 5000 > maxInclusive 1000
7. ❌ LearningStage "pretraining" not in [pretext, downstream]
8. ❌ RetrievalMethod "elasticsearch" not in [dense, sparse, hybrid, bm25]
9. ❌ LifecycleStage "running" not in [active, deleted, restored]
10. ❌ RowCount -1 < minInclusive 1

## Usage

```python
from pyshacl import validate
from rdflib import Graph

shapes_g = Graph().parse('mlso_comprehensive_shapes.ttl')
data_g = Graph().parse('your_instance_data.ttl')
conforms, rg, text = validate(data_g, shacl_graph=shapes_g, inference='rdfs', advanced=True)
print(text)
```

## Property Coverage

- **Total MLSO properties covered:** 68
- **Property categories:** ObjectProperty (29), DatatypeProperty (39)
- **Domain classes covered:** 18