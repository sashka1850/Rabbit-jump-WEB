using UnityEngine;

internal enum PlatformPath
{
    Still, Vertical, Horizontal, Diagonal, Triangle, Orbit, Uneven
}

internal struct PlatformMotion
{
    public PlatformPath Path;
    public Vector2 Travel;
    public float Period;
    public float Phase;
    public float OutboundFraction;
    public float BreakDelay;

    public Vector2 Offset(float time)
    {
        if (Path == PlatformPath.Still)
        {
            return Vector2.zero;
        }

        float speedScale = Travel.x != 0f && Travel.y != 0f ? 0.7f : 1f;
        float t = Mathf.Repeat(time * speedScale / Period + Phase, 1f);
        float angle = t * 2f * Mathf.PI;
        switch (Path)
        {
            case PlatformPath.Triangle:
                Vector2 start = -Travel;
                Vector2 top = Travel;
                Vector2 bottom = new Vector2(Travel.x, -Travel.y);
                if (t < 0.43f)
                    return Vector2.Lerp(start, top, t / 0.43f);
                if (t < 0.66f)
                    return Vector2.Lerp(top, bottom, (t - 0.43f) / 0.23f);
                return Vector2.Lerp(bottom, start, (t - 0.66f) / 0.34f);
            case PlatformPath.Orbit:
                return new Vector2(Travel.x * Mathf.Sin(angle), Travel.y * Mathf.Cos(angle));
            case PlatformPath.Uneven:
                float leg = t <= OutboundFraction
                    ? t / OutboundFraction
                    : (1f - t) / (1f - OutboundFraction);
                return Vector2.right * (Travel.x * (2f * leg - 1f));
            default:
                return Travel * Mathf.Sin(angle);
        }
    }
}
