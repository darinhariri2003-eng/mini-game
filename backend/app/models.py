from pydantic import BaseModel, FiniteFloat


class InputPayload(BaseModel):
    mx: FiniteFloat = 0.0
    my: FiniteFloat = 0.0


class SpawnPayload(BaseModel):
    enemy_type: str = "goblin"


class AIQueryPayload(BaseModel):
    query: str = ""