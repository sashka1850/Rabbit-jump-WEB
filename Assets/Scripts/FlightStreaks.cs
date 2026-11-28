using UnityEngine;

internal sealed class FlightStreaks
{
    private const float Lifetime = 0.18f;
    private const float Interval = 0.036f;
    private readonly Transform player;
    private readonly SpriteRenderer[] sprites = new SpriteRenderer[8];
    private readonly Vector3[] positions = new Vector3[8];
    private readonly float[] remaining = new float[8];
    private float nextSpawn;
    private int index;

    internal FlightStreaks(SpriteRenderer playerSprite)
    {
        player = playerSprite.transform;
        Sprite streak = Resources.Load<Sprite>("RabbitFeedback/FlightStreak");
        for (int i = 0; i < sprites.Length; i++)
        {
            var part = new GameObject("Flight streak");
            part.transform.SetParent(player, false);
            var renderer = part.AddComponent<SpriteRenderer>();
            renderer.sprite = streak;
            renderer.sharedMaterial = playerSprite.sharedMaterial;
            renderer.sortingLayerID = playerSprite.sortingLayerID;
            renderer.sortingOrder = playerSprite.sortingOrder - 1;
            renderer.enabled = false;
            sprites[i] = renderer;
        }
    }

    internal void Update(bool flying, float direction)
    {
        float dt = Time.deltaTime;
        if (dt <= 0f)
        {
            return;
        }

        if (!flying)
        {
            nextSpawn = 0f;
        }
        else
        {
            nextSpawn -= dt;
            if (nextSpawn <= 0f)
            {
                float lane = (index % 3 - 1) * 0.20f;
                positions[index] = player.position + new Vector3(-0.44f * direction, lane, 0f);
                remaining[index] = Lifetime;
                sprites[index].transform.localScale = new Vector3(1.1f + (index % 3) * 0.4f, 1f, 1f);
                index = (index + 1) % sprites.Length;
                nextSpawn = Interval;
            }
        }

        for (int i = 0; i < sprites.Length; i++)
        {
            if (remaining[i] <= 0f)
            {
                continue;
            }

            remaining[i] -= dt;
            SpriteRenderer sprite = sprites[i];
            sprite.enabled = remaining[i] > 0f;
            positions[i].x -= 1.5f * direction * dt;
            sprite.transform.position = positions[i];
            sprite.color = new Color(1f, 1f, 1f, Mathf.Clamp01(remaining[i] / Lifetime) * 0.85f);
        }
    }
}
