from dataclasses import dataclass,field,asdict
from typing import Any

@dataclass
class ModuleOutput:
    schema:str
    method:str
    payload:dict[str,Any]
    audit:dict[str,Any]=field(default_factory=dict)
    def to_dict(self):return asdict(self)

SCHEMAS={"m1":"BuildingGeometry/2","m2":"StructuralCandidates/2","m3":"SpaceEntities/2",
         "m4":"EngineeringRelations/2","m5":"EngineeringKnowledge/2","m6":"BuildingEnergyModel/2","m7":"PerformanceResults/2"}
