using System;
using System.Collections;
using System.Text;
using TMPro;
using UnityEngine;
using UnityEngine.Networking;

/// <summary>
/// Posts player lines to a FastAPI /npc/chat endpoint and shows the reply in TMP.
/// Attach to a GameObject with UI references; set baseUrl to your backend (e.g. http://localhost:8000).
/// </summary>
public class NPCChatClient : MonoBehaviour
{
    [Header("Backend")]
    [SerializeField] private string baseUrl = "http://localhost:8000";
    [SerializeField] private string npcId = "guard_1";
    [SerializeField] private float requestTimeoutSeconds = 30f;

    [Header("UI")]
    [SerializeField] private TMP_InputField playerInput;
    [SerializeField] private TMP_Text npcDialogueLabel;
    [SerializeField] private GameObject loadingIndicator;

    [Header("Typing effect")]
    [SerializeField] private bool useTypingEffect = true;
    [SerializeField] private float typingDelaySeconds = 0.02f;

    private Coroutine _typingRoutine;

    private void Awake()
    {
        if (loadingIndicator != null)
            loadingIndicator.SetActive(false);
    }

    /// <summary>Call from a Send button OnClick.</summary>
    public void SendPlayerMessage()
    {
        if (playerInput == null || string.IsNullOrWhiteSpace(playerInput.text))
            return;
        StartCoroutine(SendChatCoroutine(playerInput.text.Trim()));
    }

    private IEnumerator SendChatCoroutine(string message)
    {
        if (loadingIndicator != null)
            loadingIndicator.SetActive(true);

        var url = $"{baseUrl.TrimEnd('/')}/npc/chat";
        var payload = $"{{\"npc_id\":\"{EscapeJson(npcId)}\",\"message\":\"{EscapeJson(message)}\"}}";
        var bodyRaw = Encoding.UTF8.GetBytes(payload);

        using var req = new UnityWebRequest(url, UnityWebRequest.kHttpVerbPOST);
        req.uploadHandler = new UploadHandlerRaw(bodyRaw);
        req.downloadHandler = new DownloadHandlerBuffer();
        req.SetRequestHeader("Content-Type", "application/json");
        req.timeout = Mathf.RoundToInt(requestTimeoutSeconds);

        yield return req.SendWebRequest();

        if (loadingIndicator != null)
            loadingIndicator.SetActive(false);

        if (req.result != UnityWebRequest.Result.Success)
        {
            ShowNpcText($"[Error] {req.error}\n{req.downloadHandler?.text}");
            yield break;
        }

        var json = req.downloadHandler.text;
        if (!TryParseChatResponse(json, out var reply))
        {
            ShowNpcText($"[Parse error] Raw: {json}");
            yield break;
        }

        ShowNpcText(reply);
    }

    private void ShowNpcText(string fullText)
    {
        if (_typingRoutine != null)
            StopCoroutine(_typingRoutine);

        if (npcDialogueLabel == null)
            return;

        if (!useTypingEffect || typingDelaySeconds <= 0f)
        {
            npcDialogueLabel.text = fullText;
            return;
        }

        _typingRoutine = StartCoroutine(TypeText(fullText));
    }

    private IEnumerator TypeText(string fullText)
    {
        npcDialogueLabel.text = string.Empty;
        var wait = new WaitForSeconds(typingDelaySeconds);
        foreach (var c in fullText)
        {
            npcDialogueLabel.text += c;
            yield return wait;
        }
        _typingRoutine = null;
    }

    private static string EscapeJson(string s)
    {
        if (string.IsNullOrEmpty(s)) return string.Empty;
        return s.Replace("\\", "\\\\").Replace("\"", "\\\"").Replace("\n", "\\n").Replace("\r", string.Empty);
    }

    [Serializable]
    private class ChatResponseDto
    {
        public string npc_id;
        public string reply;
        public int memories_used;
    }

    private static bool TryParseChatResponse(string json, out string reply)
    {
        reply = string.Empty;
        try
        {
            var dto = JsonUtility.FromJson<ChatResponseDto>(json);
            if (dto == null || string.IsNullOrEmpty(dto.reply))
                return false;
            reply = dto.reply;
            return true;
        }
        catch
        {
            return false;
        }
    }
}
