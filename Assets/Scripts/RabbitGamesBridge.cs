#if UNITY_WEBGL && !UNITY_EDITOR
using System.Collections;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.Scripting;

public sealed class RabbitGamesBridge : MonoBehaviour
{
    [DllImport("__Internal")] private static extern void RabbitGamesInit();
    [DllImport("__Internal")] private static extern void RabbitGamesReady();
    [DllImport("__Internal")] private static extern void RabbitGamesPlaying(int value);

    private bool ready, playing, suspended;
    [Preserve]
    public void SetLanguage(string language) => RunLanguage.SetPlatform(language);

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    private static void Install()
    {
        var root = new GameObject("RabbitGamesBridge");
        DontDestroyOnLoad(root);
        root.AddComponent<RabbitGamesBridge>();
    }

    private IEnumerator Start()
    {
        // Let the tutorial build its controls and draw its first frame.
        yield return new WaitForEndOfFrame();
        RabbitGamesInit();
        while (!RunLanguage.PlatformReady) yield return null;
        yield return new WaitForEndOfFrame();
        RabbitGamesReady();
        ready = true;
        Update();
    }

    [Preserve]
    public void SetBrowserPause(int value)
    {
        bool pause = value != 0;
        if (suspended == pause) return;
        suspended = pause;
        RunPause.Set(RunPause.Reason.Browser, pause);
        Update();
    }

    private void Update()
    {
        bool running = ready && !suspended && Time.timeScale > 0f;
        if (running == playing) return;
        playing = running;
        RabbitGamesPlaying(playing ? 1 : 0);
    }
}
#endif
