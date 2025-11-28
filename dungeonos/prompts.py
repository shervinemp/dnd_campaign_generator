# dungeonos/prompts.py

class GenesisPrompts:
    ARCHITECT_BASE = "Generate world settings for: {user_prompt}"
    ARCHITECT_RAG_SUFFIX = "\n\nBase the world on this source material:\n{doc_context}"

    CARTOGRAPHER_PROMPT = (
        "Generate 3 interconnected locations for a world with these settings: {description}. "
        "Tone: {tone}. Tech: {tech}. "
        "Ensure IDs are unique (e.g., 'loc_1'). Ensure 'connected_location_ids' references other generated IDs."
    )

    SOCIOLOGIST_PROMPT = (
        "Generate 2 NPCs for this world: {description}. "
        "They are located in these areas: {location_names}. "
        "Ensure one has a relationship with the other."
    )

class RuntimePrompts:
    NARRATE_SCENE = (
        "Context: {context}\n"
        "Action: {user_input}\n"
        "Mechanics Outcome: {narrative_context}\n"
        "Narrate what happens."
    )

    SUMMARIZE_SESSION = (
        "Summarize the following D&D session log into a concise paragraph preserving key events and clues:\n\n{history_text}"
    )

    AMBIENT_SCENE = (
        "Context: {context}\n"
        "Action: The player waits and listens.\n"
        "Narrate the ambient atmosphere, sensory details, or passing of time."
    )
