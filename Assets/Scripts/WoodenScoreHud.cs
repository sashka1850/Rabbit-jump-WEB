using UnityEngine;
using UnityEngine.UI;

public sealed class WoodenScoreHud : MonoBehaviour
{
    private static readonly Color Ivory = new Color32(255, 238, 209, 255);
    private static readonly Color Gold = new Color32(255, 191, 82, 255);
    private Canvas canvas;
    private RectTransform board;
    private Text scoreLabel;
    private Text recordLabel;
    private Text scoreValue;
    private Text recordValue;
    private float scoreFlash;
    private float recordFlash;

    public void Initialize(Canvas hudCanvas, int score, int record)
    {
        canvas = hudCanvas;
        board = WoodenUi.CreatePanel("Score and record", canvas.transform, new Vector2(156f, 65f));
        board.anchorMin = board.anchorMax = Vector2.one;
        board.pivot = Vector2.one;
        WoodenUi.Block("Divider", board, new Vector2(137f, 2f), Vector2.zero, new Color32(53, 19, 15, 255));

        Font font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
        recordLabel = CreateText(string.Empty, font, new Vector2(-35f, 15f), 16, Ivory, TextAnchor.MiddleLeft, 70f);
        scoreLabel = CreateText(string.Empty, font, new Vector2(-35f, -15f), 16, Ivory, TextAnchor.MiddleLeft, 70f);
        recordValue = CreateText(record.ToString(), font, new Vector2(34f, 15f), 25, Gold,
            TextAnchor.MiddleRight, 62f);
        scoreValue = CreateText(score.ToString(), font, new Vector2(34f, -15f), 25, Ivory,
            TextAnchor.MiddleRight, 62f);
        RunLanguage.Changed += RefreshLanguage;
        RefreshLanguage();
        LateUpdate();
    }

    private void OnDestroy()
    {
        RunLanguage.Changed -= RefreshLanguage;
    }

    private void RefreshLanguage()
    {
        recordLabel.text = RunLanguage.Get("РЕКОРД", "BEST");
        scoreLabel.text = RunLanguage.Get("СЧЁТ", "SCORE");
    }

    public void SetScores(int score, int record, bool newRecord)
    {
        scoreValue.text = score.ToString();
        recordValue.text = record.ToString();
        scoreFlash = 1f;
        if (newRecord)
        {
            recordFlash = 1f;
        }
    }

    private void LateUpdate()
    {
        if (board == null)
        {
            return;
        }

        Rect safe = Screen.safeArea;
        float scale = canvas.scaleFactor;
        board.anchoredPosition = new Vector2(-(Screen.width - safe.xMax) / scale - 15f,
            -(Screen.height - safe.yMax) / scale - 13f);

        scoreFlash = Mathf.MoveTowards(scoreFlash, 0f, Time.unscaledDeltaTime * 4f);
        recordFlash = Mathf.MoveTowards(recordFlash, 0f, Time.unscaledDeltaTime * 3f);
        scoreValue.color = Color.Lerp(Ivory, Gold, scoreFlash);
        recordValue.color = Color.Lerp(Gold, Color.white, recordFlash);
    }

    private Text CreateText(string value, Font font, Vector2 position, int size, Color color,
        TextAnchor alignment, float width)
    {
        RectTransform rect = WoodenUi.Rect(value, board, new Vector2(width, 28f), position);
        var label = rect.gameObject.AddComponent<Text>();
        label.text = value;
        label.font = font;
        label.fontStyle = FontStyle.Bold;
        label.fontSize = size;
        label.resizeTextForBestFit = alignment == TextAnchor.MiddleRight;
        label.resizeTextMinSize = 12;
        label.resizeTextMaxSize = size;
        label.alignment = alignment;
        label.color = color;
        label.raycastTarget = false;
        WoodenUi.AddTextShadow(label);
        return label;
    }
}

internal static class WoodenUi
{
    internal static RectTransform CreatePanel(string name, Transform parent, Vector2 size)
    {
        Image board = Block(name, parent, size, Vector2.zero, new Color32(107, 48, 34, 255));
        var shadow = board.gameObject.AddComponent<Shadow>();
        shadow.effectColor = new Color32(26, 10, 8, 195);
        shadow.effectDistance = new Vector2(0f, -5f);

        RectTransform root = board.rectTransform;
        // Short, subtly uneven highlights echo the pixels in the wooden game platforms.
        int lineCount = Mathf.Clamp(Mathf.RoundToInt(size.y / 5f), 1, 36);
        for (int i = 0; i < lineCount; i++)
        {
            float span = size.x * (0.4f + (i % 5) * 0.12f);
            float shift = (i % 3 - 1) * (size.x - span) * 0.33f;
            var stain = i % 4 == 0 ? new Color32(61, 20, 18, 85) : new Color32(207, 111, 63, 34);
            Block("Grain", root, new Vector2(span, i % 4 == 0 ? 2f : 1f),
                new Vector2(shift, -size.y * 0.5f + (i + 0.5f) * size.y / lineCount), stain);
        }
        Block("Top bevel", root, new Vector2(size.x - 4f, 4f), new Vector2(0f, size.y * 0.5f - 2f),
            new Color32(226, 140, 71, 255));
        Block("Bottom bevel", root, new Vector2(size.x - 4f, 4f), new Vector2(0f, -size.y * 0.5f + 2f),
            new Color32(62, 22, 17, 255));
        return root;
    }

    internal static void AddTextShadow(Text label)
    {
        var shadow = label.gameObject.AddComponent<Shadow>();
        shadow.effectColor = new Color32(36, 13, 10, 225);
        shadow.effectDistance = new Vector2(1.5f, -2f);
    }

    internal static Image Block(string name, Transform parent, Vector2 size, Vector2 position, Color color)
    {
        Image image = Rect(name, parent, size, position).gameObject.AddComponent<Image>();
        image.color = color;
        image.raycastTarget = false;
        return image;
    }

    internal static RectTransform Rect(string name, Transform parent, Vector2 size, Vector2 position)
    {
        var rect = (RectTransform)new GameObject(name, typeof(RectTransform)).transform;
        rect.SetParent(parent, false);
        rect.anchorMin = rect.anchorMax = new Vector2(0.5f, 0.5f);
        rect.sizeDelta = size;
        rect.anchoredPosition = position;
        return rect;
    }
}
