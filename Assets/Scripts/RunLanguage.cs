using System;
using UnityEngine;

internal static class RunLanguage
{
    private const string Preference = "RabbitJump.English";
    internal static event Action Changed;
    internal static bool IsEnglish => PlayerPrefs.GetInt(Preference, 0) != 0;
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
