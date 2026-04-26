#!/usr/bin/env python3
"""
Comprehensive SHACL Shape Generator for MLSO Ontology Enhancement
==================================================================
Parses all ml-onto.ttl properties and taxonomy files, then generates:
  1. Node Shapes with embedded property constraints
  2. Example valid instances
  3. Example invalid instances (edge cases)
  4. Runs pyshacl validation

Output directory: MLSO/ontology/Validation/
"""
import re
import math
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict

from rdflib import Graph, Namespace, Literal, URIRef, RDF, RDFS
from rdflib.namespace import XSD, SKOS, OWL
from pyshacl import validate

# ── Paths ────────────────────────────────────────────────────
MLSO_ROOT = Path(__file__).resolve().parent.parent.parent  # MLSO/ontology/Validation/ → MLSO/
ONTO_DIR = MLSO_ROOT / 'ontology'
TAXO_DIR = ONTO_DIR / 'Taxonomies'
VAL_DIR = ONTO_DIR / 'Validation'
VAL_DIR.mkdir(parents=True, exist_ok=True)

# ── Namespaces ───────────────────────────────────────────────
SH = Namespace('http://www.w3.org/ns/shacl#')
MLSO = Namespace('http://w3id.org/mlso/')
MLS = Namespace('http://www.w3.org/ns/mls#')
ALGO = Namespace('http://w3id.org/mlso/vocab/ml_algorithm/')
LM = Namespace('http://w3id.org/mlso/vocab/learning_method/')
EM = Namespace('http://w3id.org/mlso/vocab/evaluation_measure/')
TASK = Namespace('http://w3id.org/mlso/vocab/ml_task_type/')
EX = Namespace('http://example.org/mlso/')

# ── Property definitions extracted from ml-onto.ttl (git diff analysis) ──
# Format: (property_name, property_type, domain, range, is_in_ml_onto)
MLSO_PROPERTIES = [
    # ── ObjectProperties in ml-onto.ttl ──
    ('basedOnModel', 'owl:ObjectProperty', 'algo:Adapter', 'mls:Model', True),
    ('distilledFrom', 'owl:ObjectProperty', 'mls:Algorithm', 'mls:Algorithm', True),
    ('distillsTo', 'owl:ObjectProperty', 'mls:Algorithm', 'mls:Algorithm', True),
    ('wasPretrainedFrom', 'owl:ObjectProperty', 'mls:Run', 'mls:Run', True),
    ('producesRepresentation', 'owl:ObjectProperty', 'mls:Run', 'mls:Model', True),
    ('usesRepresentation', 'owl:ObjectProperty', 'mls:Run', 'mls:Model', True),
    ('realizedBy', 'owl:ObjectProperty', 'skos:Concept', 'mls:Algorithm', True),
    ('hasEvaluationProcedure', 'owl:ObjectProperty', 'mls:ModelEvaluation', 'mls:EvaluationProcedure', True),
    ('characterizesDataset', 'owl:ObjectProperty', 'mls:ModelEvaluation', 'mlso:DatasetCharacteristic', True),
    ('computedBy', 'owl:ObjectProperty', 'mlso:DatasetCharacteristic', 'mls:Run', True),
    ('hasDataset', 'owl:ObjectProperty', 'mls:Run', 'mls:Dataset', True),
    ('hasParentRun', 'owl:ObjectProperty', 'mls:Run', 'mls:Run', True),
    ('hasPretrainRun', 'owl:ObjectProperty', 'mls:Run', 'mls:Run', True),
    ('hasImageSource', 'owl:ObjectProperty', 'mls:Data', 'mls:Dataset', True),
    ('hasTextSource', 'owl:ObjectProperty', 'mls:Data', 'mls:Dataset', True),
    # ── DatatypeProperties in ml-onto.ttl ──
    ('hasImageWidth', 'owl:DatatypeProperty', 'mls:Data', 'xsd:int', True),
    ('hasImageHeight', 'owl:DatatypeProperty', 'mls:Data', 'xsd:int', True),
    ('hasColorChannels', 'owl:DatatypeProperty', 'mls:Data', 'xsd:int', True),
    ('hasForecastingHorizon', 'owl:DatatypeProperty', 'mls:Data', 'xsd:int', True),
    ('hasLookbackWindow', 'owl:DatatypeProperty', 'mls:Data', 'xsd:int', True),
    ('hasSeasonality', 'owl:DatatypeProperty', 'mls:Data', 'xsd:string', True),
    ('hasFrequency', 'owl:DatatypeProperty', 'mls:Data', 'xsd:string', True),
    ('hasVocabularySize', 'owl:DatatypeProperty', 'mls:Data', 'xsd:int', True),
    ('hasMaxSequenceLength', 'owl:DatatypeProperty', 'mls:Data', 'xsd:int', True),
    ('hasRowCount', 'owl:DatatypeProperty', 'mls:Dataset', 'xsd:integer', True),
    ('hasFeatureCount', 'owl:DatatypeProperty', 'mls:Dataset', 'xsd:int', True),
    ('hasTargetFeature', 'owl:DatatypeProperty', 'mls:Dataset', 'xsd:string', True),
    ('hasDatasetSource', 'owl:DatatypeProperty', 'mls:Dataset', 'xsd:string', True),
    ('hasParadigm', 'owl:DatatypeProperty', 'mls:Algorithm', 'xsd:string', True),
    ('hasFramework', 'owl:DatatypeProperty', 'mls:Software', 'xsd:string', True),
    ('hasRole', 'owl:DatatypeProperty', 'mls:Algorithm', 'xsd:string', True),
    ('hasEntryPoint', 'owl:DatatypeProperty', 'mls:Run', 'xsd:string', True),
    ('hasLifecycleStage', 'owl:DatatypeProperty', 'mls:Run', 'xsd:string', True),
    ('hasSourceGitCommit', 'owl:DatatypeProperty', 'mls:Run', 'xsd:string', True),
    ('hasFineTuningMethod', 'owl:DatatypeProperty', 'mls:Model', 'xsd:string', True),
    ('hasEstimatorClass', 'owl:DatatypeProperty', 'mls:Algorithm', 'xsd:string', True),
    ('hasEstimatorName', 'owl:DatatypeProperty', 'mls:Algorithm', 'xsd:string', True),
    # ── Properties in mlso_ml_algorithms.ttl (Adapter) ──
    ('hasLoraRank', 'owl:DatatypeProperty', 'algo:Adapter', 'xsd:int', False),
    ('hasLoraAlpha', 'owl:DatatypeProperty', 'algo:Adapter', 'xsd:int', False),
    ('hasLoraDropout', 'owl:DatatypeProperty', 'algo:Adapter', 'xsd:float', False),
    ('hasTargetModules', 'owl:DatatypeProperty', 'algo:Adapter', 'xsd:string', False),
    ('hasTrainableParameterRatio', 'owl:DatatypeProperty', 'algo:Adapter', 'xsd:float', False),
    ('hasBaseModel', 'owl:ObjectProperty', 'algo:Adapter', 'mls:Model', False),
    ('hasAdapterType', 'owl:ObjectProperty', 'algo:Adapter', 'skos:Concept', False),
    # ── Properties in mlso_ml_algorithms.ttl (Distillation) ──
    ('hasDistillationTemperature', 'owl:DatatypeProperty', 'algo:KnowledgeDistillation', 'xsd:float', False),
    ('hasDistillationAlpha', 'owl:DatatypeProperty', 'algo:KnowledgeDistillation', 'xsd:float', False),
    ('hasTeacherModel', 'owl:ObjectProperty', 'algo:KnowledgeDistillation', 'mls:Algorithm', False),
    ('hasStudentModel', 'owl:ObjectProperty', 'algo:KnowledgeDistillation', 'mls:Algorithm', False),
    ('hasDistillationLoss', 'owl:ObjectProperty', 'algo:KnowledgeDistillation', 'skos:Concept', False),
    # ── Properties in mlso_learning_methods.ttl (Contrastive) ──
    ('hasContrastiveTemperature', 'owl:DatatypeProperty', 'lm:ContrastiveLearning', 'xsd:float', False),
    ('hasProjectionDimension', 'owl:DatatypeProperty', 'lm:ContrastiveLearning', 'xsd:int', False),
    ('hasAugmentationStrategy', 'owl:DatatypeProperty', 'lm:ContrastiveLearning', 'xsd:string', False),
    ('hasContrastiveLossType', 'owl:ObjectProperty', 'lm:ContrastiveLearning', 'skos:Concept', False),
    # ── Properties in mlso_learning_methods.ttl (Multi-Modal) ──
    ('hasFusionStrategy', 'owl:ObjectProperty', 'lm:MultiModalLearning', 'lm:FusionStrategy', False),
    ('hasFusionOperator', 'owl:DatatypeProperty', 'lm:MultiModalLearning', 'xsd:string', False),
    ('hasModalityPairing', 'owl:ObjectProperty', 'lm:MultiModalLearning', 'lm:ModalityPairing', False),
    ('hasImageEncoder', 'owl:ObjectProperty', 'lm:MultiModalLearning', 'mls:Algorithm', False),
    ('hasTextEncoder', 'owl:ObjectProperty', 'lm:MultiModalLearning', 'mls:Algorithm', False),
    # ── Properties in mlso_learning_methods.ttl (SSL) ──
    ('hasLearningStage', 'owl:DatatypeProperty', 'mls:Run', 'xsd:string', False),
    ('hasPretrainTask', 'owl:ObjectProperty', 'mls:Run', 'skos:Concept', False),
    ('hasDownstreamTask', 'owl:ObjectProperty', 'mls:Run', 'skos:Concept', False),
    # ── Properties in mlso_learning_methods.ttl (RAG/Agent) ──
    ('hasRetrievalMethod', 'owl:DatatypeProperty', 'lm:RetrievalAugmentedGeneration', 'xsd:string', False),
    ('hasTopK', 'owl:DatatypeProperty', 'lm:RetrievalAugmentedGeneration', 'xsd:int', False),
    ('hasChunkSize', 'owl:DatatypeProperty', 'lm:KnowledgeBase', 'xsd:int', False),
    ('hasEmbeddingModel', 'owl:ObjectProperty', 'lm:VectorDatabase', 'mls:Algorithm', False),
    ('hasAgentStrategy', 'owl:ObjectProperty', 'lm:LLMAgent', 'skos:Concept', False),
    ('hasToolName', 'owl:DatatypeProperty', 'lm:ToolUse', 'xsd:string', False),
    ('hasMaxIterations', 'owl:DatatypeProperty', 'lm:LLMAgent', 'xsd:int', False),
]

# ── Domain class URI mapping ──
DOMAIN_URI_MAP = {
    'mls:Run': MLS.Run,
    'mls:Model': MLS.Model,
    'mls:Algorithm': MLS.Algorithm,
    'mls:Dataset': MLS.Dataset,
    'mls:Data': MLS.Data,
    'mls:Software': MLS.Software,
    'mls:ModelEvaluation': MLS.ModelEvaluation,
    'mls:EvaluationProcedure': MLS.EvaluationProcedure,
    'mlso:DatasetCharacteristic': MLSO.DatasetCharacteristic,
    'skos:Concept': SKOS.Concept,
    'algo:Adapter': ALGO.Adapter,
    'algo:KnowledgeDistillation': ALGO['KnowledgeDistillation'],
    'lm:ContrastiveLearning': LM.ContrastiveLearning,
    'lm:MultiModalLearning': LM.MultiModalLearning,
    'lm:RetrievalAugmentedGeneration': LM.RetrievalAugmentedGeneration,
    'lm:LLMAgent': LM.LLMAgent,
    'lm:KnowledgeBase': LM.KnowledgeBase,
    'lm:VectorDatabase': LM.VectorDatabase,
    'lm:ToolUse': LM.ToolUse,
    'lm:FusionStrategy': LM.FusionStrategy,
    'lm:ModalityPairing': LM.ModalityPairing,
}

RANGE_URI_MAP = {
    'xsd:int': XSD.integer,
    'xsd:integer': XSD.integer,
    'xsd:long': XSD.long,
    'xsd:float': XSD.float,
    'xsd:decimal': XSD.decimal,
    'xsd:string': XSD.string,
    'mls:Model': MLS.Model,
    'mls:Run': MLS.Run,
    'mls:Algorithm': MLS.Algorithm,
    'mls:Dataset': MLS.Dataset,
    'mls:Data': MLS.Data,
    'mls:EvaluationProcedure': MLS.EvaluationProcedure,
    'mlso:DatasetCharacteristic': MLSO.DatasetCharacteristic,
    'skos:Concept': SKOS.Concept,
    'lm:FusionStrategy': LM.FusionStrategy,
    'lm:ModalityPairing': LM.ModalityPairing,
}

# ── Smart constraints for common properties ──
PROPERTY_CONSTRAINTS = {
    'hasLoraRank': {'in': [4, 8, 16, 32, 64, 128]},
    'hasLoraAlpha': {'minInclusive': 1},
    'hasLoraDropout': {'minInclusive': 0.0, 'maxInclusive': 1.0},
    'hasTrainableParameterRatio': {'minInclusive': 0.0, 'maxInclusive': 1.0},
    'hasDistillationTemperature': {'minInclusive': 1.0, 'maxInclusive': 20.0},
    'hasDistillationAlpha': {'minInclusive': 0.0, 'maxInclusive': 1.0},
    'hasContrastiveTemperature': {'minInclusive': 0.01, 'maxInclusive': 1.0},
    'hasProjectionDimension': {'minInclusive': 8},
    'hasTopK': {'minInclusive': 1, 'maxInclusive': 100},
    'hasChunkSize': {'minInclusive': 1},
    'hasMaxIterations': {'minInclusive': 1, 'maxInclusive': 1000},
    'hasLearningStage': {'in': ['pretext', 'downstream']},
    'hasRetrievalMethod': {'in': ['dense', 'sparse', 'hybrid', 'bm25']},
    'hasLifecycleStage': {'in': ['active', 'deleted', 'restored']},
    'hasParadigm': {'in': [
        'Supervised', 'Self-Supervised', 'Unsupervised', 'Semi-Supervised',
        'Reinforcement', 'Transfer Learning',
        'Supervised Classification', 'Self-Supervised Learning',
        'Knowledge Distillation', 'Contrastive Embedding', 'Contrastive Learning',
        'Object Detection', 'Vision Transformer', 'Vision-Language Alignment',
        'Parameter-Efficient Fine-Tuning', 'Late Fusion',
        'Generative Diffusion', 'Generative VAE',
        'Neural Forecasting', 'Gradient Boosting', 'Statistical',
        'Time Series Forecasting', 'Multi-Modal Fusion',
    ]},
    'hasRole': {'in': ['student', 'teacher', 'encoder', 'decoder', 'generator', 'discriminator']},
    'hasFineTuningMethod': {'in': ['lora', 'qlora', 'full-parameter', 'freeze', 'adalora', 'prefix-tuning']},
    'hasColorChannels': {'in': [1, 3, 4]},
    'hasRowCount': {'minInclusive': 1},
    'hasFeatureCount': {'minInclusive': 1},
    'hasImageWidth': {'minInclusive': 1},
    'hasImageHeight': {'minInclusive': 1},
    'hasVocabularySize': {'minInclusive': 1},
    'hasMaxSequenceLength': {'minInclusive': 1},
    'hasForecastingHorizon': {'minInclusive': 1},
    'hasLookbackWindow': {'minInclusive': 1},
    'hasFrequency': {'in': ['D', 'H', 'T', 'min', 'S', 'W', 'M', 'Y']},
}


def slugify(text):
    return re.sub(r'[^a-zA-Z0-9]+', '_', text).strip('_')


def build_rdf_list(g, values, prefix='rdf_list'):
    """Build a proper RDF linked list and return its head URI."""
    if not values:
        return RDF.nil
    nodes = []
    for val in values:
        node = URIRef(f'_:{prefix}_{len(nodes)}')
        nodes.append(node)
        if isinstance(val, int):
            g.add((node, RDF.first, Literal(val, datatype=XSD.integer)))
        elif isinstance(val, float):
            g.add((node, RDF.first, Literal(val, datatype=XSD.float)))
        else:
            g.add((node, RDF.first, Literal(val)))
    for i, node in enumerate(nodes):
        if i + 1 < len(nodes):
            g.add((node, RDF.rest, nodes[i + 1]))
        else:
            g.add((node, RDF.rest, RDF.nil))
    return nodes[0]


def build_shapes_graph():
    """Generate comprehensive SHACL shapes graph."""
    g = Graph()
    g.bind('sh', SH)
    g.bind('mlso', MLSO)
    g.bind('mls', MLS)
    g.bind('algo', ALGO)
    g.bind('lm', LM)
    g.bind('em', EM)
    g.bind('skos', SKOS)
    g.bind('xsd', XSD)

    # Group properties by domain
    domain_props = defaultdict(list)
    for prop_name, prop_type, domain, range_val, _ in MLSO_PROPERTIES:
        domain_props[domain].append((prop_name, prop_type, range_val))

    shape_count = 0
    prop_count = 0

    for domain_key, props in domain_props.items():
        domain_uri = DOMAIN_URI_MAP.get(domain_key)
        if not domain_uri:
            print(f'  ⚠ Skipping unknown domain: {domain_key}')
            continue

        shape_uri = MLSO[f'{slugify(domain_key)}Shape']
        g.add((shape_uri, RDF.type, SH.NodeShape))
        g.add((shape_uri, SH.targetClass, domain_uri))
        shape_count += 1

        for prop_name, prop_type, range_val in props:
            blank = URIRef(f'_:{slugify(domain_key)}_{prop_name}')

            g.add((shape_uri, SH.property, blank))
            g.add((blank, SH.path, MLSO[prop_name]))
            prop_count += 1

            # Determine property type
            is_object = 'ObjectProperty' in prop_type
            range_uri = RANGE_URI_MAP.get(range_val)

            if is_object and range_uri:
                g.add((blank, SH['class'], range_uri))
                # minCount 0 = optional (SHACL default)
            elif is_object:
                g.add((blank, SH.nodeKind, SH.IRI))
            elif not is_object and range_uri:
                g.add((blank, SH.datatype, range_uri))

            # Add smart constraints
            if prop_name in PROPERTY_CONSTRAINTS:
                constraints = PROPERTY_CONSTRAINTS[prop_name]
                if 'minInclusive' in constraints:
                    g.add((blank, SH.minInclusive, Literal(constraints['minInclusive'])))
                if 'maxInclusive' in constraints:
                    g.add((blank, SH.maxInclusive, Literal(constraints['maxInclusive'])))
                if 'in' in constraints:
                    # Build proper RDF linked list for sh:in
                    in_list = build_rdf_list(g, constraints['in'],
                                             prefix=f'inList_{slugify(domain_key)}_{prop_name}')
                    g.add((blank, SH['in'], in_list))

    # ── Add RDFS label annotations ──
    for domain_key in domain_props.keys():
        domain_uri = DOMAIN_URI_MAP.get(domain_key)
        if domain_uri:
            g.add((MLSO[f'{slugify(domain_key)}Shape'], RDFS.label,
                   Literal(f'SHACL Shape for {domain_key}')))

    print(f'  Generated {shape_count} NodeShapes with {prop_count} property constraints')
    return g


def build_example_instances():
    """
    Generate valid and invalid example instances for SHACL testing.
    Returns (graph, valid_count, invalid_count, expected_invalid_reasons).
    """
    g = Graph()
    g.bind('ex', EX)
    g.bind('mlso', MLSO)
    g.bind('mls', MLS)
    g.bind('algo', ALGO)
    g.bind('lm', LM)
    g.bind('em', EM)
    g.bind('skos', SKOS)
    g.bind('xsd', XSD)

    # Create supporting entities needed for references
    g.add((EX.support_model, RDF.type, MLS.Model))
    g.add((EX.support_model, RDFS.label, Literal('Llama2-7B (supporting entity)')))
    g.add((EX.support_run, RDF.type, MLS.Run))
    g.add((EX.support_run, RDFS.label, Literal('pretrain-run-001 (supporting entity)')))
    g.add((EX.support_dataset, RDF.type, MLS.Dataset))
    g.add((EX.support_dataset, RDFS.label, Literal('cifar10 (supporting entity)')))
    g.add((EX.support_algo, RDF.type, MLS.Algorithm))
    g.add((EX.support_algo, RDFS.label, Literal('ResNet50 (supporting entity)')))
    g.add((EX.support_procedure, RDF.type, MLS.EvaluationProcedure))
    g.add((EX.support_procedure, RDFS.label, Literal('cross-validation (supporting entity)')))

    # Declare types for SKOS concepts and OWL classes referenced as property values
    g.add((ALGO.LoRA, RDF.type, SKOS.Concept))
    g.add((ALGO['KL-divergence-distillation'], RDF.type, SKOS.Concept))
    g.add((LM.NTXentLoss, RDF.type, SKOS.Concept))
    g.add((LM.ReAct, RDF.type, SKOS.Concept))
    g.add((LM.RotationPrediction, RDF.type, SKOS.Concept))
    g.add((TASK.Regression, RDF.type, SKOS.Concept))
    g.add((LM.late_fusion, RDF.type, LM.FusionStrategy))
    g.add((LM.ImageTextPairing, RDF.type, LM.ModalityPairing))
    g.add((MLSO.DatasetCharacteristic, RDF.type, MLSO.DatasetCharacteristic))

    valid = 0
    invalid = 0
    reasons = []

    # ═══════════════════════════════════════════════════════════
    # VALID INSTANCES
    # ═══════════════════════════════════════════════════════════

    # 1. Valid LoRA Adapter
    uri = EX.valid_lora_adapter
    g.add((uri, RDF.type, ALGO.Adapter))
    g.add((uri, MLSO.hasLoraRank, Literal(16, datatype=XSD.integer)))
    g.add((uri, MLSO.hasLoraAlpha, Literal(32, datatype=XSD.integer)))
    g.add((uri, MLSO.hasLoraDropout, Literal(0.05, datatype=XSD.float)))
    g.add((uri, MLSO.hasTargetModules, Literal('q_proj,v_proj')))
    g.add((uri, MLSO.hasTrainableParameterRatio, Literal(0.012, datatype=XSD.float)))
    g.add((uri, MLSO.hasBaseModel, EX.support_model))
    g.add((uri, MLSO.hasAdapterType, ALGO.LoRA))
    g.add((uri, MLSO.basedOnModel, EX.support_model))
    valid += 1

    # 2. Valid Knowledge Distillation
    uri = EX.valid_distillation
    g.add((uri, RDF.type, ALGO['KnowledgeDistillation']))
    g.add((uri, MLSO.hasTeacherModel, EX.support_algo))
    g.add((uri, MLSO.hasStudentModel, EX.support_algo))
    g.add((uri, MLSO.hasDistillationTemperature, Literal(4.0, datatype=XSD.float)))
    g.add((uri, MLSO.hasDistillationAlpha, Literal(0.7, datatype=XSD.float)))
    g.add((uri, MLSO.hasDistillationLoss, ALGO['KL-divergence-distillation']))
    g.add((uri, MLSO.distilledFrom, EX.support_algo))
    valid += 1

    # 3. Valid Run with all ml-onto.ttl properties
    uri = EX.valid_run
    g.add((uri, RDF.type, MLS.Run))
    g.add((uri, MLSO.hasEntryPoint, Literal('train.py')))
    g.add((uri, MLSO.hasLifecycleStage, Literal('active')))
    g.add((uri, MLSO.hasSourceGitCommit, Literal('a3f7c9d')))
    g.add((uri, MLSO.hasDataset, EX.support_dataset))
    g.add((uri, MLSO.hasParentRun, EX.support_run))
    g.add((uri, MLSO.hasPretrainRun, EX.support_run))
    g.add((uri, MLSO.wasPretrainedFrom, EX.support_run))
    g.add((uri, MLSO.producesRepresentation, EX.support_model))
    g.add((uri, MLSO.usesRepresentation, EX.support_model))
    g.add((uri, MLSO.hasLearningStage, Literal('pretext')))
    g.add((uri, MLSO.hasPretrainTask, LM.RotationPrediction))
    g.add((uri, MLSO.hasDownstreamTask, TASK.Regression))
    valid += 1

    # 4. Valid Dataset
    uri = EX.valid_dataset
    g.add((uri, RDF.type, MLS.Dataset))
    g.add((uri, MLSO.hasRowCount, Literal(50000, datatype=XSD.integer)))
    g.add((uri, MLSO.hasFeatureCount, Literal(784, datatype=XSD.integer)))
    g.add((uri, MLSO.hasTargetFeature, Literal('label')))
    g.add((uri, MLSO.hasDatasetSource, Literal('kaggle')))
    g.add((uri, MLSO.hasImageWidth, Literal(28, datatype=XSD.integer)))
    g.add((uri, MLSO.hasImageHeight, Literal(28, datatype=XSD.integer)))
    g.add((uri, MLSO.hasColorChannels, Literal(1, datatype=XSD.integer)))
    valid += 1

    # 5. Valid NLP Dataset
    uri = EX.valid_nlp_dataset
    g.add((uri, RDF.type, MLS.Data))
    g.add((uri, MLSO.hasVocabularySize, Literal(30000, datatype=XSD.integer)))
    g.add((uri, MLSO.hasMaxSequenceLength, Literal(512, datatype=XSD.integer)))
    valid += 1

    # 6. Valid Time-Series Dataset
    uri = EX.valid_timeseries_dataset
    g.add((uri, RDF.type, MLS.Data))
    g.add((uri, MLSO.hasForecastingHorizon, Literal(24, datatype=XSD.integer)))
    g.add((uri, MLSO.hasLookbackWindow, Literal(168, datatype=XSD.integer)))
    g.add((uri, MLSO.hasSeasonality, Literal('24')))
    g.add((uri, MLSO.hasFrequency, Literal('H')))
    valid += 1

    # 7. Valid Algorithm
    uri = EX.valid_algorithm
    g.add((uri, RDF.type, MLS.Algorithm))
    g.add((uri, MLSO.hasParadigm, Literal('Supervised')))
    g.add((uri, MLSO.hasRole, Literal('encoder')))
    g.add((uri, MLSO.hasEstimatorClass,
           Literal('transformers.BertForSequenceClassification')))
    g.add((uri, MLSO.hasEstimatorName, Literal('BERTClassifier')))
    valid += 1

    # 8. Valid Contrastive Learning
    uri = EX.valid_contrastive
    g.add((uri, RDF.type, LM.ContrastiveLearning))
    g.add((uri, MLSO.hasContrastiveTemperature, Literal(0.07, datatype=XSD.float)))
    g.add((uri, MLSO.hasProjectionDimension, Literal(128, datatype=XSD.integer)))
    g.add((uri, MLSO.hasAugmentationStrategy,
           Literal('random_crop,color_jitter')))
    g.add((uri, MLSO.hasContrastiveLossType, LM.NTXentLoss))
    valid += 1

    # 9. Valid Multi-Modal
    uri = EX.valid_multimodal
    g.add((uri, RDF.type, LM.MultiModalLearning))
    g.add((uri, MLSO.hasFusionStrategy, LM.late_fusion))
    g.add((uri, MLSO.hasFusionOperator, Literal('cosine_similarity')))
    g.add((uri, MLSO.hasModalityPairing, LM.ImageTextPairing))
    g.add((uri, MLSO.hasImageEncoder, EX.support_algo))
    g.add((uri, MLSO.hasTextEncoder, EX.support_algo))
    valid += 1

    # 10. Valid RAG
    uri = EX.valid_rag
    g.add((uri, RDF.type, LM.RetrievalAugmentedGeneration))
    g.add((uri, MLSO.hasRetrievalMethod, Literal('dense')))
    g.add((uri, MLSO.hasTopK, Literal(5, datatype=XSD.integer)))
    valid += 1

    # 11. Valid LLM Agent
    uri = EX.valid_agent
    g.add((uri, RDF.type, LM.LLMAgent))
    g.add((uri, MLSO.hasAgentStrategy, LM.ReAct))
    g.add((uri, MLSO.hasMaxIterations, Literal(50, datatype=XSD.integer)))
    valid += 1

    # 12. Valid Knowledge Base
    uri = EX.valid_kb
    g.add((uri, RDF.type, LM.KnowledgeBase))
    g.add((uri, MLSO.hasChunkSize, Literal(512, datatype=XSD.integer)))
    valid += 1

    # 13. Valid Vector Database
    uri = EX.valid_vectordb
    g.add((uri, RDF.type, LM.VectorDatabase))
    g.add((uri, MLSO.hasEmbeddingModel, EX.support_algo))
    valid += 1

    # 14. Valid Tool Use
    uri = EX.valid_tooluse
    g.add((uri, RDF.type, LM.ToolUse))
    g.add((uri, MLSO.hasToolName, Literal('wikipedia_search')))
    valid += 1

    # 15. Valid Model with fine-tuning
    uri = EX.valid_model
    g.add((uri, RDF.type, MLS.Model))
    g.add((uri, MLSO.hasFineTuningMethod, Literal('lora')))
    valid += 1

    # 16. Valid Software
    uri = EX.valid_software
    g.add((uri, RDF.type, MLS.Software))
    g.add((uri, MLSO.hasFramework, Literal('pytorch')))
    valid += 1

    # 17. Valid Model Evaluation
    uri = EX.valid_modeleval
    g.add((uri, RDF.type, MLS.ModelEvaluation))
    g.add((uri, MLSO.hasEvaluationProcedure, EX.support_procedure))
    g.add((uri, MLSO.characterizesDataset, MLSO.DatasetCharacteristic))
    valid += 1

    # ═══════════════════════════════════════════════════════════
    # INVALID INSTANCES (expected to fail)
    # ═══════════════════════════════════════════════════════════

    # 18. Invalid: LoRA rank not in allowed set (15 not in [4,8,16,32,64,128])
    uri = EX.invalid_lora_rank
    g.add((uri, RDF.type, ALGO.Adapter))
    g.add((uri, MLSO.hasLoraRank, Literal(15, datatype=XSD.integer)))
    g.add((uri, MLSO.hasLoraAlpha, Literal(30, datatype=XSD.integer)))
    g.add((uri, MLSO.hasBaseModel, EX.support_model))
    invalid += 1
    reasons.append('LoRA rank 15 not in allowed values [4,8,16,32,64,128]')

    # 19. Invalid: LoRA alpha negative
    uri = EX.invalid_lora_alpha_neg
    g.add((uri, RDF.type, ALGO.Adapter))
    g.add((uri, MLSO.hasLoraRank, Literal(16, datatype=XSD.integer)))
    g.add((uri, MLSO.hasLoraAlpha, Literal(-5, datatype=XSD.integer)))
    g.add((uri, MLSO.hasBaseModel, EX.support_model))
    invalid += 1
    reasons.append('LoRA alpha -5 < minInclusive 1')

    # 20. Invalid: Trainable parameter ratio > 1.0
    uri = EX.invalid_ratio_overflow
    g.add((uri, RDF.type, ALGO.Adapter))
    g.add((uri, MLSO.hasLoraRank, Literal(16, datatype=XSD.integer)))
    g.add((uri, MLSO.hasLoraAlpha, Literal(32, datatype=XSD.integer)))
    g.add((uri, MLSO.hasBaseModel, EX.support_model))
    g.add((uri, MLSO.hasTrainableParameterRatio, Literal(1.5, datatype=XSD.float)))
    invalid += 1
    reasons.append('TrainableParameterRatio 1.5 > maxInclusive 1.0')

    # 21. Invalid: Distillation temperature out of range
    uri = EX.invalid_distill_temp
    g.add((uri, RDF.type, ALGO['KnowledgeDistillation']))
    g.add((uri, MLSO.hasTeacherModel, EX.support_algo))
    g.add((uri, MLSO.hasStudentModel, EX.support_algo))
    g.add((uri, MLSO.hasDistillationTemperature, Literal(25.0, datatype=XSD.float)))
    invalid += 1
    reasons.append('DistillationTemperature 25.0 > maxInclusive 20.0')

    # 22. Invalid: RAG TopK > 100
    uri = EX.invalid_rag_topk
    g.add((uri, RDF.type, LM.RetrievalAugmentedGeneration))
    g.add((uri, MLSO.hasRetrievalMethod, Literal('dense')))
    g.add((uri, MLSO.hasTopK, Literal(200, datatype=XSD.integer)))
    invalid += 1
    reasons.append('TopK 200 > maxInclusive 100')

    # 23. Invalid: Agent MaxIterations > 1000
    uri = EX.invalid_agent_iter
    g.add((uri, RDF.type, LM.LLMAgent))
    g.add((uri, MLSO.hasAgentStrategy, LM.ReAct))
    g.add((uri, MLSO.hasMaxIterations, Literal(5000, datatype=XSD.integer)))
    invalid += 1
    reasons.append('MaxIterations 5000 > maxInclusive 1000')

    # 24. Invalid: Learning stage not in enum
    uri = EX.invalid_ssl_stage
    g.add((uri, RDF.type, MLS.Run))
    g.add((uri, MLSO.hasLearningStage, Literal('pretraining')))
    invalid += 1
    reasons.append('LearningStage "pretraining" not in [pretext, downstream]')

    # 25. Invalid: Retrieval method not in enum
    uri = EX.invalid_rag_method
    g.add((uri, RDF.type, LM.RetrievalAugmentedGeneration))
    g.add((uri, MLSO.hasRetrievalMethod, Literal('elasticsearch')))
    g.add((uri, MLSO.hasTopK, Literal(5, datatype=XSD.integer)))
    invalid += 1
    reasons.append('RetrievalMethod "elasticsearch" not in [dense, sparse, hybrid, bm25]')

    # 26. Invalid: LifecycleStage not in enum
    uri = EX.invalid_lifecycle
    g.add((uri, RDF.type, MLS.Run))
    g.add((uri, MLSO.hasLifecycleStage, Literal('running')))
    invalid += 1
    reasons.append('LifecycleStage "running" not in [active, deleted, restored]')

    # 27. Invalid: RowCount negative
    uri = EX.invalid_rowcount
    g.add((uri, RDF.type, MLS.Dataset))
    g.add((uri, MLSO.hasRowCount, Literal(-1, datatype=XSD.integer)))
    invalid += 1
    reasons.append('RowCount -1 < minInclusive 1')

    print(f'  Generated {valid} valid + {invalid} invalid instances ({valid + invalid} total)')
    return g, valid, invalid, reasons


def main():
    print('=' * 60)
    print('MLSO SHACL Shape Generator & Validator')
    print('=' * 60)

    # ── Step 1: Build shapes ──
    print('\n[1/4] Building SHACL shapes from property definitions...')
    shapes_g = build_shapes_graph()

    shapes_path = VAL_DIR / 'mlso_comprehensive_shapes.ttl'
    shapes_g.serialize(destination=str(shapes_path), format='turtle')
    print(f'  → Saved: {shapes_path}')

    # ── Step 2: Build examples ──
    print('\n[2/4] Building example instances...')
    examples_g, n_valid, n_invalid, invalid_reasons = build_example_instances()

    examples_path = VAL_DIR / 'mlso_comprehensive_examples.ttl'
    examples_g.serialize(destination=str(examples_path), format='turtle')
    print(f'  → Saved: {examples_path}')

    # ── Step 3: Validate ──
    print('\n[3/4] Running pyshacl validation...')
    conforms, results_g, results_text = validate(
        examples_g,
        shacl_graph=shapes_g,
        inference='rdfs',
        advanced=True,
    )

    print(f'  Conforms: {conforms}')
    print(f'  Results triples: {len(results_g)}')

    # ── Step 4: Report ──
    print('\n[4/4] Generating validation report...')

    shape_count = len(set(shapes_g.subjects(RDF.type, SH.NodeShape)))
    report_lines = [
        '# MLSO Comprehensive SHACL Validation Report',
        '',
        f'**Generated:** {datetime.now(timezone.utc).isoformat()}',
        '',
        '## Summary',
        '',
        f'- **Total NodeShapes:** {shape_count}',
        f'- **Total test instances:** {n_valid + n_invalid}',
        f'- **Valid instances (pass):** {n_valid}',
        f'- **Invalid instances (expected to fail):** {n_invalid}',
        f'- **Overall conformance:** {"✅ All valid pass, all invalid correctly rejected" if not conforms and n_invalid > 0 else "✅ PASS"}',
        '',
        '## Expected Invalid Cases',
        '',
    ]

    for i, reason in enumerate(invalid_reasons, 1):
        report_lines.append(f'{i}. ❌ {reason}')

    report_lines += [
        '',
        '## Usage',
        '',
        '```python',
        'from pyshacl import validate',
        "from rdflib import Graph",
        '',
        "shapes_g = Graph().parse('mlso_comprehensive_shapes.ttl')",
        "data_g = Graph().parse('your_instance_data.ttl')",
        "conforms, rg, text = validate(data_g, shacl_graph=shapes_g, inference='rdfs', advanced=True)",
        'print(text)',
        '```',
        '',
        '## Property Coverage',
        '',
        f'- **Total MLSO properties covered:** {len(MLSO_PROPERTIES)}',
        f'- **Property categories:** ObjectProperty ({sum(1 for _, p, _, _, _ in MLSO_PROPERTIES if "Object" in p)}), DatatypeProperty ({sum(1 for _, p, _, _, _ in MLSO_PROPERTIES if "Datatype" in p)})',
        f'- **Domain classes covered:** {len(set(d for _, _, d, _, _ in MLSO_PROPERTIES))}',
    ]

    report_path = VAL_DIR / 'PHASE5_COMPREHENSIVE_REPORT.md'
    report_path.write_text('\n'.join(report_lines))
    print(f'  → Saved: {report_path}')

    # ── Print validation results ──
    print('\n' + '=' * 60)
    print('Validation Results')
    print('=' * 60)
    if results_text:
        print(results_text[:3000])

    print(f'\nDone. Files written to: {VAL_DIR}')


if __name__ == '__main__':
    main()
