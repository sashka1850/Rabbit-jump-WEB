using System;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.Scripting;

public sealed class RunAds : MonoBehaviour
{
    internal enum Result { Closed, Earned, Error }
    private Action<Result> complete;
#if UNITY_WEBGL && !UNITY_EDITOR
    [DllImport("__Internal")] private static extern int RabbitRewardAvailable();
    [DllImport("__Internal")] private static extern void RabbitRewardShow(string receiver);
    internal bool Ready => complete == null && RabbitRewardAvailable() != 0;
#else
    internal bool Ready => false;
#endif
    internal void Show(Action<Result> callback)
    {
#if UNITY_WEBGL && !UNITY_EDITOR
        if (Ready)
        {
            complete = callback;
            RabbitRewardShow(gameObject.name);
            return;
        }
#endif
        callback(Result.Error);
    }
    [Preserve]
    public void RewardFinished(int result)
    {
        var callback = complete;
        complete = null;
        callback?.Invoke((Result)result);
    }
}
