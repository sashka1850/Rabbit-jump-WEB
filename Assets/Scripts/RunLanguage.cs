using System;
using UnityEngine;

internal static class RunLanguage
{
    private const string Preference = "RabbitJump.English";
    internal static event Action Changed;
    internal static bool PlatformReady { get; private set; }
    private static bool platformEnglish;
    internal static void SetPlatform(string language)
    {
        platformEnglish = !language.StartsWith("ru", StringComparison.OrdinalIgnoreCase);
        PlatformReady = true;
        Changed?.Invoke();
    }
    internal static bool IsEnglish => PlayerPrefs.GetInt(Preference, platformEnglish ? 1 : 0) != 0;
    internal static string Choice => Get("[RU] / EN", "RU / [EN]");

    internal static string Get(string russian, string english)
    {
        return IsEnglish ? english : russian;
    }

    internal static void Toggle()
    {
        PlayerPrefs.SetInt(Preference, IsEnglish ? 0 : 1);
        PlayerPrefs.Save();
        Changed?.Invoke();
    }
}
