from dataclasses import dataclass


@dataclass(frozen=True)
class NPCProfile:
    npc_id: str
    name: str
    personality_traits: str
    backstory: str


DEFAULT_NPCS: dict[str, NPCProfile] = {
    "guard_1": NPCProfile(
        npc_id="guard_1",
        name="Captain Aldric",
        personality_traits="Stoic, duty-bound, suspicious of strangers, dry humor.",
        backstory="Veteran of the border wars; protects the east gate and remembers every face.",
    ),
    "merchant_2": NPCProfile(
        npc_id="merchant_2",
        name="Mira Coinwright",
        personality_traits="Charming negotiator, gossip, always hunting for a deal.",
        backstory="Runs a stall near the fountain; trades in spices and rumors.",
    ),
}


def get_npc_or_default(npc_id: str) -> NPCProfile:
    if npc_id in DEFAULT_NPCS:
        return DEFAULT_NPCS[npc_id]
    return NPCProfile(
        npc_id=npc_id,
        name=f"NPC {npc_id}",
        personality_traits="Neutral, helpful, observant.",
        backstory="A resident of the world with no special record yet.",
    )
