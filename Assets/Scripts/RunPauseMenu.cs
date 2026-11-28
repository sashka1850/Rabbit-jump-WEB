using UnityEngine;
using UnityEngine.UI;

public sealed class RunPauseMenu : MonoBehaviour
{
    private static readonly Color Ivory = new Color32(255, 238, 209, 255);
    private Font font;
    private Canvas canvas;
    private RectTransform menuButton;
    private RectTransform overlay;
    private Text pauseButtonLabel;
    private Text title;
    private Text languageLabel;
    private Text resumeLabel;
    private Text soundLabel;
    private Text hapticsLabel;
    private Text watchLabel;

    private bool paused;

    internal void Initialize()
    {
        // Overlay rendering places the entire menu above all world sprites.
        var root = new GameObject("Pause canvas", typeof(RectTransform), typeof(Canvas),
            typeof(CanvasScaler), typeof(GraphicRaycaster));
        canvas = root.GetComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        canvas.sortingOrder = 90;
        var scaler = root.GetComponent<CanvasScaler>();
        scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(800f, 450f);
        scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.Expand;
        font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
        menuButton = WoodenUi.CreatePanel("Pause button", canvas.transform, new Vector2(110f, 42f));
        menuButton.pivot = menuButton.anchorMin = menuButton.anchorMax = new Vector2(0f, 1f);
        AddButton(menuButton.GetComponent<Image>(), Open);
        pauseButtonLabel = Label(menuButton, string.Empty, new Vector2(106f, 39f), Vector2.zero, 21, Ivory);

        var dim = WoodenUi.Block("Pause overlay", canvas.transform, Vector2.zero, Vector2.zero,
            new Color32(20, 9, 7, 175));
        dim.raycastTarget = true;
        overlay = dim.rectTransform;
        overlay.anchorMin = Vector2.zero;
        overlay.anchorMax = Vector2.one;
        overlay.offsetMin = overlay.offsetMax = Vector2.zero;
        RectTransform panel = WoodenUi.CreatePanel("Pause panel", overlay, new Vector2(380f, 320f));
        title = Label(panel, string.Empty, new Vector2(300f, 44f), new Vector2(0f, 118f), 35, Ivory);
        soundLabel = Option(panel, "Sound", 58f, ToggleSound, false);
        hapticsLabel = Option(panel, "Vibration", 5f, ToggleHaptics, false);
        languageLabel = Option(panel, "Language", -48f, RunLanguage.Toggle, false);
        resumeLabel = Option(panel, "Resume", -110f, Close, true);
        overlay.gameObject.SetActive(false);
        RunLanguage.Changed += RefreshOptions;
        RefreshOptions();
        LateUpdate();
    }

    private RectTransform revivePanel;

    internal void OfferRevive(UnityEngine.Events.UnityAction watch, UnityEngine.Events.UnityAction restart)
    {
        Open();
        overlay.GetChild(0).gameObject.SetActive(false);
        revivePanel = WoodenUi.CreatePanel("Revive", overlay, new Vector2(390f, 210f));
        Text reviveTitle = Label(revivePanel, RunLanguage.Get("Вернуться на платформу?", "Return to the platform?"),
            new Vector2(370f, 52f), new Vector2(0f, 65f), 30, Ivory);
        reviveTitle.resizeTextMinSize = 18;
        reviveTitle.resizeTextMaxSize = 30;
        reviveTitle.resizeTextForBestFit = true;
        watchLabel = Option(revivePanel, "Watch", 0f, () => { revivePanel.gameObject.SetActive(false); watch(); }, true);
        watchLabel.text = RunLanguage.Get("Посмотреть рекламу", "Watch ad");
        Option(revivePanel, "Restart", -58f, restart, false)
            .text = RunLanguage.Get("Начать заново", "Start again");
    }

    internal void VideoUnavailable()
    {
        revivePanel.gameObject.SetActive(true);
        watchLabel.text = RunLanguage.Get("Видео недоступно", "Video unavailable");
        watchLabel.GetComponentInParent<Button>().interactable = false;
    }

    internal void EndOffer()
    {
        Close();
        Destroy(revivePanel.gameObject);
        overlay.GetChild(0).gameObject.SetActive(true);
    }

    internal bool BlocksJump(Vector2 position)
    {
        return menuButton != null && RectTransformUtility.RectangleContainsScreenPoint(menuButton, position,
            null);
    }

    private void LateUpdate()
    {
        if (menuButton == null)
        {
            return;
        }

        Rect safe = Screen.safeArea;
        menuButton.anchoredPosition = new Vector2(safe.xMin / canvas.scaleFactor + 15f,
            -(Screen.height - safe.yMax) / canvas.scaleFactor - 13f);
    }

    private void Open()
    {
        if (paused || Time.timeScale == 0f)
        {
            return;
        }


        paused = true;
        overlay.SetAsLastSibling();
        overlay.gameObject.SetActive(true);
        RunPause.Set(RunPause.Reason.Menu, true);
    }

    private void Close()
    {
        if (!paused)
        {
            return;
        }

        RunPause.Set(RunPause.Reason.Menu, false);
        paused = false;
        if (overlay != null)
        {
            overlay.gameObject.SetActive(false);
        }
    }

    private void OnDisable()
    {
        Close();
    }

    private void OnDestroy()
    {
        RunLanguage.Changed -= RefreshOptions;
        if (canvas != null)
        {
            Destroy(canvas.gameObject);
        }
    }

    private void ToggleSound()
    {
        RunFeedback.SoundEnabled = !RunFeedback.SoundEnabled;
        RefreshOptions();
    }

    private void ToggleHaptics()
    {
        RunFeedback.HapticsEnabled = !RunFeedback.HapticsEnabled;
        RefreshOptions();
    }

    private void RefreshOptions()
    {
        pauseButtonLabel.text = title.text = RunLanguage.Get("Пауза", "Pause");
        soundLabel.text = RunFeedback.SoundEnabled
            ? RunLanguage.Get("Звук: вкл.", "Sound: on")
            : RunLanguage.Get("Звук: выкл.", "Sound: off");
        hapticsLabel.text = RunFeedback.HapticsEnabled
            ? RunLanguage.Get("Вибрация: вкл.", "Vibration: on")
            : RunLanguage.Get("Вибрация: выкл.", "Vibration: off");
        languageLabel.text = RunLanguage.Choice;
        resumeLabel.text = RunLanguage.Get("Продолжить", "Resume");
    }

    private Text Option(RectTransform panel, string name, float y, UnityEngine.Events.UnityAction action, bool accent)
    {
        Vector2 size = new Vector2(278f, 44f);
        Color color = accent ? new Color32(255, 156, 42, 255) : new Color32(133, 65, 43, 255);
        Image background = WoodenUi.Block(name, panel, size, new Vector2(0f, y), color);
        WoodenUi.Block("Top highlight", background.transform, new Vector2(size.x - 6f, 2f),
            new Vector2(0f, 20f), accent ? new Color32(255, 206, 114, 255) : new Color32(184, 96, 58, 255));
        AddButton(background, action);
        Text label = Label(background.rectTransform, string.Empty, size, Vector2.zero, 22,
            accent ? new Color32(62, 22, 17, 255) : Ivory);
        if (accent)
        {
            label.GetComponent<Shadow>().effectColor = new Color32(255, 213, 116, 150);
        }
        return label;
    }

    private Text Label(RectTransform parent, string value, Vector2 size, Vector2 position, int fontSize, Color color)
    {
        var label = WoodenUi.Rect(value, parent, size, position).gameObject.AddComponent<Text>();
        label.font = font;
        label.fontSize = fontSize;
        label.fontStyle = FontStyle.Bold;
        label.alignment = TextAnchor.MiddleCenter;
        label.color = color;
        label.raycastTarget = false;
        label.text = value;
        WoodenUi.AddTextShadow(label);
        return label;
    }

    private static void AddButton(Image image, UnityEngine.Events.UnityAction action)
    {
        image.raycastTarget = true;
        var button = image.gameObject.AddComponent<Button>();
        button.targetGraphic = image;
        button.onClick.AddListener(action);
    }
}
