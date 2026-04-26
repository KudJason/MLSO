# MLSO Fork Changelog

**Base:** `origin/main` (fork point, December 2025)
**Current:** `feature/mlso-enhancements`

---

## Summary

This fork extends MLSO with modern ML paradigm coverage (2024–2026), SHACL validation, and formal property declarations. The changes fall into three categories: **new content added**, **existing content updated**, and **new files created**.

---

## New Property Declarations Added

### ObjectProperties

| Property | Domain | Range | Description |
|---|---|---|---|
| `mlso:basedOnModel` | `mls:Model` | `mls:Model` | Links an adapter to its base/foundation model |
| `mlso:distilledFrom` | `mls:Algorithm` | `mls:Algorithm` | Links a student to its teacher model |
| `mlso:distillsTo` | `mls:Algorithm` | `mls:Algorithm` | Inverse of `distilledFrom` |
| `mlso:wasPretrainedFrom` | `mls:Run` | `mls:Run` | Links a downstream run to its pretext run |
| `mlso:producesRepresentation` | `mls:Run` | `mls:Model` | Links a pretext run to the encoder it produces |
| `mlso:usesRepresentation` | `mls:Run` | `mls:Model` | Links a downstream run to the representation it uses |
| `mlso:realizedBy` | `skos:Concept` | `mls:Algorithm` | Links a taxonomy concept to its runtime instance |
| `mlso:hasEvaluationProcedure` | `mls:ModelEvaluation` | `mls:EvaluationProcedure` | Links an evaluation to its procedure |
| `mlso:characterizesDataset` | `mls:ModelEvaluation` | `mlso:DatasetCharacteristic` | Links an evaluation to the dataset characteristic it computes |
| `mlso:computedBy` | `mlso:DatasetCharacteristic` | `mls:Run` | Links a landmarker characteristic to the run that computed it |
| `mlso:hasContrastiveLossType` | Algorithm | `skos:Concept` | Type of contrastive loss (NTXentLoss, TripletLoss, etc.) |
| `mlso:hasFusionStrategy` | Algorithm | `skos:Concept` | Multi-modal fusion strategy |
| `mlso:hasModalityPairing` | Algorithm | `skos:Concept` | Which modalities are paired |
| `mlso:hasImageEncoder` | Algorithm | `mls:Algorithm` | Image encoder in multi-modal pipeline |
| `mlso:hasTextEncoder` | Algorithm | `mls:Algorithm` | Text encoder in multi-modal pipeline |
| `mlso:hasTeacherModel` | Algorithm | `mls:Algorithm` | Teacher model in distillation |
| `mlso:hasStudentModel` | Algorithm | `mls:Algorithm` | Student model in distillation |
| `mlso:hasEmbeddingModel` | Algorithm | `mls:Algorithm` | Embedding model in RAG |
| `mlso:hasAgentStrategy` | Algorithm | `skos:Concept` | Agent strategy (ReAct, etc.) |
| `mlso:hasPretrainTask` | `mls:Run` | `skos:Concept` | Pretext task in self-supervised learning |
| `mlso:hasDownstreamTask` | `mls:Run` | `skos:Concept` | Downstream task in self-supervised learning |

### DatatypeProperties

| Property | Domain | Range | Description |
|---|---|---|---|
| `mlso:hasLoraRank` | `mls:Model` | `xsd:int` | LoRA rank |
| `mlso:hasLoraAlpha` | `mls:Model` | `xsd:int` | LoRA alpha |
| `mlso:hasLoraDropout` | `mls:Model` | `xsd:float` | LoRA dropout |
| `mlso:hasTargetModules` | `mls:Model` | `xsd:string` | LoRA target modules |
| `mlso:hasTrainableParameterRatio` | `mls:Model` | `xsd:float` | Ratio of trainable params |
| `mlso:hasBaseModel` | `mls:Model` | `mls:Model` | Base model for adapter |
| `mlso:hasAdapterType` | `mls:Model` | `skos:Concept` | Type of adapter (LoRA, QLoRA, etc.) |
| `mlso:hasDistillationTemperature` | Algorithm | `xsd:float` | Distillation temperature |
| `mlso:hasDistillationAlpha` | Algorithm | `xsd:float` | Distillation alpha weight |
| `mlso:hasDistillationLoss` | Algorithm | `skos:Concept` | Distillation loss function |
| `mlso:hasContrastiveTemperature` | Algorithm | `xsd:float` | NT-Xent loss temperature |
| `mlso:hasProjectionDimension` | Algorithm | `xsd:int` | Projection head output dimension |
| `mlso:hasAugmentationStrategy` | Algorithm | `xsd:string` | Data augmentation pipeline |
| `mlso:hasFusionOperator` | Algorithm | `xsd:string` | Late fusion operator |
| `mlso:hasRetrievalMethod` | Algorithm | `xsd:string` | RAG retrieval method (dense/sparse/hybrid) |
| `mlso:hasTopK` | Algorithm | `xsd:int` | Top-K documents to retrieve |
| `mlso:hasChunkSize` | `mls:Data` | `xsd:int` | Knowledge base chunk size |
| `mlso:hasMaxIterations` | `mls:Run` | `xsd:int` | Max agent iterations |
| `mlso:hasLearningStage` | `mls:Run` | `xsd:string` | pretext or downstream |
| `mlso:hasForecastingHorizon` | `mls:Data` | `xsd:int` | Forecast horizon in periods |
| `mlso:hasLookbackWindow` | `mls:Data` | `xsd:int` | Lookback window size |
| `mlso:hasSeasonality` | `mls:Data` | `xsd:string` | Seasonality period |
| `mlso:hasFrequency` | `mls:Data` | `xsd:string` | Time-series frequency (D, H, min) |
| `mlso:hasImageWidth` | `mls:Data` | `xsd:int` | Image width in pixels |
| `mlso:hasImageHeight` | `mls:Data` | `xsd:int` | Image height in pixels |
| `mlso:hasColorChannels` | `mls:Data` | `xsd:int` | Number of color channels |
| `mlso:hasVocabularySize` | `mls:Data` | `xsd:int` | Text vocabulary size |
| `mlso:hasMaxSequenceLength` | `mls:Data` | `xsd:int` | Max text sequence length |
| `mlso:hasRowCount` | `mls:Dataset` | `xsd:long` | Number of rows |
| `mlso:hasFeatureCount` | `mls:Dataset` | `xsd:int` | Number of features |
| `mlso:hasTargetFeature` | `mls:Dataset` | `xsd:string` | Target column name |
| `mlso:hasDatasetSource` | `mls:Dataset` | `xsd:string` | Dataset source (kaggle, uci, etc.) |
| `mlso:hasEntryPoint` | `mls:Run` | `xsd:string` | Entry point script name |
| `mlso:hasLifecycleStage` | `mls:Run` | `xsd:string` | Lifecycle stage (active/deleted) |
| `mlso:hasSourceGitCommit` | `mls:Run` | `xsd:string` | Git commit hash |
| `mlso:hasParadigm` | `mls:Algorithm` | `xsd:string` | Training paradigm |
| `mlso:hasFramework` | `mls:Software` | `xsd:string` | ML framework (pytorch/sklearn) |
| `mlso:hasRole` | `mls:Algorithm` | `xsd:string` | Role in pipeline (student/teacher) |
| `mlso:hasFineTuningMethod` | `mls:Model` | `xsd:string` | Fine-tuning method |
| `mlso:hasEstimatorClass` | `mls:Algorithm` | `xsd:string` | Python estimator class name |
| `mlso:hasEstimatorName` | `mls:Algorithm` | `xsd:string` | Simple estimator name |

---

## New Evaluation Measure Individuals Added

| Metric | Category | Description |
|---|---|---|
| `MASE` | Time-series | Mean Absolute Scaled Error |
| `sMAPE` | Time-series | Symmetric MAPE |
| `OWA` | Time-series | Overall Weighted Average (M3 competition) |
| `FID` | Generative | Frechet Inception Distance |
| `ELBO` | Generative | Evidence Lower Bound (VAE/diffusion) |
| `CLIPScore` | Multi-modal | CLIP image-text alignment |
| `InceptionScore` | Generative | Inception Score for GANs |
| `BLEU` | NLP | Bilingual Evaluation Understudy |
| `ROUGE_L` | NLP | Longest Common Subsequence |
| `Perplexity` | Language | Language model perplexity |

---

## New Taxonomy Concepts Added

Following the original MLSO design pattern, new SKOS Concepts were added to taxonomy files to fill gaps in property ranges.

### `mlso_ml_algorithms.ttl` — Adapter & Distillation Concepts

| Concept | URI | Description |
|---|---|---|
| `LoRA` | `mlso/vocab/ml_algorithm/LoRA` | Low-Rank Adaptation — parameter-efficient fine-tuning |
| `QLoRA` | `mlso/vocab/ml_algorithm/QLoRA` | Quantized LoRA with 4-bit NormalFloat |
| `AdaLoRA` | `mlso/vocab/ml_algorithm/AdaLoRA` | Adaptive LoRA with importance-based rank allocation |
| `PrefixTuning` | `mlso/vocab/ml_algorithm/PrefixTuning` | Soft prompt tuning at the input layer |
| `KL Divergence Distillation` | `mlso/vocab/ml_algorithm/KL-divergence-distillation` | KL divergence as distillation loss |
| `MSE Distillation` | `mlso/vocab/ml_algorithm/MSE-distillation` | Mean squared error as distillation loss |

### `mlso_learning_methods.ttl` — Contrastive Loss & Pretext Task Concepts

| Concept | URI | Description |
|---|---|---|
| `NT-Xent Loss` | `mlso/vocab/learning_method/NTXentLoss` | Normalized Temperature-scaled Cross Entropy (SimCLR) |
| `Triplet Loss` | `mlso/vocab/learning_method/TripletLoss` | Anchor-positive-negative triplet loss |
| `MoCO Loss` | `mlso/vocab/learning_method/MoCOLoss` | Momentum Contrast loss |
| `SimCLR Loss` | `mlso/vocab/learning_method/SimCLR-loss` | SimCLR contrastive loss |
| `BYOL Loss` | `mlso/vocab/learning_method/BYOL-loss` | Bootstrap Your Own Latent loss |
| `Barlow Twins Loss` | `mlso/vocab/learning_method/BarlowTwins-loss` | Barlow Twins redundancy reduction loss |
| `SimSiam Loss` | `mlso/vocab/learning_method/SimSiam-loss` | Siamese similarity loss without negative pairs |
| `Rotation Prediction` | `mlso/vocab/learning_method/RotationPrediction` | Self-supervised pretext: predict image rotation |
| `Jigsaw Prediction` | `mlso/vocab/learning_method/JigsawPrediction` | Self-supervised pretext: solve jigsaw puzzle |

---

## Ontology Import Chain Added

`ml-onto.ttl` now declares `owl:imports` for three taxonomy files that were previously standalone and unreachable:

```turtle
<http://w3id.org/mlso> owl:imports <http://w3id.org/mlso/vocab/algorithm> ;
                                     <http://w3id.org/mlso/vocab/learning_method> ;
                                     <http://w3id.org/mlso/vocab/evaluation_measure> ;
```

---

## Existing Content Updated

### `mlso_ml_algorithms.ttl`

| Issue | Fix |
|---|---|
| `Adapter` concept had empty `skos:definition` | Added full definition describing parameter-efficient fine-tuning |
| Unicode smart quotes (`"`) in `skos:definition` fields | Replaced with standard ASCII quotes (`"`) |
| Algorithm taxonomy entries | Extended with distillation, diffusion, adapter fine-tuning variants |

### `mlso_estimation_procedures.ttl`

| Issue | Fix |
|---|---|
| Extraneous URL in `skos:prefLabel` | Removed stray URL, corrected syntax |

### `mlso_dataset_characteristics.ttl`

| Issue | Fix |
|---|---|
| Typo: `auto_corellation` | Corrected to `auto_correlation` |

---

## New Files Created

### SHACL Validation

| File | Description |
|---|---|
| `ontology/Validation/mlso_phase_shapes.ttl` | SHACL shapes covering Adapter, Knowledge Distillation, Diffusion, Contrastive Learning, Multi-Modal, Self-Supervised, RAG/Agent, and Evaluation Metrics |
| `ontology/Validation/example_instances.ttl` | Valid and invalid instance data (16 test cases) for SHACL validation |
| `ontology/Validation/extracted_structure.json` | Machine-readable extraction of all ontology classes and properties |
| `ontology/Validation/PHASE5_SHACL_REPORT.md` | Validation results: 9 valid instances pass, 7 invalid instances correctly fail |

### Algorithm Taxonomy

| File | Description |
|---|---|
| `ontology/Taxonomies/mlso_ml_task_types.ttl` | Task type taxonomy (new entries added) |

---

## New Documentation

| File | Content |
|---|---|
| `documentation/patch/PHASE1_PATCH_SUMMARY.md` | Data quality fixes and new evaluation metrics |
| `documentation/patch/PHASE2_PROPERTIES_SUMMARY.md` | Contrastive learning and multi-modal properties |
| `documentation/patch/PHASE3_RELATIONSHIPS_SUMMARY.md` | Pipeline lineage properties |
| `documentation/patch/PHASE4_PARADIGMS_SUMMARY.md` | RAG, Agent, and fine-tuning properties |

---

## Net Statistics

| Metric | Value |
|---|---|
| Files changed | 17 |
| Lines added (approx) | ~3,610 |
| Lines removed (approx) | ~406 |
| New property declarations | ~60 |
| New SHACL constraints | ~50 |
| New evaluation measure concepts | 10 |
| New taxonomy concepts added | 15 |
| New documentation files | 4 |

---

*Generated: 2026-04-24*
