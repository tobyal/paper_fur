# Actual relation deletion and restoration

All nine real interventions; deletion rejects conversion and restoration reproduces the original IDF.

| case_id | relation | source | target | conversion_rejected | restored_identical_IDF | actual_error |
| --- | --- | --- | --- | --- | --- | --- |
| 2193_19_54_128_409 | hostedBy | engineering:Window_004db7288e9ed4cbacd2 | engineering:Boundary_84c1b0004e7398b1c949 | True | True | ValueError('KG window requires one boundary host: Window_004db7288e9ed4cbacd2') |
| 2193_19_54_128_409 | bounds | engineering:Boundary_00e2da14aa2b8747ebb5 | engineering:v3_2_22_0 | True | True | ValueError('KG boundary requires one valid space owner: Boundary_00e2da14aa2b8747ebb5') |
| 2193_19_54_128_409 | pairedWith | engineering:Boundary_00e2da14aa2b8747ebb5 | engineering:Boundary_238303b2b6be5e1550fe | True | True | ValueError('KG pair is missing or nonreciprocal: Boundary_00e2da14aa2b8747ebb5') |
| 1196_26_63_131_358 | hostedBy | engineering:Window_00bd4d705d7b5c6907ae | engineering:Boundary_e01a6fe768ee5c6f7dbc | True | True | ValueError('KG window requires one boundary host: Window_00bd4d705d7b5c6907ae') |
| 1196_26_63_131_358 | bounds | engineering:Boundary_02204353188ef7614118 | engineering:v3_3_0_0 | True | True | ValueError('KG boundary requires one valid space owner: Boundary_02204353188ef7614118') |
| 1196_26_63_131_358 | pairedWith | engineering:Boundary_02204353188ef7614118 | engineering:Boundary_56da4eb8364ba99a5d9f | True | True | ValueError('KG pair is missing or nonreciprocal: Boundary_02204353188ef7614118') |
| 5914_33_53_142_380 | hostedBy | engineering:Window_00452904429ae3fdd865 | engineering:Boundary_5bac62dd133a3b353f43 | True | True | ValueError('KG window requires one boundary host: Window_00452904429ae3fdd865') |
| 5914_33_53_142_380 | bounds | engineering:Boundary_010410a18b9d636debc3 | engineering:v3_4_6_0 | True | True | ValueError('KG boundary requires one valid space owner: Boundary_010410a18b9d636debc3') |
| 5914_33_53_142_380 | pairedWith | engineering:Boundary_0173759d35d47230ba14 | engineering:Boundary_8a502278dd3beea1338d | True | True | ValueError('KG pair is missing or nonreciprocal: Boundary_0173759d35d47230ba14') |
