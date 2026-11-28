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
    private float savedScale;
    private bool savedAudioPause;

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
        if (pause)
        {
            savedScale = Time.timeScale;
            savedAudioPause = AudioListener.pause;
        }
        Time.timeScale = pause ? 0f : savedScale;
        AudioListener.pause = pause || savedAudioPause;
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
