using UnityEngine;

[DefaultExecutionOrder(-100)]
public class MoveObjectY : MonoBehaviour
{
    private const float ExtraTimeBeforeBreak = 1.5f;

    private static Sprite[] crackSprites;
    private Rigidbody2D body;
    private SpriteRenderer surface;
    private SpriteRenderer cracks;
    private Vector2 center;
    private float halfWidth;
    private float topOffset;
    private PlatformMotion motion;
    private bool breaking;
    private bool broken;
    private float crackTimelineEnd;
    private int crackStage;
    private float placedAt;

    internal float HalfWidth => halfWidth;
    internal float TopOffset => topOffset;
    internal float RightEdge => center.x + motion.Travel.x + halfWidth;
    internal bool CanRevive => !broken && motion.BreakDelay <= 0f;
    internal bool HeldForRevive { get; set; }
    internal bool IsBroken => broken;
    public Vector2 StepVelocity { get; private set; }

    private void Awake()
    {
        body = GetComponent<Rigidbody2D>();
        if (body == null)
        {
            body = gameObject.AddComponent<Rigidbody2D>();
        }
        body.bodyType = RigidbodyType2D.Kinematic;
        body.interpolation = RigidbodyInterpolation2D.Interpolate;
        center = body.position;
        surface = GetComponent<SpriteRenderer>();

        foreach (Collider2D collider in GetComponents<Collider2D>())
        {
            if (collider.enabled && !collider.isTrigger)
            {
                halfWidth = Mathf.Max(halfWidth, center.x - collider.bounds.min.x, collider.bounds.max.x - center.x);
                topOffset = Mathf.Max(topOffset, collider.bounds.max.y - center.y);
            }
        }
    }

    private void FixedUpdate()
    {
        if (broken)
        {
            return;
        }

        if (Time.fixedTime > placedAt && body.interpolation == RigidbodyInterpolation2D.None)
        {
            body.interpolation = RigidbodyInterpolation2D.Interpolate;
        }

        if (breaking)
        {
            float remaining = crackTimelineEnd - Time.fixedTime;
            if (remaining <= -ExtraTimeBeforeBreak)
            {
                Break();
                return;
            }

            int stage = remaining <= 0.65f ? 2 : remaining <= motion.BreakDelay * 0.5f ? 1 : 0;
            if (stage != crackStage)
            {
                crackStage = stage;
                cracks.sprite = crackSprites[stage];
                if (stage == 2)
                {
                    RunFeedback.Vibrate();
                }
            }
        }

        Vector2 target = center + motion.Offset(Time.fixedTime + Time.fixedDeltaTime);
        StepVelocity = (target - body.position) / Time.fixedDeltaTime;
        body.MovePosition(target);
    }

    internal void Place(Vector2 position, PlatformMotion next)
    {
        center = position;
        motion = next;
        breaking = broken = false;
        crackStage = 0;
        body.simulated = true;
        // Do not interpolate across the screen from the slot's old position.
        body.interpolation = RigidbodyInterpolation2D.None;
        body.velocity = Vector2.zero;
        body.position = center + motion.Offset(Time.fixedTime);
        placedAt = Time.fixedTime;
        StepVelocity = Vector2.zero;
        surface.enabled = true;
        if (motion.BreakDelay > 0f)
        {
            ShowCracks();
        }
        else if (cracks != null)
        {
            cracks.enabled = false;
        }
    }

    public void Land()
    {
        if (motion.BreakDelay <= 0f || breaking || broken)
        {
            return;
        }

        breaking = true;
        crackTimelineEnd = Time.fixedTime + motion.BreakDelay;
        RunFeedback.Vibrate();
    }

    private void ShowCracks()
    {
        if (crackSprites == null)
        {
            crackSprites = new[]
            {
                Resources.Load<Sprite>("RabbitFeedback/Crack1"),
                Resources.Load<Sprite>("RabbitFeedback/Crack2"),
                Resources.Load<Sprite>("RabbitFeedback/Crack3")
            };
        }

        if (cracks == null)
        {
            var overlay = new GameObject("Cracks");
            overlay.transform.SetParent(transform, false);
            cracks = overlay.AddComponent<SpriteRenderer>();
            cracks.sortingLayerID = surface.sortingLayerID;
            cracks.sortingOrder = surface.sortingOrder + 1;
            cracks.sharedMaterial = surface.sharedMaterial;
        }
        cracks.enabled = true;
        cracks.sprite = crackSprites[0];
    }

    private void Break()
    {
        broken = true;
        StepVelocity = Vector2.zero;
        body.simulated = false;
        surface.enabled = false;
        cracks.enabled = false;
        foreach (Transform child in transform)
        {
            if (child.CompareTag("Coin"))
            {
                child.gameObject.SetActive(false);
            }
        }
    }
}
