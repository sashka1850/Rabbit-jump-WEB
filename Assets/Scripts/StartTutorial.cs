using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

[DisallowMultipleComponent]
public sealed class StartTutorial : MonoBehaviour
{
    [SerializeField] private Sprite idleSprite;
    [SerializeField] private Sprite jumpSprite;
    [SerializeField] private SpriteRenderer platformSample;
    [SerializeField] private JumpScript gameplay;
    [SerializeField] private Transform platformGroup;

    private static readonly Vector2 PanelSize = new Vector2(620f, 388f);
    private static readonly Color TextColor = new Color32(255, 238, 209, 255);
    private static readonly Color AccentColor = new Color32(255, 197, 119, 255);
    private const float PlatformY = -52f;
    private const float StartX = -152f;

    private static bool seenThisSession;
    private Font font;
    private Canvas canvas;
    private RectTransform safeContainer;
    private RectTransform panel;
    private Image bunny;
    private RectTransform movingPlatform;
    private Slider charge;
    private RenderTexture previewTexture;
    private float bunnyY;
    private Text titleLabel;
    private Text instructionsLabel;
    private Text playLabel;
    private Text languageLabel;
    private Text cue;
    private Rect lastSafeArea;
    private Vector2Int lastScreenSize;
    private float pausedAt;

    private bool holdsPause;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void ResetSession()
    {
        seenThisSession = false;
    }

    private void Start()
    {
        if (seenThisSession)
        {
            return;
        }

        font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
        BuildPanel();
        RunLanguage.Changed += RefreshLanguage;
        RefreshLanguage();
#if UNITY_WEBGL && !UNITY_EDITOR
        canvas.enabled = RunLanguage.PlatformReady;
#endif
        pausedAt = Time.unscaledTime;
        holdsPause = true;
        RunPause.Set(RunPause.Reason.Tutorial, true);
        UpdateDemo();
    }

    private void Update()
    {
        if (holdsPause)
        {
            UpdateDemo();
        }
    }

    private void OnDisable()
    {
        RunLanguage.Changed -= RefreshLanguage;
        if (holdsPause)
        {
            RunPause.Set(RunPause.Reason.Tutorial, false);
            holdsPause = false;
        }

        if (previewTexture != null)
        {
            previewTexture.Release();
            Destroy(previewTexture);
        }

        if (canvas != null)
        {
            canvas.gameObject.SetActive(false);
            Destroy(canvas.gameObject);
        }
    }

    private void BuildPanel()
    {
        var overlay = new GameObject("Tutorial Canvas", typeof(RectTransform), typeof(Canvas),
            typeof(CanvasScaler), typeof(GraphicRaycaster));
        canvas = overlay.GetComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        canvas.sortingOrder = 100;

        var scaler = overlay.GetComponent<CanvasScaler>();
        scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(800f, 450f);
        scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.Expand;

        RectTransform backdrop = WoodenUi.Block("Backdrop", overlay.transform, Vector2.zero, Vector2.zero,
            new Color32(4, 13, 19, 206)).rectTransform;
        Stretch(backdrop, Vector2.zero, Vector2.one);
        backdrop.GetComponent<Image>().raycastTarget = true;

        safeContainer = WoodenUi.Rect("Safe area", backdrop, Vector2.zero, Vector2.zero);
        panel = WoodenUi.CreatePanel("Panel", safeContainer, PanelSize);
        titleLabel = CreateLabel("Title", panel, string.Empty, 38, FontStyle.Bold, TextColor,
            new Vector2(574f, 48f), new Vector2(0f, 148f));
        instructionsLabel = CreateLabel("Instructions", panel, string.Empty,
            22, FontStyle.Normal, TextColor, new Vector2(574f, 38f), new Vector2(0f, 106f));

        var language = WoodenUi.Block("Language selector", panel, new Vector2(102f, 34f),
            new Vector2(234f, 148f), new Color32(133, 65, 43, 255));
        language.raycastTarget = true;
        var languageButton = language.gameObject.AddComponent<Button>();
        languageButton.targetGraphic = language;
        languageButton.onClick.AddListener(RunLanguage.Toggle);
        languageLabel = CreateLabel("Language label", language.transform, string.Empty, 16, FontStyle.Bold,
            TextColor, new Vector2(100f, 34f), Vector2.zero);

        RectTransform previewFrame = WoodenUi.Block("Preview frame", panel, new Vector2(568f, 169f),
            new Vector2(0f, 8f), new Color32(215, 145, 80, 255)).rectTransform;
        RectTransform preview = WoodenUi.Block("Jump preview", previewFrame, new Vector2(560f, 161f),
            Vector2.zero, new Color32(31, 83, 87, 255)).rectTransform;
        CaptureScene(preview);

        const float platformWidth = 48f;
        Sprite sprite = platformSample.sprite;
        float platformHeight = platformWidth * platformSample.bounds.size.y / platformSample.bounds.size.x;
        var platformSize = new Vector2(platformWidth, platformHeight);
        Vector3 bunnySize = gameplay.GetComponent<SpriteRenderer>().bounds.size;
        float worldToPreview = platformWidth / platformSample.bounds.size.x;
        bunnyY = PlatformY + (platformHeight + bunnySize.y * worldToPreview) * 0.5f;
        CreateSprite("Starting platform", preview, sprite, platformSize, new Vector2(StartX, PlatformY));
        movingPlatform = CreateSprite("Moving platform", preview, sprite, platformSize,
            new Vector2(148f, PlatformY)).rectTransform;
        bunny = CreateSprite("Bunny", preview, idleSprite, (Vector2)bunnySize * worldToPreview,
            new Vector2(StartX, bunnyY));

        charge = Instantiate(gameplay.slider, preview, false);
        charge.name = "Jump strength preview";
        charge.transition = Selectable.Transition.None;
        charge.interactable = false;
        foreach (Graphic graphic in charge.GetComponentsInChildren<Graphic>(true))
        {
            graphic.raycastTarget = false;
        }
        var chargeRect = (RectTransform)charge.transform;
        chargeRect.anchorMin = chargeRect.anchorMax = new Vector2(0.5f, 0.5f);
        chargeRect.pivot = new Vector2(0.5f, 0.5f);
        chargeRect.localScale = Vector3.one;
        chargeRect.sizeDelta = new Vector2(184f, gameplay.slider.GetComponent<RectTransform>().rect.height);
        chargeRect.anchoredPosition = new Vector2(0f, 61f);

        cue = CreateLabel("Action", panel, string.Empty, 20, FontStyle.Bold, AccentColor,
            new Vector2(560f, 30f), new Vector2(0f, -98f));

        WoodenUi.Block("Button shadow", panel, new Vector2(240f, 54f), new Vector2(0f, -151f),
            new Color32(42, 14, 11, 255));
        Image buttonBackground = WoodenUi.Block("Play", panel, new Vector2(236f, 50f),
            new Vector2(0f, -146f), new Color32(255, 156, 42, 255));
        buttonBackground.raycastTarget = true;
        var button = buttonBackground.gameObject.AddComponent<Button>();
        button.targetGraphic = buttonBackground;
        var colors = button.colors;
        colors.highlightedColor = new Color32(255, 248, 225, 255);
        colors.pressedColor = new Color32(214, 181, 142, 255);
        button.colors = colors;
        button.onClick.AddListener(Dismiss);
        WoodenUi.Block("Button highlight", buttonBackground.transform, new Vector2(228f, 3f),
            new Vector2(0f, 21f), new Color32(255, 210, 109, 255));
        WoodenUi.Block("Button bevel", buttonBackground.transform, new Vector2(228f, 4f),
            new Vector2(0f, -20f), new Color32(207, 91, 26, 255));
        playLabel = CreateLabel("Play label", buttonBackground.transform, string.Empty, 28, FontStyle.Bold,
            new Color32(57, 22, 12, 255), new Vector2(236f, 50f), Vector2.zero);
        playLabel.GetComponent<Shadow>().effectColor = new Color32(255, 229, 142, 155);
    }

    private void RefreshLanguage()
    {
        titleLabel.text = RunLanguage.Get("Как прыгать", "How to jump");
#if UNITY_WEBGL && !UNITY_EDITOR
        canvas.enabled = RunLanguage.PlatformReady;
#endif
        instructionsLabel.resizeTextForBestFit = true;
        instructionsLabel.resizeTextMinSize = 14;
        instructionsLabel.resizeTextMaxSize = 24;
        instructionsLabel.text = RunLanguage.Get("Удерживай экран, ЛКМ или пробел. Отпусти для прыжка.",
            "Hold touch, left mouse or Space. Release to jump.");
        playLabel.text = RunLanguage.Get("Играть", "Play");
        languageLabel.text = RunLanguage.Choice;
    }

    private void CaptureScene(RectTransform preview)
    {
        Camera source = Camera.main;
        if (source == null)
        {
            return;
        }

        previewTexture = new RenderTexture(560, 161, 24) { filterMode = FilterMode.Point };
        var previewImage = WoodenUi.Rect("Scene backdrop", preview, preview.sizeDelta, Vector2.zero)
            .gameObject.AddComponent<RawImage>();
        previewImage.texture = previewTexture;
        previewImage.raycastTarget = false;

        var cameraObject = new GameObject("Tutorial preview camera");
        var snapshot = cameraObject.AddComponent<Camera>();
        snapshot.CopyFrom(source);
        snapshot.enabled = false;
        snapshot.transform.SetPositionAndRotation(source.transform.position + new Vector3(0f, -0.7f, 0f),
            source.transform.rotation);
        snapshot.targetTexture = previewTexture;
        snapshot.aspect = 560f / 161f;
        snapshot.orthographicSize = 3.4f;

        // Leave the background and terrain visible. The demo draws its own bunny and platforms.
        var hidden = new List<Renderer>();
        hidden.AddRange(gameplay.GetComponentsInChildren<Renderer>());
        hidden.AddRange(platformGroup.GetComponentsInChildren<Renderer>());
        Canvas gameCanvas = gameplay.slider.GetComponentInParent<Canvas>();
        bool canvasWasEnabled = gameCanvas.enabled;
        var previousVisibility = new bool[hidden.Count];
        for (int i = 0; i < hidden.Count; i++)
        {
            previousVisibility[i] = hidden[i].forceRenderingOff;
            hidden[i].forceRenderingOff = true;
        }

        try
        {
            gameCanvas.enabled = false;
            snapshot.Render();
        }
        catch (System.Exception exception)
        {
            previewImage.enabled = false;
            Debug.LogWarning($"Tutorial preview could not capture the scene: {exception.Message}", this);
        }
        finally
        {
            gameCanvas.enabled = canvasWasEnabled;
            for (int i = 0; i < hidden.Count; i++)
            {
                hidden[i].forceRenderingOff = previousVisibility[i];
            }
            Destroy(cameraObject);
        }
    }

    private void UpdateDemo()
    {
        Rect safe = Screen.safeArea;
        var screen = new Vector2Int(Screen.width, Screen.height);
        if (screen != lastScreenSize || safe != lastSafeArea)
        {
            lastSafeArea = safe;
            lastScreenSize = screen;
            float width = Mathf.Max(1, screen.x);
            float height = Mathf.Max(1, screen.y);
            Stretch(safeContainer, new Vector2(safe.xMin / width, safe.yMin / height),
                new Vector2(safe.xMax / width, safe.yMax / height));
        }

        float scale = Mathf.Min(1f, Mathf.Min(safe.width / (canvas.scaleFactor * (PanelSize.x + 24f)),
            safe.height / (canvas.scaleFactor * (PanelSize.y + 20f))));
        panel.localScale = new Vector3(scale, scale, 1f);

        const float rise = 1.65f;
        const float fallStart = rise + 0.18f;
        const float fallEnd = fallStart + 1.65f;
        const float release = fallEnd + 0.93f;
        const float flight = 0.86f;
        const float cycle = release + flight + 0.95f;
        float time = Mathf.Repeat(Time.unscaledTime - pausedAt, cycle);
        float targetX = 148f + 26f * Mathf.Sin(time * 2f * Mathf.PI / cycle);
        movingPlatform.anchoredPosition = new Vector2(targetX, PlatformY);

        float arc = Mathf.Clamp01((time - release) / flight);
        float bunnyX = Mathf.Lerp(StartX, targetX, arc);
        bunny.rectTransform.anchoredPosition = new Vector2(bunnyX, bunnyY + 34f * 4f * arc * (1f - arc));
        bunny.sprite = arc > 0f && arc < 1f ? jumpSprite : idleSprite;

        float strength = time <= rise ? time / rise
            : time <= fallStart ? 1f
            : time <= fallEnd ? 1f - (time - fallStart) / (fallEnd - fallStart)
            : time < release ? (time - fallEnd) / rise : 0f;
        charge.SetValueWithoutNotify(Mathf.Lerp(charge.minValue, charge.maxValue, strength));
        cue.text = time < rise ? RunLanguage.Get("Удерживай · сила растёт", "Keep holding · strength rising")
            : time < fallStart ? RunLanguage.Get("Удерживай · максимум", "Keep holding · max strength")
            : time < fallEnd ? RunLanguage.Get("Удерживай · сила снижается", "Keep holding · strength falling")
            : time < release ? RunLanguage.Get("Удерживай · сила снова растёт", "Keep holding · strength rising again")
            : RunLanguage.Get("Отпусти, чтобы прыгнуть.", "Release to jump.");
    }

    private void Dismiss()
    {
        seenThisSession = true;
        gameObject.SetActive(false);
    }

    private static void Stretch(RectTransform rect, Vector2 min, Vector2 max)
    {
        rect.anchorMin = min;
        rect.anchorMax = max;
        rect.offsetMin = Vector2.zero;
        rect.offsetMax = Vector2.zero;
    }

    private static Image CreateSprite(string name, Transform parent, Sprite sprite, Vector2 size, Vector2 position)
    {
        Image image = WoodenUi.Block(name, parent, size, position, Color.white);
        image.sprite = sprite;
        image.preserveAspect = true;
        return image;
    }

    private Text CreateLabel(string name, Transform parent, string value, int size, FontStyle style, Color color,
        Vector2 dimensions, Vector2 position)
    {
        var label = WoodenUi.Rect(name, parent, dimensions, position).gameObject.AddComponent<Text>();
        label.font = font;
        label.fontSize = size;
        label.fontStyle = style;
        label.color = color;
        label.alignment = TextAnchor.MiddleCenter;
        label.raycastTarget = false;
        label.text = value;
        WoodenUi.AddTextShadow(label);
        return label;
    }
}
