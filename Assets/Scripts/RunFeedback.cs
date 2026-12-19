using UnityEngine;

internal static class RunFeedback
{
    private const string SoundKey = "RabbitJump.Sound";
    private const string HapticKey = "RabbitJump.Haptics";
    private static AudioSource music;

    internal static bool SoundEnabled
    {
        get => PlayerPrefs.GetInt(SoundKey, 1) != 0;
        set
        {
            Save(SoundKey, value);
            if (music != null)
            {
                music.mute = !value;
            }
        }
    }
    internal static bool HapticsEnabled
    {
        get => PlayerPrefs.GetInt(HapticKey, 1) != 0;
        set => Save(HapticKey, value);
    }

    internal static void StartMusic()
    {
        if (music != null)
        {
            return;
        }

        AudioClip track = Resources.Load<AudioClip>("RabbitFeedback/5. Track 5");
        if (track == null)
        {
            return;
        }

        var player = new GameObject("Background music");
        Object.DontDestroyOnLoad(player);
        music = player.AddComponent<AudioSource>();
        music.playOnAwake = false;
        music.clip = track;
        music.loop = true;
        music.volume = 0.22f;
        music.mute = !SoundEnabled;
        music.Play();
    }

    private static void Save(string key, bool value)
    {
        PlayerPrefs.SetInt(key, value ? 1 : 0);
        PlayerPrefs.Save();
    }

    internal static void Vibrate()
    {
#if UNITY_ANDROID && !UNITY_EDITOR
        if (!HapticsEnabled)
        {
            return;
        }

        try
        {
            using (var player = new AndroidJavaClass("com.unity3d.player.UnityPlayer"))
            using (var activity = player.GetStatic<AndroidJavaObject>("currentActivity"))
            using (var version = new AndroidJavaClass("android.os.Build$VERSION"))
            using (var vibrator = activity.Call<AndroidJavaObject>("getSystemService", "vibrator"))
            {
                if (vibrator == null || !vibrator.Call<bool>("hasVibrator"))
                {
                    return;
                }

                if (version.GetStatic<int>("SDK_INT") >= 26)
                {
                    using (var effects = new AndroidJavaClass("android.os.VibrationEffect"))
                    using (var pulse = effects.CallStatic<AndroidJavaObject>("createOneShot", 30L, -1))
                    {
                        vibrator.Call("vibrate", pulse);
                    }
                }
                else
                {
                    vibrator.Call("vibrate", 30L);
                }
            }
        }
        catch (AndroidJavaException ex)
        {
            Debug.LogWarning($"Haptic feedback is unavailable: {ex.Message}");
        }
#endif
    }
}
