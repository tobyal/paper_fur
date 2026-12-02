# Table 12. Public model transformation and simulation outcomes

Paper-compatible: 4/8 models, 8/16 simulation tasks; EGKR: 2/8 models, 4/16 tasks; total: 6/16 models and 12/32 tasks. Twenty tasks were not reached because model conversion stopped upstream; they are not solver failures. Runtime limit is the saved 1800 s final compatibility attempt. Earlier interrupted runtime attempts are recorded separately in C5_application_audit.json.

| Building | Input condition | Pipeline | Model status | Geometry | Semantic | IDF | Uniform simulation | Differential simulation | Actual failure reason |
|---|---|---|---|---|---|---|---|---|---|
| public_02 | original | Paper-compatible | Completed | Valid | Valid | Exported | Completed | Completed | None |
| public_02 | original | EGKR | Completed | Valid | Valid | Exported | Completed | Completed | None |
| public_02 | controlled_missing | Paper-compatible | Completed | Valid | Valid | Exported | Completed | Completed | None |
| public_02 | controlled_missing | EGKR | Completed | Valid | Valid | Exported | Completed | Completed | None |
| public_04 | original | Paper-compatible | Runtime limit | Not reached | Not reached | Not reached | Not reached | Not reached | RuntimeBudgetExceeded: final compatibility attempt exceeded 1800 seconds |
| public_04 | original | EGKR | Conversion failed | Not reached | Not reached | Not reached | Not reached | Not reached | GEOSException('TopologyException: unable to assign free hole to a shell at 0.00049999999998817657 -1.9254000000000033 0') |
| public_04 | controlled_missing | Paper-compatible | Runtime limit | Not reached | Not reached | Not reached | Not reached | Not reached | RuntimeBudgetExceeded: final compatibility attempt exceeded 1800 seconds |
| public_04 | controlled_missing | EGKR | Conversion failed | Not reached | Not reached | Not reached | Not reached | Not reached | GEOSException('TopologyException: unable to assign free hole to a shell at 0.00049999999998817657 -1.9254000000000033 0') |
| public_07 | original | Paper-compatible | Conversion failed | Not reached | Not reached | Not reached | Not reached | Not reached | ValueError('Thermal reconciliation would collapse topology: paper_2_463_0') |
| public_07 | original | EGKR | Conversion failed | Not reached | Not reached | Not reached | Not reached | Not reached | ValueError('Invalid MoosasModel: space IDs must be unique') |
| public_07 | controlled_missing | Paper-compatible | Conversion failed | Not reached | Not reached | Not reached | Not reached | Not reached | ValueError('Thermal reconciliation would collapse topology: paper_2_463_0') |
| public_07 | controlled_missing | EGKR | Conversion failed | Not reached | Not reached | Not reached | Not reached | Not reached | ValueError('Invalid MoosasModel: space IDs must be unique') |
| public_10 | original | Paper-compatible | Completed | Valid | Valid | Exported | Completed | Completed | None |
| public_10 | original | EGKR | Conversion failed | Not reached | Not reached | Not reached | Not reached | Not reached | AttributeError("'MultiPolygon' object has no attribute 'exterior'") |
| public_10 | controlled_missing | Paper-compatible | Completed | Valid | Valid | Exported | Completed | Completed | None |
| public_10 | controlled_missing | EGKR | Conversion failed | Not reached | Not reached | Not reached | Not reached | Not reached | AttributeError("'MultiPolygon' object has no attribute 'exterior'") |
