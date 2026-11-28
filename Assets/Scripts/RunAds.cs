using System;
using UnityEngine;

public sealed class RunAds : MonoBehaviour
{

    internal bool Ready
    {
        get
        {
            return false;
        }
    }

    internal void Show(Action<bool> callback)
    {
        callback(false);
    }
}
