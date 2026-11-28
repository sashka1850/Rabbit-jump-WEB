using UnityEngine;

internal static class RunPause
{
    [System.Flags]
    internal enum Reason { Tutorial = 1, Menu = 2, Browser = 4 }
    private static Reason active;
    internal static void Set(Reason reason, bool hold)
    {
        active = hold ? active | reason : active & ~reason;
        Time.timeScale = active == 0 ? 1f : 0f;
        AudioListener.pause = (active & (Reason.Browser | Reason.Menu)) != 0;
    }
}
