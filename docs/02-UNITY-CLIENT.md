# Project 2 — Unity client for the NPC backend

## What it does

`unity-npc-client/Scripts/NPCChatClient.cs` sends a JSON POST to `{baseUrl}/npc/chat` using `UnityWebRequest`, parses the JSON reply, and shows text in **TextMeshPro**. Optional **typing effect** and **loading indicator**.

## Request and response shape

Request body (must match backend `ChatRequest`):

```json
{
  "npc_id": "guard_1",
  "message": "Hello"
}
```

Response (`ChatResponse`):

```json
{
  "npc_id": "guard_1",
  "reply": "...",
  "memories_used": 3
}
```

## Unity setup

1. Create a UI Canvas with:
   - `TMP_InputField` for the player
   - `TMP_Text` for NPC dialogue
   - Optional: a small `GameObject` (spinner/panel) as loading indicator
2. Add an empty GameObject, attach `NPCChatClient`.
3. Wire references in the Inspector:
   - **Base URL**: `http://127.0.0.1:8000` (or your LAN IP for device testing)
   - **NPC ID**: e.g. `guard_1`
   - Drag UI references
4. Add a **Button** `OnClick` → `NPCChatClient.SendPlayerMessage`.
5. **TextMeshPro**: Import TMP essentials if prompted.

## Platform networking notes

- **Android / iOS**: use `http://10.0.2.2:8000` (Android emulator) or your machine’s LAN IP; HTTPS may be required on device builds.
- **Cleartext HTTP**: On Android 9+ you may need a network security config for HTTP during dev.

## Error handling (what the script covers)

- `UnityWebRequest.Result.Success` check
- JSON parse failures surface raw body snippet
- Timeout via `UnityWebRequest.timeout`

## End-to-end flow

1. Start FastAPI NPC backend on port 8000.
2. Enter text in TMP input → Send.
3. Client POSTs JSON → server runs RAG + LLM → returns `reply`.
4. UI shows reply (with optional typing animation).

## Concepts demonstrated

- Async gameplay-friendly pattern via **coroutines** (Unity’s common approach to web I/O)
- Loose coupling between game UI and backend schema
- Reusable component: change `npcId` per instance or drive from a ScriptableObject (your extension)
